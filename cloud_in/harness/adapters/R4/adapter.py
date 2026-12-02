"""R4 adapter — Grounding DINO boxes-only scene gate on CPU."""

from __future__ import annotations

from pathlib import Path
from typing import Any

import torch
from PIL import Image
from torchvision.ops import nms
from transformers import AutoModelForZeroShotObjectDetection, AutoProcessor

from cloud_in.harness.adapters.base import StageAdapter

MODEL_ID = "IDEA-Research/grounding-dino-base"

PROMPTS: tuple[str, ...] = (
    "bus shelter",
    "bus stop pavilion",
    "bus stop sign",
)

PROMPT_TO_CLASS: dict[str, str] = {
    "bus shelter": "bus_shelter",
    "bus stop pavilion": "bus_shelter",
    "bus stop sign": "bus_stop_sign",
}

DRAW_ORDER: dict[str, int] = {
    "bus_shelter": 0,
    "bus_stop_sign": 1,
}


class Adapter(StageAdapter):
    stage_id = "R4"
    model_id = MODEL_ID

    def __init__(
        self,
        box_threshold: float = 0.26,
        box_nms_iou: float = 0.50,
    ) -> None:
        self.box_threshold = box_threshold
        self.box_nms_iou = box_nms_iou
        self.device = torch.device("cpu")
        self.processor: Any = None
        self.model: Any = None
        self.prompt_text: str = ". ".join(PROMPTS) + "."
        self.prompt_spans: list[list[int]] = []

    def classes_targeted(self) -> list[str]:
        return ["bus_shelter", "bus_stop_sign"]

    def setup(self) -> None:
        self.processor = AutoProcessor.from_pretrained(MODEL_ID)
        self.model = (
            AutoModelForZeroShotObjectDetection.from_pretrained(MODEL_ID)
            .to(self.device)
            .eval()
        )
        tok_ids = self.processor.tokenizer(self.prompt_text)["input_ids"]
        tokens = self.processor.tokenizer.convert_ids_to_tokens(tok_ids)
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

        inputs = self.processor(
            images=img, text=self.prompt_text, return_tensors="pt"
        )
        inputs = {k: v.to(self.device) for k, v in inputs.items()}

        with torch.inference_mode():
            outputs = self.model(**inputs)

        probs = outputs.logits[0].sigmoid()
        cx, cy, bw, bh = outputs.pred_boxes[0].unbind(-1)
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
            [probs[:, span].max(dim=-1).values for span in self.prompt_spans],
            dim=-1,
        )
        best_scores, best_prompt_idx = span_scores.max(dim=-1)
        keep_mask = best_scores >= self.box_threshold
        if not bool(keep_mask.any()):
            return []

        cand_boxes = boxes_xyxy[keep_mask]
        cand_scores = best_scores[keep_mask]
        cand_pidx = best_prompt_idx[keep_mask]

        instances: list[dict[str, Any]] = []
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
                x1, y1, x2, y2 = [float(v) for v in c_boxes[k].tolist()]
                if x2 <= x1 or y2 <= y1:
                    continue
                instances.append(
                    {
                        "class_id": cid,
                        "score": round(float(c_scores[k]), 4),
                        "label_raw": PROMPTS[int(c_pidx[k])],
                        "bbox_xyxy": [
                            round(x1, 1),
                            round(y1, 1),
                            round(x2, 1),
                            round(y2, 1),
                        ],
                    }
                )

        instances.sort(
            key=lambda x: (
                DRAW_ORDER.get(x["class_id"], 99),
                -float(x.get("score", 0.0)),
            )
        )
        return instances
