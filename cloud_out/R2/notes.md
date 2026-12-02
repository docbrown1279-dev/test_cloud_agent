# Notes — R2 (OneFormer Mapillary Vistas Panoptic on CPU)

## Stack & Exact Versions

- **Architecture:** OneFormer with Swin-Large backbone trained on Mapillary Vistas v1.2 Unified/Panoptic (65 classes, 250 object queries, task-conditioned with `task_inputs=["panoptic"]`), executed purely on CPU via HuggingFace `transformers` (`OneFormerForUniversalSegmentation` + `OneFormerProcessor`).
- **Hardware:** 4-vCPU Linux VM (CPU only, no GPU).
- **Python & packages:**
  - Python `3.12.3`
  - `torch==2.15.0+cpu`, `torchvision==0.29.2+cpu`
  - `transformers==5.25.1`
  - `opencv-python-headless==5.1.0.95`
  - `pillow==13.0.0`
  - `scipy==1.18.1`, `safetensors==0.8.0`, `huggingface-hub==2.5.0`
- **Model checkpoint:**
  - Official SHI-Labs Mapillary Vistas Swin-L checkpoint: `https://shi-labs.com/projects/oneformer/mapillary/250_16_swin_l_oneformer_mapillary_300k.pth` (`949,641,907` bytes, config `configs/mapillary_vistas/swin/oneformer_swin_large_bs16_300k.yaml`).
  - Why direct Detectron2 -> HF state_dict mapping: `shi-labs` only uploaded ADE20K, Cityscapes, and COCO checkpoints to HuggingFace Hub (which lack a `Snow` class), whereas the official `SHI-Labs/OneFormer` repo requires Detectron2 + custom CUDA `MSDeformAttn` ops. Mapping the official `250_16_swin_l_oneformer_mapillary_300k.pth` weights into HuggingFace `OneFormerForUniversalSegmentation` (initialized from `shi-labs/oneformer_cityscapes_swin_large` architecture config adjusted to `num_classes=65`, `ignore_value=65`, `num_queries=250`) runs natively on CPU using `transformers`'s pure-PyTorch `F.grid_sample` multiscale deformable attention. All inference weights (backbone, pixel decoder, query/mask transformer, task MLP) load with `strict=True` (the 83 training-only contrastive `text_encoder`/`text_projector`/`prompt_ctx`/`criterion` tensors are unused at inference).
  - Input resize set to `shortest_edge=1024, longest_edge=2048` (instead of Detectron2's `2048x2048` test scale) to keep CPU wall time around ~12 s/frame while slightly upsampling the `~910x530` input frames.

## Mapillary Vistas Label Mapping

Same contract as R1 (`road`, `sidewalk`, `curb`, `snow` only; `bus_shelter` / `bus_stop_sign` = `n/a`):

| Target `class_id` | Mapped Mapillary Vistas v1.2 labels (`0-idx: name`) |
|---|---|
| `road` | `13: Road`, `7: Bike Lane`, `8: Crosswalk - Plain`, `10: Parking`, `14: Service Lane`, `23: Lane Marking - Crosswalk`, `24: Lane Marking - General` |
| `sidewalk` | `15: Sidewalk`, `11: Pedestrian Area` |
| `curb` | `2: Curb`, `9: Curb Cut` |
| `snow` | `28: Snow` |

Stuff category IDs (`isthing == False`) are passed via `label_ids_to_fuse` during `post_process_panoptic_segmentation`.

## Mask-to-Instance Conversion

- Identical to R1 for apples-to-apples comparison: connected components per target class (`road >= 100 px`, `sidewalk >= 64 px`, `snow >= 64 px`, `curb >= 24 px`), `cv2.approxPolyDP(..., epsilon=1.2)` outer contours for `polygon`, exact row-major `rle`, pixel-weighted segment confidence `score`, and painter's draw order (`road` → `snow` → `sidewalk` → `curb`).

## CPU Runtime

- Checkpoint load/mapping + 10 images: **`122.41 s` total** (~`11.5 s` inference per image on 4-core CPU — ~11× slower than R1 Mask2Former at default `384x1333` processor scale, due to `1024x2048` input resolution + 250 queries + task-conditioned query transformer).
