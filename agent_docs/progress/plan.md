# Research progress

## CURRENT

- **SoT (brief):** `agent_docs/plans/research_plan_snow.md` (local `docs/` is gitignored)
- **Cloud pack:** `cloud_in/agent/` + `cloud_in/harness/` + `cloud_in/inputs/`
- **Outputs:** `cloud_out/{STAGE}/`
- **Device:** CPU only (Cursor Cloud has no GPU)
- **Judge:** self-review or `judge_skipped` — no external APIs
- **Report:** `agent_docs/reports/research_report_snow.md`
- **Status:** R0–R7 done on CPU; recommendation and zone rule written

## Stage board

| Stage | Model | Status |
|---|---|---|
| R0 | Grounded-SAM / LangSAM | done (weak, hybrid only) |
| R1 | Mask2Former | done (useful, primary stuff) |
| R2 | OneFormer | done (useful, secondary stuff) |
| R3 | SAM 3 | done (useful, primary shelter/sign) |
| R4 | Grounding DINO | done (weak boxes, high recall) |
| R5 | YOLO-World | done (weak boxes, fast gate) |
| R6 | SegFormer | done (weak, drop) |
| R7 | CAT-Seg | done (useful as shelter check) |
| R-rec | final report | done |
| R-synth / R-gt / R-hybrid | later | planned |

## Frozen decisions

- Screenshots for cloud live in `cloud_in/inputs/` (copied from local `docs/screenshots/`)
- `docs/` gitignored
- Results only in `cloud_out/`
- One branch per stage; stage order only in UI prompt
- Soft budget ≤ 60 min / stage for all inputs
