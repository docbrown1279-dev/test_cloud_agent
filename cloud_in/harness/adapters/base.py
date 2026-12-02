"""Adapter contract for one research stage."""

from __future__ import annotations

from abc import ABC, abstractmethod
from pathlib import Path
from typing import Any


class StageAdapter(ABC):
    """Implement one class per stage under adapters/{STAGE}/."""

    stage_id: str
    model_id: str

    @abstractmethod
    def setup(self) -> None:
        """Load weights on CPU. Raise RuntimeError if CPU unsupported."""

    @abstractmethod
    def predict(self, image_path: Path) -> list[dict[str, Any]]:
        """Return list of instance dicts (see schema.normalize_instances)."""

    def classes_targeted(self) -> list[str]:
        return []
