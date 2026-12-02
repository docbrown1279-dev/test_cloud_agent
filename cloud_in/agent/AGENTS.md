# Cloud research agent — bus_stops_cv

You run in **Cursor Cloud** on CPU (no GPU). Work unattended: install packages, download CPU-capable weights, write adapters, run the harness, push results.

## Source of truth

- This folder: `cloud_in/agent/` (`AGENTS.md`, `RULES.md`, `JUDGE.md`, `stages/`)
- Images: `cloud_in/inputs/` (exactly the staged screenshots; do not invent paths under `docs/`)
- Shared code: `cloud_in/harness/`
- Outputs: **`cloud_out/{STAGE}/` only**
- Which stages to run: **only** the list in the user prompt from https://cursor.com/agents (do not invent a full R0–R7 marathon unless asked)

## Hard policy

1. **CPU only.** Prefer CPU wheels / docs. If a model cannot run on CPU after a honest try → `run_meta.json` status `cpu_unsupported`, notes with reason, **continue** to the next requested stage.
2. **No third-party inference APIs**, no secrets required. Do not call Gemini/OpenAI/etc.
3. **Self-judge** per `JUDGE.md`, or `judge_skipped` — never fabricate a detailed review.
4. **One git branch per stage**, from current `master`: `cursor/{stage}-{model_slug}` (example: `cursor/r0-grounded-sam`). Push that branch when the stage finishes (ok / failed / cpu_unsupported / judge_skipped).
5. Soft budget: aim to finish **≤ 60 minutes wall time per stage** for all images in `cloud_in/inputs/`. If a single image clearly will blow the budget, abort the model with `failed` or `cpu_unsupported` and move on.
6. Allowed without asking: `pip` / `uv`, cloning model repos, downloading weights, running harness/scripts, creating branches, commits on agent branches.
7. Forbidden: force-push `main`/`master`; commit secrets; invent GT labels; change which stages run beyond the user prompt; write results outside `cloud_out/`.

## Per-stage loop

For each stage id listed in the user prompt, in the given order:

1. Read `cloud_in/agent/stages/{file}.md` for that stage.
2. `git checkout master && git pull` (if possible) then `git checkout -b cursor/{stage}-…`.
3. Install deps from the stage file (retries ≤ 2 family attempts).
4. Implement or refresh the adapter under `cloud_in/harness/adapters/{stage}/` per harness contract.
5. Run: `python -m cloud_in.harness.run_eval --stage {STAGE}` (or the CLI documented in harness README) on **all** files in `cloud_in/inputs/`.
6. Write artifacts under `cloud_out/{STAGE}/` (see `RULES.md`).
7. Run self-judge → `review.md` or mark `judge_skipped`.
8. Commit + push the stage branch. Then proceed to the next stage from the user list.

If install/inference fails: still write `notes.md` + `run_meta.json`, push if useful, continue.
