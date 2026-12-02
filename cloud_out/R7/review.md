# Self-Review — Stage R7 (`cvlab-kaist/CAT-Seg` CVPR 2024 ViT-B/16)

## Stage Scope

- **Targeted classes (`R7_catseg.md`):** Prioritize `road`, `sidewalk`, `curb`, `snow`, `bus_shelter`; `bus_stop_sign` optional (note quality in review).
- **Resolution characteristic:** CAT-Seg aggregates dense CLIP `ViT-B/16` patch correlations on `24×24` feature grids (`96×96` decoder output per `384×384` sliding window). This works well on stuff regions (`road`, `snow`, `sidewalk`) and medium/large structures (`bus_shelter`), but completely misses sub-patch thin structures (`curb`: `0/10`, optional `bus_stop_sign`: `0/7`).

## Per-Image Heuristic Review

1. **`Снимок экрана от 2026-11-25 20-03-13.png`** — Grade: **`useful`**
   - *Present in photo:* `road`, `sidewalk` (snow-covered), `curb` (exposed left), `snow`, `bus_stop_sign` (right pole); **no** `bus_shelter`.
   - *Got right:* Clean multi-lane `road` (`0.895`), both left and right `snow` banks (`0.682`), and **zero false-positive `bus_shelter`** on the brown bridge overpass (which fooled box detectors in R4).
   - *Wrong / missed:* Missed exposed left `curb` and foreground `bus_stop_sign`.

2. **`Снимок экрана от 2026-11-25 20-12-54.png`** — Grade: **`weak`**
   - *Present in photo:* `road`, `sidewalk` (cleared right footpath), `snow`, distant `bus_shelter`s.
   - *Got right:* Main wet `road` (`0.930`) and both the dirty curbside `snow` bank and tree-base snow (`0.719`); no false-positive `bus_stop_sign`.
   - *Wrong / missed:* Missed the cleared dark right pedestrian `sidewalk` footpath and distant small `bus_shelter`s.

3. **`Снимок экрана от 2026-11-25 20-17-31.png`** — Grade: **`useful`**
   - *Present in photo:* `road`, `sidewalk` (cleared right path), `curb` (short), `snow`, `bus_shelter`.
   - *Got right:* Accurate `bus_shelter` mask/box (`0.291`) on the glass pavilion, good flanking `snow` masks (`0.744`), main `road` (`0.847`), and sparse `sidewalk` patches (`0.282`).
   - *Wrong / missed:* Part of the wet cleared pavement near the shelter leaks into `road`; short `curb` missed.

4. **`Снимок экрана от 2026-11-25 20-18-53.png`** — Grade: **`useful`**
   - *Present in photo:* `road`, `sidewalk` (cleared right path), `snow`, `bus_shelter`, `bus_stop_sign`.
   - *Got right:* Strong joint segmentation of `road` (`0.936`), plowed `snow` ridges (`0.668`), cleared right `sidewalk` path (`0.362`), and the glass `bus_shelter` (`0.315`).
   - *Wrong / missed:* Missed the small top-of-pole `bus_stop_sign` and faint `curb`.

5. **`Снимок экрана от 2026-11-25 20-27-01.png`** — Grade: **`useful`**
   - *Present in photo:* `road`, `sidewalk` (cleared path behind bus), `curb` (exposed right), `snow`, `bus_shelter` (behind blue city bus).
   - *Got right:* Cleanly segments the glass `bus_shelter` (`0.293`) behind the foreground blue city bus **without** merging the bus into `bus_shelter`, plus slushy `road` (`0.891`) and left embankment `snow` (`0.601`).
   - *Wrong / missed:* Missed the cleared `sidewalk` strip and exposed `curb` beside the shelter.

6. **`Снимок экрана от 2026-11-25 20-28-25.png`** — Grade: **`useful`**
   - *Present in photo:* `road`, `curb` (exposed right), `snow` (burying right sidewalk), `bus_shelter`, `bus_stop_sign`.
   - *Got right:* Accurately labels the entire snow-buried right roadside area as `snow` (`0.752`, avoiding R6's false `sidewalk` error), segments `road` (`0.861`), and localizes the glass `bus_shelter` (`0.258`) below the billboard.
   - *Wrong / missed:* Shelter mask covers frame/roof while under-covering the interior poster glass; missed exposed `curb` and `bus_stop_sign`.

7. **`Снимок экрана от 2026-11-25 20-34-14.png`** — Grade: **`weak`**
   - *Present in photo:* `road`, `sidewalk` (cleared right path), `curb` (partial), `snow`, `bus_shelter`, `bus_stop_sign`.
   - *Got right:* Captures `road` (`0.916`), curbside `snow` mounds (`0.737`), fragmented `sidewalk` segments (`0.391`) along the cleared footpath, and upper `bus_shelter` (`0.207`).
   - *Wrong / missed:* `bus_shelter` mask only covers the upper roof/glass; part of the dark footpath mixes `road` and `sidewalk`; `curb` and `bus_stop_sign` missed.

8. **`Снимок экрана от 2026-11-25 20-36-55.png`** — Grade: **`useful`**
   - *Present in photo:* `road`, `sidewalk`, `curb` (small left), `snow`, `bus_shelter`, `bus_stop_sign`.
   - *Got right:* Good `bus_shelter` mask (`0.304`) following the flat-roofed shelter structure, extensive curbside `snow` mounds (`0.809`), and main `road` (`0.886`).
   - *Wrong / missed:* `sidewalk` (`0.335`) under-segments the cleared corridor behind the shelter; `curb` and foreground `bus_stop_sign` missed.

9. **`Снимок экрана от 2026-11-25 20-38-37.png`** — Grade: **`useful`**
   - *Present in photo:* `road`, `sidewalk` (narrow dark cleared footpath), `snow` (large plowed banks), `bus_shelter`, `bus_stop_sign`.
   - *Got right:* Distinguishes the large right `snow` banks (`0.727`), main `road` (`0.914`), the narrow cleared dark `sidewalk` path (`0.244`) between snowbanks, and the glass `bus_shelter` (`0.178`).
   - *Wrong / missed:* Boundaries are coarse due to `24×24` patch grid; `bus_stop_sign` missed.

10. **`Снимок экрана от 2026-11-25 20-39-59.png`** — Grade: **`weak`**
    - *Present in photo:* `road`, `sidewalk` (small cleared patches), `curb` (exposed left), `snow`, `bus_shelter`, `bus_stop_sign`.
    - *Got right:* Main `road` (`0.909`), thick dirty right `snow` bank (`0.770`), and a narrow cleared `sidewalk` strip (`0.281`) in front of the shelter.
    - *Wrong / missed:* `bus_shelter` (`0.184`) collapses to a tiny patch inside the shelter rather than the full glass frame; `snow` spills slightly onto wet asphalt; `curb` and top-right `bus_stop_sign` missed.

## Overall Summary & Recommendation

- **Overall auto-labeling grade:** **`useful` (for coarse stuff + shelter consensus; `7 useful`, `3 weak`, `0 unusable`)**
- **Optional `bus_stop_sign` & `curb` quality:** **`unusable` (`0/7` signs, `0/10` curbs)** — ViT-B/16 `16×16` patch correlation at `384×384` lacks spatial resolution for small traffic plates and narrow curb edges.
- **Recommendation:** **Use only in hybrid** (secondary open-vocab cross-check / consensus voter). CAT-Seg runs reliably on CPU (`~9 s/frame`) without SAM/Grounding-DINO, achieves `8/9` `bus_shelter` recall with **zero bridge/bus false positives**, and cleanly separates `snow` from `sidewalk` (`20-28-25`, `20-38-37`). However, its `96×96` decoder grid produces softer boundaries than R1/R2 Mapillary (`road`/`sidewalk`/`curb`/`snow`) and R3 SAM 3 (`bus_shelter`/`bus_stop_sign`), making R1/R2 + R3 the stronger primary mask generators and R7 a valuable low-cost semantic Tie-Breaker (`snow` vs `sidewalk` and `bus_shelter` verification).
