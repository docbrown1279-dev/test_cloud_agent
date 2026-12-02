"""R3 adapter — SAM 3 native concept segmentation on CPU."""

from __future__ import annotations

import gc
from pathlib import Path
from typing import Any

import cv2
import numpy as np
import torch
from PIL import Image
from transformers import Sam3Model, Sam3Processor

from cloud_in.harness.adapters.base import StageAdapter

# Ungated HuggingFace Hub mirror of official facebook/sam3 weights
SAM3_REPO_ID = "jetjodh/sam3"
MODEL_ID = "facebook/sam3 (via jetjodh/sam3 HF mirror)"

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

THING_CLASSES: frozenset[str] = frozenset({"bus_shelter", "bus_stop_sign"})

MIN_MASK_PIXELS: dict[str, int] = {
    "road": 100,
    "sidewalk": 64,
    "snow": 64,
    "curb": 32,
    "bus_shelter": 64,
    "bus_stop_sign": 25,
}

DRAW_ORDER: dict[str, int] = {
    "road": 0,
    "snow": 1,
    "sidewalk": 2,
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


def _mask_to_primary_polygon(
    mask: np.ndarray, epsilon_px: float = 1.5
) -> list[list[float]] | None:
    """Extract largest external contour as [[x, y], ...] with >= 3 points."""
    mask_u8 = mask.astype(np.uint8) * 255
    contours, _ = cv2.findContours(mask_u8, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    if not contours:
        return None
    largest = max(contours, key=cv2.contourArea)
    if cv2.contourArea(largest) < 12.0:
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
    stage_id = "R3"
    model_id = MODEL_ID

    def __init__(
        self,
        score_threshold: float = 0.35,
        mask_threshold: float = 0.50,
        mask_nms_iou: float = 0.65,
    ) -> None:
        self.score_threshold = score_threshold
        self.mask_threshold = mask_threshold
        self.mask_nms_iou = mask_nms_iou
        self.device = torch.device("cpu")
        self.processor: Any = None
        self.model: Any = None
        self.prompt_tokens: dict[str, dict[str, torch.Tensor]] = {}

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
        self.processor = Sam3Processor.from_pretrained(SAM3_REPO_ID)
        self.model = (
            Sam3Model.from_pretrained(
                SAM3_REPO_ID, dtype=torch.float32, low_cpu_mem_usage=True
            )
            .to(self.device)
            .eval()
        )
        for prompt in PROMPTS:
            tok = self.processor(text=prompt, return_tensors="pt")
            self.prompt_tokens[prompt] = {
                "input_ids": tok["input_ids"].to(self.device),
                "attention_mask": tok["attention_mask"].to(self.device),
            }

    def predict(self, image_path: Path) -> list[dict[str, Any]]:
        img = Image.open(image_path).convert("RGB")
        width, height = img.size

        candidates: list[dict[str, Any]] = []

        with torch.inference_mode():
            img_inputs = self.processor(images=img, return_tensors="pt")
            pixel_values = img_inputs["pixel_values"].to(self.device)
            vision_embeds = self.model.get_vision_features(pixel_values=pixel_values)

            for prompt in PROMPTS:
                cid = PROMPT_TO_CLASS[prompt]
                tok = self.prompt_tokens[prompt]
                out = self.model(
                    vision_embeds=vision_embeds,
                    input_ids=tok["input_ids"],
                    attention_mask=tok["attention_mask"],
                )
                post = self.processor.post_process_instance_segmentation(
                    out,
                    threshold=self.score_threshold,
                    mask_threshold=self.mask_threshold,
                    target_sizes=[(height, width)],
                )[0]

                scores = post["scores"].cpu().tolist()
                boxes = post["boxes"].cpu().tolist()
                masks = post["masks"].cpu().numpy()

                min_px = MIN_MASK_PIXELS.get(cid, 32)
                for score, box, mask_arr in zip(scores, boxes, masks):
                    mask_bool = mask_arr.astype(bool)
                    if int(mask_bool.sum()) < min_px:
                        continue
                    x1 = max(0.0, min(float(width), float(box[0])))
                    y1 = max(0.0, min(float(height), float(box[1])))
                    x2 = max(0.0, min(float(width), float(box[2])))
                    y2 = max(0.0, min(float(height), float(box[3])))
                    if x2 <= x1 or y2 <= y1:
                        continue
                    candidates.append(
                        {
                            "class_id": cid,
                            "score": float(score),
                            "label_raw": prompt,
                            "box": [round(x1, 1), round(y1, 1), round(x2, 1), round(y2, 1)],
                            "mask": mask_bool,
                        }
                    )

            del vision_embeds, pixel_values

        gc.collect()

        candidates.sort(key=lambda c: c["score"], reverse=True)
        kept_masks_by_class: dict[str, list[np.ndarray]] = {}
        instances: list[dict[str, Any]] = []

        for cand in candidates:
            cid = cand["class_id"]
            mask_bool = cand["mask"]
            prev = kept_masks_by_class.setdefault(cid, [])
            if any(_mask_iou(mask_bool, pm) >= self.mask_nms_iou for pm in prev):
                continue
            prev.append(mask_bool)

            poly = _mask_to_primary_polygon(mask_bool)
            inst: dict[str, Any] = {
                "class_id": cid,
                "score": round(cand["score"], 4),
                "label_raw": cand["label_raw"],
                "rle": _mask_to_rle(mask_bool),
            }
            if poly is not None:
                inst["polygon"] = poly
            if cid in THING_CLASSES or poly is None:
                inst["bbox_xyxy"] = cand["box"]
            instances.append(inst)

        instances.sort(
            key=lambda x: (
                DRAW_ORDER.get(x["class_id"], 99),
                -float(x.get("score", 0.0)),
            )
        )
        return instances
