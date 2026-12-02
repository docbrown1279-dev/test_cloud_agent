# Notes — R7 (CAT-Seg Open-Vocabulary Semantic Segmentation on CPU)

## Stack & Exact Versions

- **Architecture:** Official CVPR 2024 **CAT-Seg (B)** (`cvlab-kaist/CAT-Seg`, Cost Aggregation for Open-Vocabulary Semantic Segmentation): attention-finetuned CLIP `ViT-B/16` vision & text encoders + 2-layer spatial Swin / linear class-attention Cost Aggregator + 2-stage ConvTranspose feature-guided decoder (`model_base.pth`).
- **Hardware:** 4-vCPU Linux VM (CPU only, no GPU).
- **Python & packages:**
  - Python `3.12.3`
  - `torch==2.15.0+cpu`, `torchvision==0.29.2+cpu`
  - `einops==0.8.2`, `timm==1.0.31`
  - `clip==1.0` (`ultralytics/CLIP` BPE tokenizer, with `transformers==5.25.1` `CLIPTokenizer` fallback)
  - `opencv-python-headless==5.1.0.95`, `pillow==13.0.0`, `huggingface-hub==2.5.0`
- **Model checkpoint:**
  - Official author checkpoint from HuggingFace Space `hamacojr/CAT-Seg-weights`: `model_base.pth` (`819,132,441` bytes, config `configs/vitb_384.yaml` + `eval.sh` test overrides).
  - Why pure-PyTorch CPU loader: upstream `cvlab-kaist/CAT-Seg` wraps `CATSeg` in Detectron2 registries and hardcodes `.cuda()` on tokenized text prompts in `cat_seg_predictor.py`, even though all 484 model tensors (`clip_model`, `Aggregator`, `upsample1`, `upsample2`) use standard PyTorch ops. Loading `clip_vpt.CLIP` and `aggregator.Aggregator` directly on CPU maps all 484 tensors with `strict=True` (`0` missing, `0` unexpected) with no Detectron2 or CUDA dependency.

## Inference & Open-Vocabulary Prompt Setup

- **Official test-time protocol (`eval.sh`):**
  - `pooling_size=(1, 1)` in `ClassTransformerLayer` (disables training-time token pooling).
  - `sliding_window=True` (`kernel=384`, `overlap=0.333`, `out_res=[640, 640]`) fused `50/50` with a global `384x384` pass, then bilinearly upsampled to native image `(H, W)`.
  - Prompt template (`vitb_384.yaml`): `"A photo of a {} in the scene"`.
- **Target + street-context vocabulary (`25` entries):**
  - Target prompts: `road` → `road`; `sidewalk`, `pavement` → `sidewalk`; `road curb` → `curb`; `snow` → `snow`; `bus shelter`, `bus stop pavilion` → `bus_shelter`; `bus stop sign` → `bus_stop_sign`.
  - Context background prompts (`sky`, `apartment building`, `brick wall`, `fence`, `bridge overpass`, `tree`, `bus`, `car`, `truck`, `person`, `pole`, `streetlight`, `traffic light`, `traffic sign`, `billboard`, `bench`, `trash can`) so per-pixel `argmax` across the class correlation volume cleanly assigns bridges, buses, buildings, trees, and generic traffic signs to background channels rather than forcing them into target classes.

## Mask-to-Instance Conversion

- Connected components per target class (`road >= 100 px`, `sidewalk >= 64 px`, `snow >= 64 px`, `bus_shelter >= 64 px`, `curb >= 24 px`, `bus_stop_sign >= 16 px`), `cv2.approxPolyDP(..., epsilon=1.2)` outer `polygon`, `bbox_xyxy`, row-major `rle`, mean class sigmoid probability `score`, and painter's draw order (`road` → `snow` → `sidewalk` → `curb` → `bus_shelter` → `bus_stop_sign`).

## CPU Runtime

- Checkpoint load + 10 images (with `640x640` sliding window + global `384x384` pass = 5 ViT-B/16 crops per image): **`91.78 s` total** (~`8.8 s` per image on 4-core CPU — faster than R2 OneFormer `122.41 s` and 2× faster than R3 SAM 3 `184.64 s`).
