# R6 — SegFormer (Mapillary)

**Stage id:** `R6`  
**Family:** street-domain semantic (A)  
**Branch slug:** `cursor/r6-segformer`

## Goal

Lighter semantic baseline for road / sidewalk / curb / snow.

## Classes

`road`, `sidewalk`, `curb`, `snow` only. Shelter/sign = n/a.

## Install (CPU)

SegFormer Mapillary (e.g. `transformers`) on CPU.

## Adapter

`cloud_in/harness/adapters/R6/` — semantic regions as instances/polygons.
