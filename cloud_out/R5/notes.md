# Notes — R5 (YOLO-World v2-X Boxes-Only Scene Gate on CPU)

## Stack & Exact Versions

- **Architecture:** YOLO-World v2-X (`YOLOWorld("yolov8x-worldv2.pt")`) open-vocabulary detector with CLIP text encoder (`ViT-B/32` text embeddings cached via `model.set_classes(...)`), run purely on CPU.
- **Hardware:** 4-vCPU Linux VM (CPU only, no GPU).
- **Python & packages:**
  - Python `3.12.3`
  - `torch==2.15.0+cpu`, `torchvision==0.29.2+cpu`
  - `ultralytics==8.4.225`
  - `clip==1.0` (`git+https://github.com/ultralytics/CLIP.git@7ffa84b3bfa40c42ecc1c77147a855e69cb2dd40`), `ftfy==6.3.1`
  - `opencv-python==5.1.0.95`, `pillow==13.0.0`
- **Model checkpoint:** `yolov8x-worldv2.pt` (`139.6 MB`, Ultralytics v8.4.0 assets release).

## Prompts, Calibration & Post-processing

- **Target classes:** `bus_shelter`, `bus_stop_sign` only (`road`, `sidewalk`, `curb`, `snow` = `n/a`).
- **Text prompts:** `["bus shelter", "bus stop pavilion", "bus stop sign"]`
  - `bus shelter`, `bus stop pavilion` → `bus_shelter`
  - `bus stop sign` → `bus_stop_sign`
- **Input resolution & open-vocabulary confidence calibration:**
  - `imgsz = 1280` (chosen over default `640` so small `~35x60 px` `bus_stop_sign` plates remain well above YOLO's stride-8 grid resolution).
  - YOLO-World's `BNContrastiveHead` scores out-of-distribution compound phrases (`"bus stop sign"`) on a much lower sigmoid scale (`0.032–0.081`) than Objects365/GoldG-aligned structures (`"bus shelter"` / `"bus stop pavilion"`, `0.072–0.629`). At Ultralytics' default `conf=0.25`, `0/7` bus stop signs and only `4/9` shelters survive.
  - Class-calibrated thresholds `bus_shelter >= 0.07` and `bus_stop_sign >= 0.045` were applied, followed by target-class `nms(..., iou_threshold=0.50)` to merge duplicate boxes emitted simultaneously by `"bus shelter"` and `"bus stop pavilion"`.

## CPU Runtime

- Model load + CLIP text encoding + 10 images (`imgsz=1280`): **`15.91 s` total** (~`1.3 s` per image on 4-core CPU — **3.2× faster than R4 Grounding DINO** and **11.6× faster than R3 SAM 3**).
