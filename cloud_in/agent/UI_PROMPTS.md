# Paste prompts for https://cursor.com/agents

Base: repo with this tree on `master`. Stages to run = **only** what you list below.

## Smoke (1–2 stages)

```
Follow cloud_in/agent/AGENTS.md, RULES.md, JUDGE.md.

Run stages in order: R0, then R1.
Stage specs: cloud_in/agent/stages/

Rules:
- CPU only (no GPU). If a model cannot run on CPU → cloud_out/{STAGE}/run_meta.json status cpu_unsupported, notes, continue.
- No external inference APIs / no secrets.
- Inputs: cloud_in/inputs/ only.
- Outputs: cloud_out/{STAGE}/ (predictions, overlays, notes.md, run_meta.json, review.md).
- Work on branch cursor/{stage}-… from master; implement adapter under cloud_in/harness/adapters/{STAGE}/; run: PYTHONPATH=. python -m cloud_in.harness.run_eval --stage {STAGE}
- Self-judge per JUDGE.md or judge_skipped — do not invent reviews.
- When a stage finishes: merge cloud_out/{STAGE}/ (and adapter) into master and push master (no force-push). Keep the stage branch as optional audit trail.
```

## Night batch (all models)

Same text, but replace the stage line with:

```
Run stages in order: R0, R1, R2, R3, R4, R5, R6, R7.
```
