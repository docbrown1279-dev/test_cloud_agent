# Review — R5 (`ultralytics/yolov8x-worldv2`, boxes only)

Heuristic self-review of `cloud_out/R5/overlays/*.png` against `cloud_in/inputs/*.png` for R5's 2 scene-gate classes: `bus_shelter`, `bus_stop_sign` (`road`, `sidewalk`, `curb`, `snow` are `n/a` and not penalized).

## Снимок экрана от 2026-11-25 20-03-13
- visible classes: `bus_stop_sign` (right foreground pole). No `bus_shelter` (bridge overpass in mid-ground).
- overlay ok / wrong / missed:
  - **ok:** Tight, exact bounding box on the `bus_stop_sign` plate (`[751,111,811,197]`, `score=0.075`) without pole bloat, and **zero false-positive `bus_shelter`** on the concrete overpass (improving on R4 Grounding DINO).
  - **wrong:** None.
  - **missed:** None.
- grade: `useful`

## Снимок экрана от 2026-11-25 20-12-54
- visible classes: `bus_shelter` (distant left-side shelter + mid-ground intersection shelter). No `bus_stop_sign`.
- overlay ok / wrong / missed:
  - **ok:** Distant left-side `bus_shelter` (`[209,154,248,184]`, `score=0.212`) is detected, and **zero false-positive `bus_stop_sign`** fires on the cluttered right foreground traffic-sign pole (eliminating R4's 3 stacked FPs).
  - **wrong:** None.
  - **missed:** Secondary mid-ground right shelter (`0.058`, below `0.07`).
- grade: `useful`

## Снимок экрана от 2026-11-25 20-17-31
- visible classes: `bus_shelter` (glass shelter + totem on right). No standard blue `bus_stop_sign` plate.
- overlay ok / wrong / missed:
  - **ok:** Clean single `bus_shelter` box (`[660,167,922,382]`, `score=0.516`) enclosing the glass shelter + transit totem, with **zero traffic-sign FPs**.
  - **wrong:** None.
  - **missed:** None.
- grade: `useful`

## Снимок экрана от 2026-11-25 20-18-53
- visible classes: `bus_shelter` (right sidewalk), `bus_stop_sign` (top of right foreground pole).
- overlay ok / wrong / missed:
  - **ok:** Full `bus_shelter` structure (`[705,188,868,353]`, `score=0.182`) is cleanly framed.
  - **wrong:** `bus_stop_sign` (`[564,168,608,202]`, `score=0.081`) hits a mid-ground blue directional/crosswalk sign instead of the foreground bus-stop sign.
  - **missed:** Foreground top-right `bus_stop_sign` (`[708,34,762,114]` scored `0.032 < 0.045`).
- grade: `weak`

## Снимок экрана от 2026-11-25 20-27-01
- visible classes: `bus_shelter` (right sidewalk behind blue bus). No clear `bus_stop_sign`.
- overlay ok / wrong / missed:
  - **ok:** True `bus_shelter` (`[529,161,694,321]`, `score=0.399`) is tightly localized, and R4's billboard `bus_stop_sign` FP is absent.
  - **wrong:** False-positive `bus_shelter` (`[665,139,911,527]`, `score=0.357`) on the foreground blue city **bus** (same semantic confusion as R4).
  - **missed:** None.
- grade: `weak`

## Снимок экрана от 2026-11-25 20-28-25
- visible classes: `bus_shelter` (right sidewalk), `bus_stop_sign` (pole next to shelter).
- overlay ok / wrong / missed:
  - **ok:** Clean single `bus_shelter` box (`[560,130,735,286]`, `score=0.337`) without leaking onto the overhead billboard, and zero road-sign FPs.
  - **wrong:** None.
  - **missed:** `bus_stop_sign` next to the shelter (scored `< 0.045`).
- grade: `weak`

## Снимок экрана от 2026-11-25 20-34-14
- visible classes: `bus_shelter` (main shelter on right + distant shelter), `bus_stop_sign` (right pole).
- overlay ok / wrong / missed:
  - **ok:** Main `bus_shelter` (`[502,189,626,285]`, `score=0.629`), distant `bus_shelter` (`[355,137,405,239]`, `score=0.092`), and a **tight sign-plate box** on `bus_stop_sign` (`[646,142,682,196]`, `score=0.068`, no pole bloat) are all accurately detected.
  - **wrong:** Small clipped `bus_shelter` FP at the far-left image border (`[0,186,25,242]`, `0.210`, rear edge of a distant vehicle/structure).
  - **missed:** None.
- grade: `useful`

## Снимок экрана от 2026-11-25 20-36-55
- visible classes: `bus_shelter` (flat-roofed shelter integrated with hoarding on right), `bus_stop_sign` (right foreground pole).
- overlay ok / wrong / missed:
  - **ok:** Tight, accurate `bus_stop_sign` plate box (`[709,132,754,198]`, `score=0.047`) with zero false positives.
  - **wrong:** None.
  - **missed:** `bus_shelter` (the unusual flat-roofed shelter adjoining the white "Руставели 14" wall scored `< 0.07`).
- grade: `weak`

## Снимок экрана от 2026-11-25 20-38-37
- visible classes: `bus_shelter` (right sidewalk), `bus_stop_sign` (pole next to shelter).
- overlay ok / wrong / missed:
  - **ok:** Right-side `bus_shelter` (`[540,191,631,294]`, `score=0.072`) is tightly boxed.
  - **wrong:** Higher-scoring distant box (`[260,196,352,239]`, `0.212`) on a left-background roadside structure/van cluster.
  - **missed:** `bus_stop_sign` (`[657,126,691,174]` scored `0.036 < 0.045`).
- grade: `weak`

## Снимок экрана от 2026-11-25 20-39-59
- visible classes: `bus_shelter` (right sidewalk), `bus_stop_sign` (far-right foreground pole).
- overlay ok / wrong / missed:
  - **ok:** Clean `bus_shelter` box (`[565,154,742,320]`, `score=0.209`) and tight `bus_stop_sign` plate box (`[836,0,901,83]`, `score=0.055`), with zero false positives on the mid-ground `40` speed-limit pole (fixing R4's FP).
  - **wrong:** Small clipped `bus_shelter` FP at the far-left image border (`[0,183,26,252]`, `0.179`, clipped truck/van rear).
  - **missed:** None.
- grade: `useful`

## Overall

- **Summary vs R4 Grounding DINO:**
  - **Speed:** **`~1.3 s`/frame on CPU** (`imgsz=1280`) — **3.2× faster** than R4 Grounding DINO and **11.6× faster** than R3 SAM 3.
  - `bus_shelter`: **Strong (`useful`, `8/9` recall)** — matches or beats R4 box tightness (avoids R4's overpass and billboard leaks), with minor left-border vehicle-edge FPs (`x1=0`, trivially filterable) and the shared city-bus FP on `20-27-01`.
  - `bus_stop_sign`: **Tight sign-plate geometry (`4/7` recall at `0.045`, `1` traffic-sign FP vs R4's `6` FPs), but poorly calibrated (`0.032–0.075`)** — unlike R4, YOLO-World never drags the box down the metal pole, **however** its zero-shot CLIP contrastive scores on `"bus stop sign"` sit compressed near `0.03–0.08`, making sign recall sensitive to threshold choice (`weak` standalone for signs).
  - **As a binary scene gate (`bus_shelter ∪ bus_stop_sign`):** Fires on **10/10** stop frames!
- **Overall stage grade:** `weak` for complete shelter+sign box auto-labeling (`5 useful`, `5 weak` due to `4/7` sign recall), **`useful` as a fast CPU scene-presence gate**.
- **recommendation:** **Use as fast pre-filter / scene gate (`~1.3 s`/frame on CPU)** when throughput matters (e.g. video frame filtering before running heavy segmentation), but prefer **R3 SAM 3** when generating final dataset annotations for `bus_shelter` and `bus_stop_sign`.
