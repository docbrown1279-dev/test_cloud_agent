# Notes — R1 (Mask2Former Mapillary Vistas Panoptic on CPU)

## Stack & Exact Versions

- **Architecture:** Mask2Former with Swin-Large backbone trained on Mapillary Vistas v1.2 Panoptic (65 classes), run purely on CPU via HuggingFace `transformers`.
- **Hardware:** 4-vCPU Intel Xeon (CPU only, no GPU).
- **Python & packages:**
  - Python `3.12.3`
  - `torch==2.15.0+cpu`, `torchvision==0.29.2+cpu`
  - `transformers==5.25.1`
  - `opencv-python-headless==5.1.0.95`
  - `pillow==13.0.0`
  - `scipy==1.18.1`, `safetensors==0.8.0`, `huggingface-hub==2.5.0`
- **Model checkpoint (HuggingFace Hub):**
  - `facebook/mask2former-swin-large-mapillary-vistas-panoptic` (commit `b9a3e9eb06a6477a741c98cf91cfca11e620e59d`)
  - Note: `transformers==5.25.1` logs a benign load report regarding top-level `swin.layernorm.{weight,bias}` (`MISSING`) and `relative_position_index` buffers (`UNEXPECTED`); `Mask2Former`'s `SwinBackbone` extracts intermediate stage feature maps (`stage1..stage4`) prior to any top-level Swin classifier layernorm, so panoptic predictions are unaffected (stuff segment confidences `0.95–1.00`).

## Mapillary Vistas Label Mapping

Target classes for R1 are strictly `road`, `sidewalk`, `curb`, `snow` (`bus_shelter` and `bus_stop_sign` are `n/a`).

| Target `class_id` | Mapped Mapillary Vistas v1.2 labels (`id: name`) | Rationale |
|---|---|---|
| `road` | `13: Road`, `7: Bike Lane`, `8: Crosswalk - Plain`, `10: Parking`, `14: Service Lane`, `23: Lane Marking - Crosswalk`, `24: Lane Marking - General` | Unifies drivable carriageway surfaces and painted road/zebra markings so crosswalk stripes (e.g., 30k px in `20-39-59`) and lane lines do not carve stripe holes out of the `road` mask. |
| `sidewalk` | `15: Sidewalk`, `11: Pedestrian Area` | Paved/walkable pedestrian zones. |
| `curb` | `2: Curb`, `9: Curb Cut` | Physical curb step / roadside edge. |
| `snow` | `28: Snow` | Snowbanks, snow piles, and snow-covered ground surfaces. |

All other Mapillary classes (`Building`, `Sky`, `Vegetation`, `Car`, `Bus`, `Person`, `Pole`, `Traffic Sign`, etc.) are ignored (helping prevent non-ground false positives such as white walls, overcast sky, or snowy tree branches from entering `snow`).

## Mask-to-Instance Conversion

- Matching panoptic segments are merged per target class (`road`, `snow`, `sidewalk`, `curb`) before running 8-connected component extraction (`cv2.connectedComponentsWithStats`).
- Minimum component area thresholds remove tiny isolated pixel speckles: `road >= 100 px`, `sidewalk >= 64 px`, `snow >= 64 px`, `curb >= 24 px`.
- Each connected component is serialized as an `Instance` with:
  - `class_id`: target class (`road` | `sidewalk` | `curb` | `snow`)
  - `score`: pixel-area-weighted mean panoptic segment confidence
  - `label_raw`: ` + `-joined contributing Mapillary class names (e.g., `"Lane Marking - General + Road"`, `"Snow"`, `"Sidewalk"`, `"Curb"`)
  - `polygon`: outer contour simplified via `cv2.approxPolyDP(..., epsilon=1.2)` for `viz.render_overlay` (`bbox_xyxy` intentionally omitted so stuff overlays render as clean panoptic masks without full-image bounding box clutter)
  - `rle`: exact pixel-level row-major run-length encoding (preserving interior cutouts around vehicles and pedestrians)
- Components are emitted in painter's order (`road` → `snow` → `sidewalk` → `curb`) so cleared `sidewalk` paths and narrow `curb` ribbons remain visible where surrounded by broader `road` or `snow` outer contours.

## CPU Runtime

- Model load + 10 images (`879x546` to `969x599`): **`10.95 s` total** (~`0.9 s` inference per image on 4-core CPU — ~7× faster than R0 Grounded-SAM).
