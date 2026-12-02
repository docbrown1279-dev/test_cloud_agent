"""Overlay visualization for boxes and polygons."""

from __future__ import annotations

from pathlib import Path
from typing import Any

from PIL import Image, ImageDraw

CLASS_COLORS: dict[str, tuple[int, int, int, int]] = {
    "road": (80, 80, 80, 110),
    "sidewalk": (255, 200, 0, 110),
    "curb": (255, 100, 0, 140),
    "snow": (180, 220, 255, 120),
    "bus_shelter": (0, 200, 80, 130),
    "bus_stop_sign": (40, 80, 255, 160),
}


def render_overlay(image_path: Path, instances: list[dict[str, Any]], out_path: Path) -> None:
    base = Image.open(image_path).convert("RGBA")
    layer = Image.new("RGBA", base.size, (0, 0, 0, 0))
    draw = ImageDraw.Draw(layer, "RGBA")

    for inst in instances:
        color = CLASS_COLORS.get(str(inst.get("class_id")), (255, 0, 255, 120))
        label = str(inst.get("class_id"))
        if "polygon" in inst and inst["polygon"]:
            flat = [c for xy in inst["polygon"] for c in xy]
            if len(flat) >= 6:
                draw.polygon(flat, fill=color, outline=color[:3] + (220,))
        if "bbox_xyxy" in inst and inst["bbox_xyxy"]:
            x1, y1, x2, y2 = inst["bbox_xyxy"]
            draw.rectangle([x1, y1, x2, y2], outline=color[:3] + (230,), width=3)
            draw.text((x1 + 3, y1 + 3), label, fill=(255, 255, 255, 255))

    composed = Image.alpha_composite(base, layer).convert("RGB")
    out_path.parent.mkdir(parents=True, exist_ok=True)
    composed.save(out_path)
