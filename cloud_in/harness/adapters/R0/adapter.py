"""R0 adapter — Grounded-SAM on CPU (Grounding DINO + Segment Anything)."""

from __future__ import annotations

from pathlib import Path
from typing import Any

import cv2
import numpy as np
import torch
from PIL import Image
from torchvision.ops import nms
from transformers import (
    AutoModelForZeroShotObjectDetection,
    AutoProcessor,
    SamModel,
    SamProcessor,
)

from cloud_in.harness.adapters.base import StageAdapter

DINO_MODEL_ID = "IDEA-Research/grounding-dino-base"
SAM_MODEL_ID = "facebook/sam-vit-base"

PROMPTS: tuple[str, ...] = (
    "road",
    "sidewalk",
    "curb",
    "snow",
    "snow pile",
    "slush",
    "bus shelter",
    "bus stop pavilion",
    "bus stop sign",
)

PROMPT_TO_CLASS: dict[str, str] = {
    "road": "road",
    "sidewalk": "sidewalk",
    "curb": "curb",
    "snow": "snow",
    "snow pile": "snow",
    "slush": "snow",
    "bus shelter": "bus_shelter",
    "bus stop pavilion": "bus_shelter",
    "bus stop sign": "bus_stop_sign",
}

DRAW_ORDER: dict[str, int] = {
    "road": 0,
    "sidewalk": 1,
    "snow": 2,
    "curb": 3,
    "bus_shelter": 4,
    "bus_stop_sign": 5,
}


def _mask_to_rle(mask: np.ndarray) -> dict[str, Any]:
    """Encode a 2D boolean mask into compact run-length counts (row-major)."""
    flat = mask.astype(np.uint8).ravel()
    if flat.size == 0:
        return {"size": [int(mask.shape[0]), int(mask.shape[1])], "counts": []}
    diffs = np.flatnonzero(flat[1:] != flat[:-1]) + 1
    starts = np.concatenate(([0], diffs))
    lengths = np.diff(np.concatenate((starts, [flat.size])))
    counts = lengths.tolist()
    if flat[0] == 1:
        counts = [0] + counts
    return {"size": [int(mask.shape[0]), int(mask.shape[1])], "counts": counts}


def _mask_to_primary_polygon(mask: np.ndarray, epsilon_px: float = 1.5) -> list[list[float]] | None:
    """Extract largest external contour as [[x, y], ...] with >= 3 points."""
    mask_u8 = (mask.astype(np.uint8)) * 255
    contours, _ = cv2.findContours(mask_u8, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    if not contours:
        return None
    largest = max(contours, key=cv2.contourArea)
    if cv2.contourArea(largest) < 16.0:
        return None
    approx = cv2.approxPolyDP(largest, epsilon_px, True)
    pts = approx.reshape(-1, 2) if len(approx) >= 3 else largest.reshape(-1, 2)
    if len(pts) < 3:
        return None
    return [[round(float(x), 1), round(float(y), 1)] for x, y in pts]


def _mask_iou(a: np.ndarray, b: np.ndarray) -> float:
    inter = int(np.logical_and(a, b).sum())
    if inter == 0:
        return 0.0
    union = int(np.logical_or(a, b).sum())
    return inter / union if union > 0 else 0.0


class Adapter(StageAdapter):
    stage_id = "R0"
    model_id = f"{DINO_MODEL_ID} + {SAM_MODEL_ID}"

    def __init__(
        self,
        box_threshold: float = 0.23,
        box_nms_iou: float = 0.50,
        mask_nms_iou: float = 0.75,
    ) -> None:
        self.box_threshold = box_threshold
        self.box_nms_iou = box_nms_iou
        self.mask_nms_iou = mask_nms_iou
        self.device = torch.device("cpu")
        self.dino_processor: Any = None
        self.dino_model: Any = None
        self.sam_processor: Any = None
        self.sam_model: Any = None
        self.prompt_text: str = ". ".join(PROMPTS) + "."
        self.prompt_spans: list[list[int]] = []

    def classes_targeted(self) -> list[str]:
        return [
            "road",
            "sidewalk",
            "curb",
            "snow",
            "bus_shelter",
            "bus_stop_sign",
        ]

    def setup(self) -> None:
        self.dino_processor = AutoProcessor.from_pretrained(DINO_MODEL_ID)
        self.dino_model = (
            AutoModelForZeroShotObjectDetection.from_pretrained(DINO_MODEL_ID)
            .to(self.device)
            .eval()
        )
        self.sam_processor = SamProcessor.from_pretrained(SAM_MODEL_ID)
        self.sam_model = SamModel.from_pretrained(SAM_MODEL_ID).to(self.device).eval()

        tok_ids = self.dino_processor.tokenizer(self.prompt_text)["input_ids"]
        tokens = self.dino_processor.tokenizer.convert_ids_to_tokens(tok_ids)
        spans: list[list[int]] = []
        cur: list[int] = []
        for idx, tok in enumerate(tokens):
            if tok in ("[CLS]", "[SEP]"):
                continue
            if tok == ".":
                if cur:
                    spans.append(cur)
                    cur = []
            else:
                cur.append(idx)
        if len(spans) != len(PROMPTS):
            raise RuntimeError(
                f"Expected {len(PROMPTS)} prompt spans, got {len(spans)}"
            )
        self.prompt_spans = spans

    def predict(self, image_path: Path) -> list[dict[str, Any]]:
        img = Image.open(image_path).convert("RGB")
        width, height = img.size

        dino_inputs = self.dino_processor(
            images=img, text=self.prompt_text, return_tensors="pt"
        )
        dino_inputs = {k: v.to(self.device) for k, v in dino_inputs.items()}
        with torch.no_grad():
            dino_out = self.dino_model(**dino_inputs)

        probs = dino_out.logits[0].sigmoid()
        cx, cy, bw, bh = dino_out.pred_boxes[0].unbind(-1)
        boxes_xyxy = torch.stack(
            [
                (cx - 0.5 * bw) * width,
                (cy - 0.5 * bh) * height,
                (cx + 0.5 * bw) * width,
                (cy + 0.5 * bh) * height,
            ],
            dim=-1,
        )
        boxes_xyxy[:, 0::2] = boxes_xyxy[:, 0::2].clamp(0, width)
        boxes_xyxy[:, 1::2] = boxes_xyxy[:, 1::2].clamp(0, height)

        span_scores = torch.stack(
            [probs[:, span].max(dim=-1).values for span in self.prompt_spans], dim=-1
        )
        best_scores, best_prompt_idx = span_scores.max(dim=-1)
        keep_mask = best_scores >= self.box_threshold
        if not bool(keep_mask.any()):
            return []

        cand_boxes = boxes_xyxy[keep_mask]
        cand_scores = best_scores[keep_mask]
        cand_pidx = best_prompt_idx[keep_mask]

        selected_boxes: list[list[float]] = []
        selected_scores: list[float] = []
        selected_raw_labels: list[str] = []
        selected_class_ids: list[str] = []

        for cid in self.classes_targeted():
            cls_mask = torch.tensor(
                [PROMPT_TO_CLASS[PROMPTS[int(i)]] == cid for i in cand_pidx],
                dtype=torch.bool,
            )
            if not bool(cls_mask.any()):
                continue
            c_boxes = cand_boxes[cls_mask]
            c_scores = cand_scores[cls_mask]
            c_pidx = cand_pidx[cls_mask]
            keep_nms = nms(c_boxes, c_scores, iou_threshold=self.box_nms_iou)
            for k in keep_nms:
                raw_label = PROMPTS[int(c_pidx[k])]
                selected_boxes.append([float(x) for x in c_boxes[k].tolist()])
                selected_scores.append(float(c_scores[k]))
                selected_raw_labels.append(raw_label)
                selected_class_ids.append(cid)

        if not selected_boxes:
            return []

        sam_inputs = self.sam_processor(
            img, input_boxes=[selected_boxes], return_tensors="pt"
        )
        sam_inputs = {k: v.to(self.device) for k, v in sam_inputs.items()}
        with torch.no_grad():
            sam_out = self.sam_model(**sam_inputs, multimask_output=True)

        masks_batch = self.sam_processor.image_processor.post_process_masks(
            sam_out.pred_masks.cpu(),
            sam_inputs["original_sizes"].cpu(),
            sam_inputs["reshaped_input_sizes"].cpu(),
        )[0]
        iou_scores = sam_out.iou_scores[0].cpu()

        kept_per_class: dict[str, list[np.ndarray]] = {}
        instances: list[dict[str, Any]] = []

        order = sorted(
            range(len(selected_boxes)), key=lambda i: selected_scores[i], reverse=True
        )
        for idx in order:
            cid = selected_class_ids[idx]
            best_m = int(iou_scores[idx].argmax().item())
            mask_np = masks_batch[idx, best_m].numpy().astype(bool)

            prev_masks = kept_per_class.setdefault(cid, [])
            if any(_mask_iou(mask_np, pm) >= self.mask_nms_iou for pm in prev_masks):
                continue
            prev_masks.append(mask_np)

            inst: dict[str, Any] = {
                "class_id": cid,
                "score": round(selected_scores[idx], 4),
                "label_raw": selected_raw_labels[idx],
                "bbox_xyxy": [round(x, 1) for x in selected_boxes[idx]],
                "rle": _mask_to_rle(mask_np),
            }
            poly = _mask_to_primary_polygon(mask_np)
            if poly is not None:
                inst["polygon"] = poly
            instances.append(inst)

        instances.sort(
            key=lambda x: (DRAW_ORDER.get(x["class_id"], 99), -float(x.get("score", 0.0)))
        )
        return instances
