# R0 — Grounded-SAM / LangSAM

**Stage id:** `R0`  
**Family:** open-vocab segmentation (B)  
**Branch slug:** `cursor/r0-grounded-sam`

## Goal

One open-vocab stack as auto-label smoke on all `cloud_in/inputs/` images (CPU).

## Classes / prompts

Target summary ids: `road`, `sidewalk`, `curb`, `snow`, `bus_shelter`, `bus_stop_sign`.

Text prompts to try (log changes in `notes.md`):

```
road
sidewalk
curb
snow
snow pile
slush
bus shelter
bus stop pavilion
bus stop sign
```

Map aliases: shelter/pavilion → `bus_shelter`; stop sign → `bus_stop_sign`; snow pile/slush → `snow` (keep raw prompt hits in JSON).

## Install (CPU)

Pick **one** working open-source stack (Grounded-SAM **or** LangSAM equivalent). Document exact repos, commits, weights.

- PyTorch **CPU** build; OpenCV; Pillow
- Do not require CUDA. If the only path is GPU-only → `cpu_unsupported`

## Adapter

Implement `cloud_in/harness/adapters/R0/` so `run_eval` can call `predict(image_path) -> list[Instance]`.

## Out of scope

Other models (Mask2Former, YOLO, …). Fine-tune. External APIs. IoU/GT.
