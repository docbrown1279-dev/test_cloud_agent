# Notes — R3 (SAM 3 Native Concept Segmentation on CPU)

## Stack & Exact Versions

- **Architecture:** SAM 3 (`Sam3Model` + `Sam3Processor` in HuggingFace `transformers`), native open-vocabulary / concept instance segmentation with calibrated image-level `presence_logits` + DETR query boxes + pixel mask decoder.
- **Hardware:** 4-vCPU Linux VM (CPU only, no GPU).
- **Python & packages:**
  - Python `3.12.3`
  - `torch==2.15.0+cpu`, `torchvision==0.29.2+cpu`
  - `transformers==5.25.1`
  - `opencv-python-headless==5.1.0.95`
  - `pillow==13.0.0`
  - `safetensors==0.8.0`, `huggingface-hub==2.5.0`
- **Model checkpoint (HuggingFace Hub):**
  - `jetjodh/sam3` (`model.safetensors`, `3.44 GB`) — public ungated mirror of official `facebook/sam3` weights (`facebook/sam3` is gated on HuggingFace Hub and would require an auth secret, prohibited by policy).

## Prompts, Alias Mapping & CPU Optimization

- **Exact prompt list (same 9 prompts and alias mapping as R0):**
  - `road` → `road`
  - `sidewalk` → `sidewalk`
  - `curb` → `curb`
  - `snow`, `snow pile`, `slush` → `snow` (note: `slush` yielded `presence_logits` near `0.00` across frames, whereas `snow` and `snow pile` strongly activated at `0.98–0.99`)
  - `bus shelter`, `bus stop pavilion` → `bus_shelter` (note: `bus shelter` carried virtually all detections; `bus stop pavilion` was suppressed by `presence_logits < 0.15`)
  - `bus stop sign` → `bus_stop_sign`
- **Vision-backbone caching (`9×` CPU speedup):**
  - Instead of running the full `3.4 GB` SAM 3 ViT vision encoder 9 times per image, `model.get_vision_features(pixel_values=...)` is computed **once** per image inside `torch.inference_mode()` (~`8.9 s`), and the lightweight prompt-conditioned DETR + mask decoder runs across the 9 pre-tokenized text prompts (~`9.2 s` total for all 9 prompts).
  - Running inside `torch.inference_mode()` with `low_cpu_mem_usage=True` and explicit per-frame `gc.collect()` keeps peak RSS around `~4.4 GB` on CPU.
- **Thresholds & deduplication:**
  - `score_threshold = 0.35` (calibrated `query_score * sigmoid(presence_logit)` inside `Sam3ImageProcessor.post_process_instance_segmentation`), `mask_threshold = 0.50`.
  - Class-wise mask IoU NMS (`mask_nms_iou = 0.65`) merges duplicate hits between `snow` and `snow pile`.
  - Minimum pixel area filter: `road >= 100`, `sidewalk >= 64`, `snow >= 64`, `curb >= 32`, `bus_shelter >= 64`, `bus_stop_sign >= 25`.
  - `bbox_xyxy` is emitted on thing classes (`bus_shelter`, `bus_stop_sign`) alongside `polygon` + `rle`, while stuff classes (`road`, `sidewalk`, `curb`, `snow`) emit `polygon` + `rle` so multi-mound snow masks do not clutter overlays with dozens of overlapping rectangles.

## CPU Runtime

- Model load + 10 images × 9 concept prompts: **`184.64 s` total** (~`18.0 s` per image on 4-core CPU).
