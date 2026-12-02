# R4 — Grounding DINO (boxes only)

**Stage id:** `R4`  
**Family:** open-vocab detection (C)  
**Branch slug:** `cursor/r4-grounding-dino`

## Goal

Presence / boxes for stop pavilion and stop sign (scene gate).

## Classes / prompts

`bus_shelter`, `bus_stop_sign` via prompts like `bus shelter`, `bus stop pavilion`, `bus stop sign`.  
Stuff classes (road/sidewalk/…) = **n/a** for this stage.

## Install (CPU)

Grounding DINO (or HF equivalent) CPU inference.

## Adapter

`cloud_in/harness/adapters/R4/` — instances with `bbox_xyxy` (masks optional).

## Overlays

Draw boxes + labels (harness viz supports boxes).
