# R1 — Mask2Former (Mapillary Vistas)

**Stage id:** `R1`  
**Family:** street-domain panoptic (A)  
**Branch slug:** `cursor/r1-mask2former`

## Goal

Stuff baseline on winter stop photos: road / sidewalk / curb / snow.

## Classes

Only: `road`, `sidewalk`, `curb`, `snow` (map from Mapillary label names; document mapping in `notes.md`).  
`bus_shelter` / `bus_stop_sign` = **n/a** (do not penalize absence in self-judge).

## Install (CPU)

- PyTorch CPU + a Mask2Former Mapillary checkpoint via `transformers` or detectron2/Mask2Former — whichever runs on CPU
- If no CPU path → `cpu_unsupported`

## Adapter

`cloud_in/harness/adapters/R1/` → panoptic/semantic masks converted to harness `Instance` list (stuff regions ok as polygons or RLE).

## Out of scope

Open-vocab shelter/sign; other backbones; fine-tune; APIs.
