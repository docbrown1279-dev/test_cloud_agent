# Notes — R4 (Grounding DINO Boxes-Only Scene Gate on CPU)

## Stack & Exact Versions

- **Architecture:** Grounding DINO (`IDEA-Research/grounding-dino-base`) zero-shot open-vocabulary object detector on CPU via HuggingFace `transformers` (`AutoProcessor` + `AutoModelForZeroShotObjectDetection`), outputting bounding boxes only (`bbox_xyxy`).
- **Hardware:** 4-vCPU Linux VM (CPU only, no GPU).
- **Python & packages:**
  - Python `3.12.3`
  - `torch==2.15.0+cpu`, `torchvision==0.29.2+cpu`
  - `transformers==5.25.1`
  - `pillow==13.0.0`, `safetensors==0.8.0`, `huggingface-hub==2.5.0`
- **Model checkpoint:** `IDEA-Research/grounding-dino-base` (Swin-B backbone).

## Prompts, Alias Mapping & Post-processing

- **Target classes:** `bus_shelter`, `bus_stop_sign` only (`road`, `sidewalk`, `curb`, `snow` = `n/a`).
- **Combined text query:** `"bus shelter. bus stop pavilion. bus stop sign."`
  - `bus shelter`, `bus stop pavilion` → `bus_shelter`
  - `bus stop sign` → `bus_stop_sign`
- **Prompt-span scoring & calibration shift vs R0:**
  - Removing the 6 winter stuff prompts from R0's 9-prompt sequence raises Grounding DINO's query logits by `~0.03–0.10` due to reduced cross-prompt competition inside the text-vision cross-attention layers; `box_threshold = 0.26` was selected accordingly (paired with class-wise `nms(..., iou_threshold=0.50)`).
  - Note on BERT token mixing: inspecting per-token probabilities showed that Grounding DINO's bi-directional text encoder equalizes probabilities across `"bus"` and `"shelter"` within each span (e.g. `[0.543, 0.569]` on the blue city bus in `20-27-01`), so min-token vs max-token span pooling does not separate a city bus from a bus shelter without external vehicle filtering.

## CPU Runtime

- Model load + 10 images: **`50.59 s` total** (~`4.9 s` per image on 4-core CPU — ~1.5× faster than R0 Grounded-SAM and ~3.6× faster than R3 SAM 3).
