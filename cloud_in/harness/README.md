# Harness — standard CPU eval

## Run (from repo root)

```bash
PYTHONPATH=. python -m cloud_in.harness.run_eval --stage R0
```

Requires `cloud_in/harness/adapters/R0/adapter.py` with:

```python
from pathlib import Path
from cloud_in.harness.adapters.base import StageAdapter

class Adapter(StageAdapter):
    stage_id = "R0"
    model_id = "..."
    def setup(self) -> None: ...
    def predict(self, image_path: Path) -> list[dict]: ...
    def classes_targeted(self) -> list[str]: ...
```

## Outputs

Written under `cloud_out/{STAGE}/` — predictions JSON, overlay PNGs, notes, run_meta, review scaffold.

## Dependencies (harness core)

```bash
pip install pillow
```

Model stacks are installed per stage file under `cloud_in/agent/stages/`.
