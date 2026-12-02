# Research progress

## CURRENT

- **Stage:** R0
- **Model:** Grounded-SAM / LangSAM (open-vocab segmentation)
- **Goal:** install → label `docs/screenshots` copies → overlay viz → Gemini free-form judge (agent); if Gemini fails → `judge_failed`, keep overlays for human review
- **Prompt archive:** `prompts/r0_grounded_sam.md`
- **Status:** planned (prompt drafted; handoff not packed)

## Frozen decisions

- One cloud run = one model
- Judge = cloud agent + Gemini; no fabricated review on API failure
- Inputs = current `docs/screenshots/` only
- No IoU / GT in R0

## Next (queued)

- R1 Mask2Former (Mapillary) — same loop, street classes only
- Further models per `docs/research_plan_snow.md`
