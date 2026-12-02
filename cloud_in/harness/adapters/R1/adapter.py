"""R1 adapter — Mask2Former (Mapillary Vistas Panoptic) on CPU."""

from __future__ import annotations

from pathlib import Path
from typing import Any

import cv2
import numpy as np
import torch
from PIL import Image
from transformers import AutoImageProcessor, Mask2FormerForUniversalSegmentation

from cloud_in.harness.adapters.base import StageAdapter

MODEL_ID = "facebook/mask2former-swin-large-mapillary-vistas-panoptic"

MAPILLARY_TO_TARGET: dict[str, str] = {
    "Road": "road",
    "Bike Lane": "road",
    "Crosswalk - Plain": "road",
    "Parking": "road",
    "Service Lane": "road",
    "Lane Marking - Crosswalk": "road",
    "Lane Marking - General": "road",
    "Sidewalk": "sidewalk",
    "Pedestrian Area": "sidewalk",
    "Curb": "curb",
    "Curb Cut": "curb",
    "Snow": "snow",
}

MIN_COMPONENT_PIXELS: dict[str, int] = {
    "road": 100,
    "sidewalk": 64,
    "snow": 64,
    "curb": 24,
}

DRAW_ORDER: tuple[str, ...] = ("road", "snow", "sidewalk", "curb")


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
    stage_id = "R1"
    model_id = MODEL_ID

    def __init__(self) -> None:
        self.device = torch.device("cpu")
        self.processor: Any = None
        self.model: Any = None
        self.id2label: dict[int, str] = {}

    def classes_targeted(self) -> list[str]:
        return ["road", "sidewalk", "curb", "snow"]

    def setup(self) -> None:
        self.processor = AutoImageProcessor.from_pretrained(MODEL_ID)
        self.model = (
            Mask2FormerForUniversalSegmentation.from_pretrained(MODEL_ID)
            .to(self.device)
            .eval()
        )
        self.id2label = {int(k): str(v) for k, v in self.model.config.id2label.items()}

    def predict(self, image_path: Path) -> list[dict[str, Any]]:
        img = Image.open(image_path).convert("RGB")
        inputs = self.processor(images=img, return_tensors="pt")
        inputs = {k: v.to(self.device) for k, v in inputs.items()}

        with torch.no_grad():
            outputs = self.model(**inputs)

        pan = self.processor.post_process_panoptic_segmentation(
            outputs, target_sizes=[(img.height, img.width)]
        )[0]
        seg_map = pan["segmentation"].cpu().numpy()
        segments_info = pan["segments_info"]

        seg_id_to_raw: dict[int, str] = {}
        seg_id_to_target: dict[int, str] = {}
        seg_id_to_score: dict[int, float] = {}

        for s in segments_info:
            sid = int(s["id"])
            lid = int(s["label_id"])
            raw_name = self.id2label.get(lid, str(lid))
            target = MAPILLARY_TO_TARGET.get(raw_name)
            if target is not None:
                seg_id_to_raw[sid] = raw_name
                seg_id_to_target[sid] = target
                seg_id_to_score[sid] = float(s.get("score", 1.0))

        instances: list[dict[str, Any]] = []

        for cid in DRAW_ORDER:
            matching_sids = [sid for sid, t in seg_id_to_target.items() if t == cid]
            if not matching_sids:
                continue
            class_mask = np.isin(seg_map, matching_sids)
            if not class_mask.any():
                continue

            num_labels, comp_labels, stats, _ = cv2.connectedComponentsWithStats(
                class_mask.astype(np.uint8), connectivity=8
            )
            min_px = MIN_COMPONENT_PIXELS.get(cid, 64)

            comp_ids = [
                comp_idx
                for comp_idx in range(1, num_labels)
                if int(stats[comp_idx, cv2.CC_STAT_AREA]) >= min_px
            ]
            comp_ids.sort(
                key=lambda idx: int(stats[idx, cv2.CC_STAT_AREA]), reverse=True
            )

            for comp_idx in comp_ids:
                comp_mask = comp_labels == comp_idx
                poly = _component_to_polygon(comp_mask)
                if poly is None:
                    continue

                present_sids, present_counts = np.unique(
                    seg_map[comp_mask], return_counts=True
                )
                weighted_score = float(
                    sum(
                        seg_id_to_score.get(int(s_id), 1.0) * int(cnt)
                        for s_id, cnt in zip(present_sids, present_counts)
                    )
                    / max(1, int(present_counts.sum()))
                )
                raw_names = sorted(
                    {
                        seg_id_to_raw[int(s_id)]
                        for s_id in present_sids
                        if int(s_id) in seg_id_to_raw
                    }
                )

                instances.append(
                    {
                        "class_id": cid,
                        "score": round(weighted_score, 4),
                        "label_raw": " + ".join(raw_names),
                        "polygon": poly,
                        "rle": _mask_to_rle(comp_mask),
                    }
                )

        return instances
