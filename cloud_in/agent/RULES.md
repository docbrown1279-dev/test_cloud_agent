# Cloud rules — paths and artifacts

## Read

- `cloud_in/agent/**` — instructions
- `cloud_in/inputs/**` — images only (PNG/JPG already copied for the cloud repo)
- `cloud_in/harness/**` — shared eval / viz / schema
- `agent_docs/plans/research_plan_snow.md` — product research context (optional)

Do **not** rely on `docs/` (local-only, gitignored).

## Write

Only under `cloud_out/{STAGE}/` for stage results (plus adapter code under `cloud_in/harness/adapters/`).

After each stage, those paths must land on **`master`** (merge from the stage branch and push) so reports are collected in one place.

### Required layout per stage

```
cloud_out/{STAGE}/
  predictions/
    {image_stem}.json     # boxes and/or polygons / RLE — see harness schema
  overlays/
    {image_stem}.png      # visualization, same stem as input
  notes.md                # install, versions, CPU notes, failures, prompt tweaks
  run_meta.json           # machine-readable status
  review.md               # self-judge or judge_skipped header
```

`{STAGE}` examples: `R0`, `R1`, … (uppercase, match stage file).

### `run_meta.json` (minimum)

```json
{
  "stage": "R0",
  "model": "<exact id>",
  "device": "cpu",
  "status": "ok | failed | cpu_unsupported | judge_skipped",
  "images": ["..."],
  "classes_targeted": ["..."],
  "seconds_total": 0,
  "branch": "cursor/r0-..."
}
```

Use `status: "ok"` when inference+overlays finished even if judge was skipped; if judge skipped, either set `"status": "judge_skipped"` **or** `"status": "ok"` plus `"judge": "skipped"` — prefer **`ok` + `"judge": "skipped"`** when predictions exist; use **`judge_skipped`** only when you want to highlight missing review. Prefer:

- `ok` — predictions + overlays written; `"judge": "self" | "skipped"`
- `failed` — install/inference broken
- `cpu_unsupported` — cannot run on CPU

### Predictions schema

Follow `cloud_in/harness/schema.py` / examples: per image, list of instances with `class_id`, optional `score`, and either `bbox_xyxy` or `polygon` / `rle`. Document any deviation in `notes.md`.
