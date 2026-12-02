"""R0 stub — Cloud agent replaces setup/predict with Grounded-SAM / LangSAM."""

from __future__ import annotations

from pathlib import Path
from typing import Any

from cloud_in.harness.adapters.base import StageAdapter


class Adapter(StageAdapter):
    stage_id = "R0"
    model_id = "grounded-sam-or-langsam-TODO"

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
        raise RuntimeError(
            "R0 adapter not implemented yet. Install a CPU Grounded-SAM/LangSAM "
            "stack and implement predict(). If CPU is impossible, raise with 'cpu'."
        )

    def predict(self, image_path: Path) -> list[dict[str, Any]]:
        raise RuntimeError(f"R0 predict not implemented for {image_path}")
