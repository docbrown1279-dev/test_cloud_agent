# Self-judge (no external APIs)

After overlays exist for a stage:

## Prefer

Open each `cloud_out/{STAGE}/overlays/*.png` (and glance at the source under `cloud_in/inputs/`). Write `cloud_out/{STAGE}/review.md`:

- Per image: which target classes of **this stage** look present in the photo; what the overlay got roughly right / wrong / missed
- Grade for auto-labeling: `useful` | `weak` | `unusable`
- Short overall recommendation: keep / retry prompts / drop model / use only in hybrid

Be honest and brief. This is a **heuristic** review by you (the agent), not ground truth.

## If you cannot judge

Examples: tools cannot display images; you are unsure; context too weak.

1. Put at the top of `review.md`:

   ```
   judge_skipped: agent could not reliably review overlays.
   ```

2. Set `"judge": "skipped"` in `run_meta.json`.
3. **Do not** invent per-image grades or fake confidence.
4. Leave predictions + overlays for human review.

## Never

- Call Gemini / OpenAI / other vision APIs
- Invent IoU or GT
- Skip writing `review.md` entirely (always write the file, even if only the skip header)
