# Notes — R0 (Grounded-SAM on CPU)

## Stack & Exact Versions

- **Architecture:** Grounded-SAM two-stage open-vocabulary segmentation (`Grounding DINO` text-to-box → `SAM` box-to-mask), executed purely on CPU via HuggingFace `transformers` (equivalent to LangSAM / Grounded-SAM without requiring custom CUDA `ms_deform_attn` C++ compilation).
- **Hardware:** 4-vCPU Intel Xeon (CPU only, no GPU).
- **Python & packages:**
  - Python `3.12.3`
  - `torch==2.15.0+cpu`, `torchvision==0.29.2+cpu` (PyTorch CPU index)
  - `transformers==5.25.1`
  - `opencv-python-headless==5.1.0.95`
  - `pillow==13.0.0`
  - `scipy==1.18.1`, `safetensors==0.8.0`, `timm==1.0.31`, `huggingface-hub==2.5.0`
- **Model checkpoints (HuggingFace Hub):**
  - Box detector: `IDEA-Research/grounding-dino-base` (commit `12bdfa3120f3e7ec7b434d90674b3396eccf88eb`)
  - Mask segmenter: `facebook/sam-vit-base` (commit `70c1a07f894ebb5b307fd9eaaee97b9dfc16068f`)

## Prompts, Alias Mapping & Post-processing

- **Raw text prompts (single combined query separated by `. `):**
  1. `road` → `road`
  2. `sidewalk` → `sidewalk`
  3. `curb` → `curb`
  4. `snow` → `snow`
  5. `snow pile` → `snow`
  6. `slush` → `snow`
  7. `bus shelter` → `bus_shelter`
  8. `bus stop pavilion` → `bus_shelter`
  9. `bus stop sign` → `bus_stop_sign`
- **Raw prompt preservation:** Stored in each instance's `"label_raw"` field inside `cloud_out/R0/predictions/*.json`.
- **Span-level token scoring tweak:**
  - Default `GroundingDinoProcessor.post_process_grounded_object_detection` concatenates all tokens above `text_threshold`, producing merged multi-class strings such as `"sidewalk curb"`, `"sidewalk slush"`, or `"bus shelter bus stop pavilion"` when all 9 prompts share one sequence.
  - Instead, token indices are partitioned by `.` separators into the 9 exact prompt spans, and each query box is assigned the prompt span maximizing $\max_{t \in \text{span}} \sigma(\text{logit}_t)$.
- **Thresholds & deduplication:**
  - `box_threshold = 0.23` (chosen over `0.28` because winter stuff prompts `snow`/`sidewalk` and small `bus stop sign` instances frequently score in the `0.24–0.28` range when competing in one 9-prompt pass).
  - Class-wise box NMS (`iou_threshold = 0.50`) followed by SAM (`multimask_output=True`, selecting highest `iou_scores` mask per box) and class-wise mask NMS (`mask_nms_iou = 0.75`).
  - Note: Grounding DINO often emits both a tight box around a `bus_stop_sign` plate and a tall box covering `sign + pole`; because their box/mask IoU is `< 0.50`, both can survive NMS.
- **Geometry serialization:**
  - Each instance includes `bbox_xyxy`, `rle` (full row-major run-length encoded binary SAM mask), and `polygon` (simplified largest external contour via `cv2.approxPolyDP(..., epsilon=1.5)` so `cloud_in/harness/viz.py` renders filled masks alongside boxes).
  - Instances are sorted in painter's order (`road` → `sidewalk` → `snow` → `curb` → `bus_shelter` → `bus_stop_sign`) so foreground shelter/sign masks remain visible over broad road/snow masks.

## CPU Runtime

- Model load + 10 images (resolutions `879x546` to `969x599`): **`76.81 s` total** (~`7.7 s` per image: ~`5.0 s` Grounding DINO + ~`2.7 s` SAM).
