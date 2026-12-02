"""Prediction JSON schema helpers."""

from __future__ import annotations

from typing import Any


ALLOWED_CLASS_IDS = (
    "road",
    "sidewalk",
    "curb",
    "snow",
    "bus_shelter",
    "bus_stop_sign",
)


def normalize_instances(raw: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Validate/normalize adapter output to a stable list of instances."""
    out: list[dict[str, Any]] = []
    for i, item in enumerate(raw or []):
        if not isinstance(item, dict):
            raise TypeError(f"instance {i} must be a dict")
        class_id = item.get("class_id")
        if class_id not in ALLOWED_CLASS_IDS:
            raise ValueError(f"instance {i}: unknown class_id {class_id!r}")
        inst: dict[str, Any] = {"class_id": class_id}
        if "score" in item and item["score"] is not None:
            inst["score"] = float(item["score"])
        if "label_raw" in item:
            inst["label_raw"] = str(item["label_raw"])
        bbox = item.get("bbox_xyxy")
        polygon = item.get("polygon")
        rle = item.get("rle")
        if bbox is not None:
            if len(bbox) != 4:
                raise ValueError(f"instance {i}: bbox_xyxy needs 4 numbers")
            inst["bbox_xyxy"] = [float(x) for x in bbox]
        if polygon is not None:
            inst["polygon"] = [[float(x), float(y)] for x, y in polygon]
        if rle is not None:
            inst["rle"] = rle
        if not any(k in inst for k in ("bbox_xyxy", "polygon", "rle")):
            raise ValueError(f"instance {i}: need bbox_xyxy, polygon, or rle")
        out.append(inst)
    return out


def prediction_document(
    *,
    stage: str,
    model: str,
    image_name: str,
    instances: list[dict[str, Any]],
    extra: dict[str, Any] | None = None,
) -> dict[str, Any]:
    doc: dict[str, Any] = {
        "stage": stage,
        "model": model,
        "image": image_name,
        "instances": normalize_instances(instances),
    }
    if extra:
        doc["extra"] = extra
    return doc
