"""Standard eval loop: load adapter → predict all inputs → overlays + JSON."""

from __future__ import annotations

import argparse
import importlib
import json
import time
from pathlib import Path

from cloud_in.harness import judge_self, schema, viz

REPO_ROOT = Path(__file__).resolve().parents[2]
INPUTS = REPO_ROOT / "cloud_in" / "inputs"
OUT_ROOT = REPO_ROOT / "cloud_out"


def _load_adapter(stage: str):
    """Prefer adapters.{stage}.adapter.Adapter; fall back to helpful error."""
    module_name = f"cloud_in.harness.adapters.{stage}.adapter"
    try:
        mod = importlib.import_module(module_name)
    except ModuleNotFoundError as e:
        raise SystemExit(
            f"Missing adapter for {stage}. Create "
            f"cloud_in/harness/adapters/{stage}/adapter.py with class Adapter({e})"
        ) from e
    if not hasattr(mod, "Adapter"):
        raise SystemExit(f"{module_name} must define class Adapter")
    return mod.Adapter()


def _list_images() -> list[Path]:
    files = sorted(
        p
        for p in INPUTS.iterdir()
        if p.suffix.lower() in {".png", ".jpg", ".jpeg", ".webp"}
    )
    if not files:
        raise SystemExit(f"No images in {INPUTS}")
    return files


def main() -> None:
    parser = argparse.ArgumentParser(description="CPU research eval harness")
    parser.add_argument("--stage", required=True, help="Stage id, e.g. R0")
    parser.add_argument(
        "--judge-template",
        action="store_true",
        help="Write empty review template (agent fills or skips)",
    )
    args = parser.parse_args()
    stage = args.stage.upper()

    adapter = _load_adapter(stage)
    t0 = time.time()
    try:
        adapter.setup()
    except Exception as e:  # noqa: BLE001 — surface to run_meta
        out_dir = OUT_ROOT / stage
        out_dir.mkdir(parents=True, exist_ok=True)
        meta = {
            "stage": stage,
            "model": getattr(adapter, "model_id", "unknown"),
            "device": "cpu",
            "status": "cpu_unsupported"
            if "cpu" in str(e).lower() or "cuda" in str(e).lower()
            else "failed",
            "error": str(e),
            "images": [],
            "classes_targeted": list(getattr(adapter, "classes_targeted", lambda: [])()),
            "seconds_total": round(time.time() - t0, 2),
        }
        (out_dir / "run_meta.json").write_text(
            json.dumps(meta, ensure_ascii=False, indent=2), encoding="utf-8"
        )
        (out_dir / "notes.md").write_text(
            f"# Notes {stage}\n\nsetup failed:\n\n```\n{e}\n```\n",
            encoding="utf-8",
        )
        judge_self.write_judge_skipped(out_dir / "review.md", reason="setup failed")
        raise SystemExit(2) from e

    images = _list_images()
    out_dir = OUT_ROOT / stage
    pred_dir = out_dir / "predictions"
    overlay_dir = out_dir / "overlays"
    pred_dir.mkdir(parents=True, exist_ok=True)
    overlay_dir.mkdir(parents=True, exist_ok=True)

    stems: list[str] = []
    for img in images:
        stems.append(img.stem)
        instances = schema.normalize_instances(adapter.predict(img))
        doc = schema.prediction_document(
            stage=stage,
            model=getattr(adapter, "model_id", "unknown"),
            image_name=img.name,
            instances=instances,
        )
        (pred_dir / f"{img.stem}.json").write_text(
            json.dumps(doc, ensure_ascii=False, indent=2), encoding="utf-8"
        )
        viz.render_overlay(img, instances, overlay_dir / f"{img.stem}.png")

    meta = {
        "stage": stage,
        "model": getattr(adapter, "model_id", "unknown"),
        "device": "cpu",
        "status": "ok",
        "judge": "pending",
        "images": [p.name for p in images],
        "classes_targeted": list(getattr(adapter, "classes_targeted", lambda: [])()),
        "seconds_total": round(time.time() - t0, 2),
    }
    (out_dir / "run_meta.json").write_text(
        json.dumps(meta, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    notes = out_dir / "notes.md"
    if not notes.exists():
        notes.write_text(
            f"# Notes {stage}\n\n- model: {meta['model']}\n"
            f"- images: {len(images)}\n- device: cpu\n",
            encoding="utf-8",
        )
    if args.judge_template or not (out_dir / "review.md").exists():
        judge_self.write_review_template(out_dir / "review.md", stage, stems)
    print(f"OK {stage}: {len(images)} images → {out_dir}")


if __name__ == "__main__":
    main()
