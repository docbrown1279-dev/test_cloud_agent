# Self-Review — Stage R6 (`nvidia/segformer-b5-finetuned-cityscapes-1024-1024`)

## Stage Scope & Taxonomy Caveat

- **Targeted classes (`R6_segformer.md`):** `road`, `sidewalk`, `curb`, `snow` (`bus_shelter` and `bus_stop_sign` are `n/a`).
- **Key taxonomy constraint:** No public Mapillary Vistas SegFormer checkpoint exists in `NVlabs/SegFormer`, `mmsegmentation`, or HuggingFace Hub. Official NVlabs street-scene SegFormer checkpoints use the 19-class **Cityscapes** taxonomy (`0: road`, `1: sidewalk`), which has **no `curb` and no `snow` class**. Consequently, R6 cannot emit `snow` or `curb` masks (`0/10` recall on both) and frequently merges snow-covered roadside corridors into `sidewalk`.

## Per-Image Heuristic Review

1. **`Снимок экрана от 2026-11-25 20-03-13.png`** — Grade: **`weak`**
   - *Present in photo:* `road`, `sidewalk` (mostly snow-covered left, narrow right), `curb` (exposed left), `snow`.
   - *Got right:* Main multi-lane wet `road` cleanly segmented (`score=0.989`), plus small cleared `sidewalk` patch near the right bus stop pole.
   - *Wrong / missed:* Left snow-covered embankment/walkway is labeled `sidewalk` because `snow` is absent from Cityscapes; `snow` and left exposed `curb` completely missed.

2. **`Снимок экрана от 2026-11-25 20-12-54.png`** — Grade: **`weak`**
   - *Present in photo:* `road`, `sidewalk` (cleared dark footpath behind right snowbank), `snow`.
   - *Got right:* Main wet `road` (`0.980`) AND notably recovers the cleared right pedestrian `sidewalk` footpath (`0.869`) where the person in orange walks (which both R1 Mask2Former and R2 OneFormer missed).
   - *Wrong / missed:* `sidewalk` mask is fragmented (`14` components) and spills onto adjacent snow/tree bases; small `road` fragments leak onto the right snowbank; `snow` completely missed.

3. **`Снимок экрана от 2026-11-25 20-17-31.png`** — Grade: **`weak`**
   - *Present in photo:* `road`, `sidewalk` (cleared right path), `curb` (short edge), `snow`.
   - *Got right:* Wet slushy `road` (`0.980`) and two clean `sidewalk` patches (`0.874`) on the cleared area in front of the glass shelter.
   - *Wrong / missed:* `sidewalk` under-segments part of the dark wet path; `snow` banks and short `curb` completely missed.

4. **`Снимок экрана от 2026-11-25 20-18-53.png`** — Grade: **`weak`**
   - *Present in photo:* `road`, `sidewalk` (cleared right path + left crossing patch), `curb` (trace), `snow`.
   - *Got right:* Main `road` (`0.984`) and cleared `sidewalk` patches (`0.847`) at the base of the right bus shelter and left crossing.
   - *Wrong / missed:* Mid-ground right `sidewalk` breaks into `9` small fragments around snow ridges and pedestrians; `snow` ridges completely missed.

5. **`Снимок экрана от 2026-11-25 20-27-01.png`** — Grade: **`weak`**
   - *Present in photo:* `road`, `sidewalk` (cleared path behind bus), `curb` (exposed right), `snow` (embankment/roadside).
   - *Got right:* Slushy `road` (`0.989`) and strong, well-localized cleared `sidewalk` mask (`0.949`) extending along the right stop toward the glass shelter without absorbing the blue bus.
   - *Wrong / missed:* Exposed right `curb` and background/roadside `snow` completely missed.

6. **`Снимок экрана от 2026-11-25 20-28-25.png`** — Grade: **`unusable`**
   - *Present in photo:* `road`, `curb` (exposed right), `snow` (thick snow burying right sidewalk).
   - *Got right:* Left/center traffic `road` lanes (`0.978`).
   - *Wrong / missed:* Labels the entire snow-buried right roadside mound (`0.894`) as `sidewalk` — directly inverting the snow-clearance signal — while missing both `snow` and the exposed right `curb`.

7. **`Снимок экрана от 2026-11-25 20-34-14.png`** — Grade: **`unusable`**
   - *Present in photo:* `road`, `sidewalk` (cleared right path), `curb` (partial), `snow` (large plowed curbside ridge).
   - *Got right:* Main wet `road` (`0.989`).
   - *Wrong / missed:* Merges the entire dirty curbside `snow` ridge and cleared footpath into one big `sidewalk` mask (`0.943`), with small `road` fragments leaking onto the snowbank; `snow` and `curb` missed.

8. **`Снимок экрана от 2026-11-25 20-36-55.png`** — Grade: **`weak`**
   - *Present in photo:* `road`, `sidewalk` (cleared path through shelter), `curb` (small left), `snow` (curbside mounds).
   - *Got right:* Wet `road` (`0.966`) and predominantly cleared `sidewalk` patches (`0.837`) leading through the flat-roofed shelter.
   - *Wrong / missed:* Slight spillover onto snowbank edges; all curbside `snow` mounds and left `curb` missed.

9. **`Снимок экрана от 2026-11-25 20-38-37.png`** — Grade: **`unusable`**
   - *Present in photo:* `road`, `sidewalk` (narrow dark cleared footpath), `snow` (large plowed banks).
   - *Got right:* Main wet `road` (`0.971`).
   - *Wrong / missed:* Misclassifies the large plowed right `snow` mounds as `sidewalk` (`12` components, `0.865`) plus a `sidewalk` patch under the pedestrian on the carriageway; `snow` missed.

10. **`Снимок экрана от 2026-11-25 20-39-59.png`** — Grade: **`weak`**
    - *Present in photo:* `road` (with crosswalk), `sidewalk` (small cleared patches by shelter), `curb` (exposed left), `snow` (thick right bank).
    - *Got right:* Main `road` (`0.986`) and two small cleared `sidewalk` patches (`0.871`) directly around the glass bus shelter (avoiding most of the foreground snowbank).
    - *Wrong / missed:* Small false `road` fragments appear on the right snowbank/bench area; `snow` and exposed left `curb` missed.

## Overall Summary & Recommendation

- **Overall auto-labeling grade:** **`weak`** (`0 useful`, `7 weak`, `3 unusable`)
- **Recommendation:** **Drop model as standalone Family A labeler** (keep R1 Mask2Former / R2 OneFormer Mapillary Vistas instead). Without a Mapillary Vistas checkpoint, Cityscapes SegFormer lacks `snow` and `curb` in its label taxonomy and systematically conflates snow-covered sidewalks/snowbanks with `sidewalk` (`20-28-25`, `20-34-14`, `20-38-37`), defeating winter snow-clearance assessment. Its only niche use in a hybrid would be as a fast secondary `sidewalk`-corridor prior (e.g. `20-12-54` footpath recovery) gated by a Mapillary `snow` mask from R1/R2.
