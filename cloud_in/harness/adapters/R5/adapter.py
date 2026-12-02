"""R5 adapter — YOLO-World v2-X boxes-only scene gate on CPU."""

from __future__ import annotations

from pathlib import Path
from typing import Any

import torch
from torchvision.ops import nms
from ultralytics import YOLOWorld

from cloud_in.harness.adapters.base import StageAdapter

REPO_ROOT = Path(__file__).resolve().parents[4]
WEIGHTS_PATH = REPO_ROOT / "models" / "yolo_world" / "yolov8x-worldv2.pt"
MODEL_ID = "ultralytics/yolov8x-worldv2"

PROMPTS: list[str] = [
    "bus shelter",
    "bus stop pavilion",
    "bus stop sign",
]

PROMPT_TO_CLASS: dict[str, str] = {
    "bus shelter": "bus_shelter",
    "bus stop pavilion": "bus_shelter",
    "bus stop sign": "bus_stop_sign",
}

CLASS_CONF_THRESHOLDS: dict[str, float] = {
    "bus_shelter": 0.07,
    "bus_stop_sign": 0.045,
}

DRAW_ORDER: dict[str, int] = {
    "bus_shelter": 0,
    "bus_stop_sign": 1,
}


class Adapter(StageAdapter):
    stage_id = "R5"
    model_id = MODEL_ID

    def __init__(self, imgsz: int = 1280, nms_iou: float = 0.50) -> None:
        self.imgsz = imgsz
        self.nms_iou = nms_iou
        self.min_conf = min(CLASS_CONF_THRESHOLDS.values())
        self.model: Any = None

    def classes_targeted(self) -> list[str]:
        return ["bus_shelter", "bus_stop_sign"]

    def setup(self) -> None:
        WEIGHTS_PATH.parent.mkdir(parents=True, exist_ok=True)
        self.model = YOLOWorld(str(WEIGHTS_PATH))
        self.model.to("cpu")
        self.model.set_classes(PROMPTS)

    def predict(self, image_path: Path) -> list[dict[str, Any]]:
        res = self.model.predict(
            str(image_path),
            device="cpu",
            conf=self.min_conf,
            imgsz=self.imgsz,
            verbose=False,
        )[0]

        if res.boxes is None or len(res.boxes) == 0:
            return []

        raw_boxes = res.boxes.xyxy.cpu()
        raw_confs = res.boxes.conf.cpu()
        raw_cls = res.boxes.cls.cpu().tolist()

        by_class: dict[str, list[tuple[list[float], float, str]]] = {}
        for idx, cls_idx in enumerate(raw_cls):
            prompt = PROMPTS[int(cls_idx)]
            cid = PROMPT_TO_CLASS[prompt]
            score = float(raw_confs[idx].item())
            if score < CLASS_CONF_THRESHOLDS[cid]:
                continue
            box = [float(v) for v in raw_boxes[idx].tolist()]
            if box[2] <= box[0] or box[3] <= box[1]:
                continue
            by_class.setdefault(cid, []).append((box, score, prompt))

        instances: list[dict[str, Any]] = []
        for cid, items in by_class.items():
            boxes_t = torch.tensor([it[0] for it in items], dtype=torch.float32)
            scores_t = torch.tensor([it[1] for it in items], dtype=torch.float32)
            keep = nms(boxes_t, scores_t, iou_threshold=self.nms_iou).tolist()
            for k in keep:
                bx, sc, prompt = items[k]
                instances.append(
                    {
                        "class_id": cid,
                        "score": round(sc, 4),
                        "label_raw": prompt,
                        "bbox_xyxy": [round(v, 1) for v in bx],
                    }
                )

        instances.sort(
            key=lambda x: (
                DRAW_ORDER.get(x["class_id"], 99),
                -float(x.get("score", 0.0)),
            )
        )
        return instances
