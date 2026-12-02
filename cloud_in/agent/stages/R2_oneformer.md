# R2 — OneFormer (Mapillary)

**Stage id:** `R2`  
**Family:** street-domain panoptic (A)  
**Branch slug:** `cursor/r2-oneformer`

## Goal

Alternative Mapillary panoptic vs R1 on the same classes.

## Classes

`road`, `sidewalk`, `curb`, `snow` only. Shelter/sign = n/a.

## Install (CPU)

OneFormer + Mapillary weights on PyTorch CPU. No CUDA-only dead ends without reporting `cpu_unsupported`.

## Adapter

`cloud_in/harness/adapters/R2/` same contract as R1.
