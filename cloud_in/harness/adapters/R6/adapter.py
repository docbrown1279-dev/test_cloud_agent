"""Stage R6: SegFormer street-domain semantic segmentation on CPU.

Note on checkpoint availability:
Neither NVlabs/SegFormer nor OpenMMLab mmsegmentation nor HuggingFace Hub provides
a public Mapillary Vistas (65/124-class) SegFormer checkpoint. Official NVlabs
street-scene checkpoints are trained on Cityscapes (19 classes, up to B5 at
1024x1024), which includes `road` (0) and `sidewalk` (1) but lacks `curb` and
`snow` in its label space. Community `segments/sidewalk-semantic` SegFormer
checkpoints include `flat-curb` (still no `snow`) but exhibit strong pedestrian-POV
viewpoint bias on dashcam street scenes (labeling main carriageways as sidewalk).
We therefore evaluate NVIDIA's official `nvidia/segformer-b5-finetuned-cityscapes-1024-1024`
on CPU and document taxonomy coverage in `notes.md` and `review.md`.
"""

from __future__ import annotations

import os
from pathlib import Path
from typing import Any

import cv2
import numpy as np
import torch
import torch.nn.functional as F
from PIL import Image
from transformers import SegformerForSemanticSegmentation, SegformerImageProcessor

from cloud_in.harness.adapters.base import StageAdapter

DEFAULT_MODEL_ID = "nvidia/segformer-b5-finetuned-cityscapes-1024-1024"

# Cityscapes trainId taxonomy: 0 -> road, 1 -> sidewalk.
# (`curb` and `snow` are not present in Cityscapes 19-class label space.)
CITYSCAPES_TO_TARGET: dict[int, str] = {
    0: "road",
    1: "sidewalk",
}

MIN_COMPONENT_PIXELS: dict[str, int] = {
    "road": 100,
    "sidewalk": 64,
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


def _component_to_polygon(
    comp_mask: np.ndarray, epsilon_px: float = 1.2
) -> list[list[float]] | None:
    """Extract outer boundary contour of a connected component as [[x, y], ...]."""
    mask_u8 = comp_mask.astype(np.uint8) * 255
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


class Adapter(StageAdapter):
    stage_id = "R6"
    model_id = DEFAULT_MODEL_ID

    def __init__(self) -> None:
        self.model_id = os.environ.get("R6_MODEL_ID", DEFAULT_MODEL_ID)
        self.device = torch.device("cpu")
        self.processor: SegformerImageProcessor | None = None
        self.model: SegformerForSemanticSegmentation | None = None

    def classes_targeted(self) -> list[str]:
        return ["road", "sidewalk", "curb", "snow"]

    def setup(self) -> None:
        torch.set_num_threads(min(4, os.cpu_count() or 4))
        self.processor = SegformerImageProcessor.from_pretrained(self.model_id)
        self.model = SegformerForSemanticSegmentation.from_pretrained(
            self.model_id,
            low_cpu_mem_usage=True,
        )
        self.model.to(self.device)
        self.model.eval()

    def predict(self, image_path: Path) -> list[dict[str, Any]]:
        if self.processor is None or self.model is None:
            raise RuntimeError("Adapter.setup() must be called before predict().")

        pil_img = Image.open(image_path).convert("RGB")
        width, height = pil_img.size

        inputs = self.processor(images=pil_img, return_tensors="pt")
        inputs = {
            k: (v.to(self.device) if isinstance(v, torch.Tensor) else v)
            for k, v in inputs.items()
        }

        with torch.inference_mode():
            outputs = self.model(**inputs)
            upsampled_logits = F.interpolate(
                outputs.logits,
                size=(height, width),
                mode="bilinear",
                align_corners=False,
            )[0]
            probs = torch.softmax(upsampled_logits, dim=0)
            pred_map = torch.argmax(probs, dim=0).cpu().numpy()
            probs_np = probs.cpu().numpy()

        instances: list[dict[str, Any]] = []
        for src_id, target_cls in CITYSCAPES_TO_TARGET.items():
            min_px = MIN_COMPONENT_PIXELS.get(target_cls, 64)
            class_mask = (pred_map == src_id).astype(np.uint8)
            if int(class_mask.sum()) < min_px:
                continue

            num_labels, cc_map, stats, _ = cv2.connectedComponentsWithStats(
                class_mask, connectivity=8
            )
            cls_prob_map = probs_np[src_id]
            raw_label = str(self.model.config.id2label.get(src_id, str(src_id)))

            comp_ids = [
                cc_idx
                for cc_idx in range(1, num_labels)
                if int(stats[cc_idx, cv2.CC_STAT_AREA]) >= min_px
            ]
            comp_ids.sort(
                key=lambda idx: int(stats[idx, cv2.CC_STAT_AREA]), reverse=True
            )

            for cc_idx in comp_ids:
                comp_bool = cc_map == cc_idx
                poly = _component_to_polygon(comp_bool)
                if poly is None:
                    continue
                mean_score = float(cls_prob_map[comp_bool].mean())
                x = float(stats[cc_idx, cv2.CC_STAT_LEFT])
                y = float(stats[cc_idx, cv2.CC_STAT_TOP])
                w = float(stats[cc_idx, cv2.CC_STAT_WIDTH])
                h = float(stats[cc_idx, cv2.CC_STAT_HEIGHT])
                instances.append(
                    {
                        "class_id": target_cls,
                        "score": round(mean_score, 4),
                        "label_raw": raw_label,
                        "bbox_xyxy": [
                            round(x, 1),
                            round(y, 1),
                            round(x + w, 1),
                            round(y + h, 1),
                        ],
                        "polygon": poly,
                        "rle": _mask_to_rle(comp_bool),
                    }
                )

        return instances
