# Research progress

## CURRENT

- **SoT (brief):** `agent_docs/plans/research_plan_snow.md` (local `docs/` is gitignored)
- **Cloud pack:** `cloud_in/agent/` + `cloud_in/harness/` + `cloud_in/inputs/`
- **Outputs:** `cloud_out/{STAGE}/`
- **Device:** CPU only (Cursor Cloud has no GPU)
- **Judge:** self-review or `judge_skipped` — no external APIs
- **Next run:** user picks stages in UI prompt on cursor.com/agents (start R0 or R0+R1)
- **Status:** cloud pack ready on disk; push to research remote then launch

## Stage board

| Stage | Model | Status |
|---|---|---|
| R0 | Grounded-SAM / LangSAM | ready (adapter stub) |
| R1 | Mask2Former | ready (stage file) |
| R2 | OneFormer | ready |
| R3 | SAM 3 | ready |
| R4 | Grounding DINO | ready |
| R5 | YOLO-World | ready |
| R6 | SegFormer | ready |
| R7 | CAT-Seg | ready |
| R-synth / R-gt / R-hybrid / R-rec | later | planned |

## Frozen decisions

- Screenshots for cloud live in `cloud_in/inputs/` (copied from local `docs/screenshots/`)
- `docs/` gitignored
- Results only in `cloud_out/`
- Work branch per stage; **merge `cloud_out/{STAGE}/` into `master` and push** so reports live on one branch
- Stage order only in UI prompt
- Soft budget ≤ 60 min / stage for all inputs
