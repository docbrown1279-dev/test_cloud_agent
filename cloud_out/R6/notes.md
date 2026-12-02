# Notes — R6 (SegFormer Street-Domain Semantic Baseline on CPU)

## Stack & Exact Versions

- **Architecture:** SegFormer MiT-B5 encoder + lightweight all-MLP semantic segmentation head (`nvidia/segformer-b5-finetuned-cityscapes-1024-1024`, input resize `1024x1024`), executed purely on CPU via HuggingFace `transformers` (`SegformerForSemanticSegmentation` + `SegformerImageProcessor`).
- **Hardware:** 4-vCPU Linux VM (CPU only, no GPU).
- **Python & packages:**
  - Python `3.12.3`
  - `torch==2.15.0+cpu`, `torchvision==0.29.2+cpu`
  - `transformers==5.25.1`
  - `opencv-python-headless==5.1.0.95`
  - `pillow==13.0.0`
  - `safetensors==0.8.0`, `huggingface-hub==2.5.0`

## Checkpoint Availability Finding (Mapillary Vistas vs Cityscapes)

- `R6_segformer.md` requests a lighter Family A street-domain SegFormer semantic baseline (nominally Mapillary Vistas) for `road`, `sidewalk`, `curb`, `snow`.
- **Empirical finding:** Neither `NVlabs/SegFormer` nor OpenMMLab `mmsegmentation` nor HuggingFace Hub published a 65-class or 124-class Mapillary Vistas SegFormer checkpoint. Official NVlabs SegFormer checkpoints were released exclusively on **ADE20K** (`512x512` / `640x640`, no `curb` or `snow`) and **Cityscapes** (`1024x1024`, 19 street classes, no `curb` or `snow`).
- Community `segments/sidewalk-semantic` checkpoints (e.g. `nickmuchi/segformer-b4-finetuned-segments-sidewalk`, 35 classes at `512x512`) add `flat-curb` (still no `snow`), but were also tested during setup and exhibited strong pedestrian-ego viewpoint bias on dashcam street scenes (misclassifying the main asphalt carriageway at `med_x ~ 380/920` as `flat-sidewalk`).
- We therefore evaluate NVIDIA's flagship street-driving checkpoint **`nvidia/segformer-b5-finetuned-cityscapes-1024-1024`** on CPU to establish an honest SegFormer street-domain baseline.

## Label Mapping

| Target `class_id` | Cityscapes `trainId` (`id2label`) | Notes |
|---|---|---|
| `road` | `0: road` | Covered natively |
| `sidewalk` | `1: sidewalk` | Covered natively (often absorbs snow-covered sidewalk zones due to missing `snow` class) |
| `curb` | *(not in Cityscapes 19-class taxonomy)* | `0` predictions across all frames |
| `snow` | *(not in Cityscapes 19-class taxonomy)* | `0` predictions across all frames |
| `bus_shelter`, `bus_stop_sign` | `n/a` (per `R6_segformer.md`) | Out of scope for Stage R6 |

## Mask-to-Instance Conversion

- Bilinearly upsample `outputs.logits` to native image `(H, W)`, compute per-pixel `softmax` probabilities and `argmax` class IDs.
- Extract 8-connected components per target class (`road >= 100 px`, `sidewalk >= 64 px`), compute mean class softmax probability over each component as `score`, extract `cv2.approxPolyDP(..., epsilon=1.2)` outer boundary `polygon`, bounding box `bbox_xyxy`, and row-major `rle`.

## CPU Runtime

- Model load + 10 images: **`43.81 s` total** (~`4.3 s` per image at `1024x1024` on 4-core CPU — ~`2.8×` faster than R2 OneFormer Swin-L at `122.41 s`, though slower than R1 Mask2Former at `384x1333` default resize).
