# Review — R0 (`IDEA-Research/grounding-dino-base + facebook/sam-vit-base`)

Heuristic self-review of `cloud_out/R0/overlays/*.png` against `cloud_in/inputs/*.png` across all 6 target classes (`road`, `sidewalk`, `curb`, `snow`, `bus_shelter`, `bus_stop_sign`).

## Снимок экрана от 2026-11-25 20-03-13
- visible classes: `road`, `sidewalk` (snow-covered on left and right), `curb` (mostly buried under roadside snowbanks), `snow` (snowbanks along both sides), `bus_stop_sign` (blue rectangular bus sign on right foreground pole). No `bus_shelter` is present (an orange overpass bridge spans the road in the middle distance).
- overlay ok / wrong / missed:
  - **ok:** `road` mask cleanly covers the wet asphalt lanes; `bus_stop_sign` on the right is accurately detected (both the sign plate and sign+pole); left and right `sidewalk` zones are roughly localized.
  - **wrong:** False positive `bus_shelter` (`bus stop pavilion`, score 0.313) on the elevated pedestrian bridge/overpass structure.
  - **missed:** `snow` was not emitted separately because the snow-covered banks were absorbed into `sidewalk`; `curb` missed.
- grade: `weak`

## Снимок экрана от 2026-11-25 20-12-54
- visible classes: `road`, `sidewalk`, `curb` (under snow piles), `snow` (large dirty snow pile along right curb and snow on sidewalks), `bus_shelter` (glass shelter on left + distant shelter near intersection). No clear foreground `bus_stop_sign` (right foreground pole holds lane-direction, no-stopping, and tow-away signs).
- overlay ok / wrong / missed:
  - **ok:** `road` segmented well; prominent right-hand snowbank captured as `snow` (`snow pile`, score 0.400); `bus_shelter` structures localized.
  - **wrong:** False positive `bus_stop_sign` (3 stacked/nested boxes on the right foreground pole) triggered on blue lane-direction + no-stopping traffic signs rather than a bus stop sign.
  - **missed:** `sidewalk` and `curb` not segmented separately from snow/background.
- grade: `weak`

## Снимок экрана от 2026-11-25 20-17-31
- visible classes: `road`, `sidewalk` (right side, slushy/snowy), `snow` (heavy snow on sidewalk borders, median, and trees), `bus_shelter` (modern Moscow glass shelter on right). No clear blue `bus_stop_sign` plate (shelter has a black Moscow Transport totem; poles ahead carry crosswalk/no-stopping/speed signs).
- overlay ok / wrong / missed:
  - **ok:** `road` (left/center lanes) and `bus_shelter` (`score=0.398`) have clean masks; `snow` captures the broad snowy right-side ground area.
  - **wrong:** False positive `bus_stop_sign` (`[416, 159, 454, 294]`) on a mid-ground traffic sign pole (no-stopping / directional signs); `snow` mask swallows the walkable `sidewalk` surface.
  - **missed:** `sidewalk` (merged into `snow`) and `curb`.
- grade: `weak`

## Снимок экрана от 2026-11-25 20-18-53
- visible classes: `road`, `sidewalk` (right), `curb` (snow-covered), `snow` (curbside and sidewalk snow), `bus_shelter` (glass shelter on right), `bus_stop_sign` (blue bus sign high on the right pole next to no-stopping sign).
- overlay ok / wrong / missed:
  - **ok:** `road` asphalt mask separates cleanly from snow; `bus_shelter` well localized (with a second nested box on its inner panel); `bus_stop_sign` at top-right correctly found (box slightly wide, enclosing adjacent circular sign too); `snow` covers the right snow/sidewalk zone.
  - **wrong:** Minor duplicate nested box on `bus_shelter`; `snow` merges sidewalk and snowbank together.
  - **missed:** Separate `sidewalk` and `curb` masks.
- grade: `useful`

## Снимок экрана от 2026-11-25 20-27-01
- visible classes: `road`, `sidewalk` (right, around shelter), `snow` (snow-covered embankment and roadside slush/piles), `bus_shelter` (glass shelter on right behind blue bus). No clear bus stop sign (mid-ground poles hold end-of-lane/directional blue signs).
- overlay ok / wrong / missed:
  - **ok:** Actual `bus_shelter` (`bus stop pavilion`, score 0.434), paved `sidewalk` around the stop (`score=0.390`), `road`, and mid-ground `snow` embankment are segmented well.
  - **wrong:** Major false positive `bus_shelter` (`score=0.469`) on the large blue city **bus** itself on the right edge; two false positive `bus_stop_sign` boxes on general blue traffic sign poles in the center.
  - **missed:** `curb` and foreground roadside slush.
- grade: `weak`

## Снимок экрана от 2026-11-25 20-28-25
- visible classes: `road`, `sidewalk` (right, snow-lined), `snow` (large plowed snow piles along right curb/sidewalk), `bus_shelter` (right sidewalk), `bus_stop_sign` (blue bus sign on pole next to shelter).
- overlay ok / wrong / missed:
  - **ok:** `road` well delineated; foreground `bus_stop_sign` accurately localized (both tight sign box and full pole box); `snow` (`slush` + `snow pile`) captures the right-side snowbanks; `bus_shelter` (`score=0.428`) captures the shelter frame.
  - **wrong:** Secondary `bus stop pavilion` box (`score=0.310`) expands upward to include the large horizontal billboard above the shelter; low-score distant `bus_stop_sign` (`0.236`) hits a distant blue road sign.
  - **missed:** Separate `sidewalk` and `curb` labels.
- grade: `useful`

## Снимок экрана от 2026-11-25 20-34-14
- visible classes: `road`, `sidewalk` (right), `curb`, `snow` (dirty plowed ridge between road and sidewalk + snow piles), `bus_shelter` (glass shelter on right), `bus_stop_sign` (blue bus sign on right pole).
- overlay ok / wrong / missed:
  - **ok:** Best all-around frame — `road`, `sidewalk` (right pedestrian walkway), `snow` (`snow pile` along curb ridge + snow patch), `curb` (left road edge), `bus_shelter` (`score=0.386`), and `bus_stop_sign` (sign plate + pole) are all recognizably segmented.
  - **wrong:** Secondary `bus_shelter` (`score=0.287`) further up the street is noisy; `curb` only detected on the left edge, not the snow-buried right curb.
  - **missed:** Right-side curb under slush ridge.
- grade: `useful`

## Снимок экрана от 2026-11-25 20-36-55
- visible classes: `road`, `sidewalk` (right, snow-covered between shelter and white hoarding), `snow` (curbside snow mounds and snowy sidewalk), `bus_shelter` (right sidewalk), `bus_stop_sign` (blue bus sign in right foreground).
- overlay ok / wrong / missed:
  - **ok:** `road`, multiple `snow` mounds/areas, foreground `bus_stop_sign` (sign plate + pole), and the `bus_shelter` (`score=0.327`) are detected.
  - **wrong:** Broader `bus stop pavilion` prediction (`score=0.338`) bleeds across the white construction hoarding ("Руставели 14") adjacent to the shelter; low-score distant `bus_stop_sign` (`0.230`) on a background sign pole.
  - **missed:** `sidewalk` (completely absorbed by `snow` masks) and `curb`.
- grade: `useful`

## Снимок экрана от 2026-11-25 20-38-37
- visible classes: `road`, `sidewalk` (right, partially cleared), `curb`, `snow` (large plowed snowbanks along right road edge), `bus_shelter` (glass shelter on right), `bus_stop_sign` (blue bus sign to the right of shelter).
- overlay ok / wrong / missed:
  - **ok:** `road`, `snow` (`snow pile` + wider snow zone), `bus_shelter` (`score=0.344`), and `bus_stop_sign` (both tight sign box and pole box) are well placed.
  - **wrong:** Left-side `curb` mask (`[0.6, 231.9, 144.5, 472.3]`) spills onto the approaching car in the left lane.
  - **missed:** `sidewalk` on the right is subsumed under the broad `snow` box.
- grade: `useful`

## Снимок экрана от 2026-11-25 20-39-59
- visible classes: `road`, `sidewalk` (right), `curb`, `snow` (thick dirty plowed snowbank between road and sidewalk), `bus_shelter` (glass shelter on right), `bus_stop_sign` (blue bus sign on far-right foreground pole).
- overlay ok / wrong / missed:
  - **ok:** `road`, `sidewalk` strip near shelter, `snow` (`snow pile` on curb snowbank + `slush` in foreground right), `bus_shelter` (`score=0.456`), left-side `curb` boundary, and far-right foreground `bus_stop_sign` (tight sign + pole) are all detected.
  - **wrong:** Three additional `bus_stop_sign` boxes fire on a mid-ground pole carrying pedestrian-crossing / lane-direction / speed signs (`x≈422–459`).
  - **missed:** Right-side `curb` (buried beneath the snowbank).
- grade: `useful`

## Overall

- **Summary by class:**
  - `bus_shelter`: **Strong recall** (found in 9/9 frames where present), with occasional false positives/leaks on a city bus (`20-27-01`), an overpass (`20-03-13`), an overhead billboard (`20-28-25`), and adjacent hoarding (`20-36-55`).
  - `bus_stop_sign`: **High recall** on visible blue bus stop signs (7/7), but **low precision** around other blue rectangular/circular Russian traffic signs (`20-12-54`, `20-17-31`, `20-27-01`, `20-39-59`) and emits duplicate sign-vs-pole boxes unless filtered by aspect ratio.
  - `road` / `snow`: `road` is reliable (10/10); `snow` (`snow` / `snow pile` / `slush`) finds major snowbanks in 9/10 frames, but competes directly with `sidewalk`.
  - `sidewalk` / `curb`: **Weak** (`sidewalk` in 4/10, `curb` in 3/10 with spillover); box-prompted Grounded-SAM struggles to partition overlapping winter stuff layers cleanly.
- **Overall stage grade (as a solo 6-class auto-labeler):** `weak` (6 `useful`, 4 `weak` per-frame; strong on `road` + `bus_shelter` + `bus_stop_sign` recall, insufficient solo on `sidewalk`/`curb` and sign precision).
- **recommendation:** **Use only in hybrid** — keep Grounded-SAM (or Grounding DINO + SAM) specifically for `bus_shelter` and candidate `bus_stop_sign` proposals (adding aspect-ratio / pole-cropping and icon verification to reject lane/parking signs and buses), while delegating `road` / `sidewalk` / `curb` / `snow` stuff segmentation to a street-domain model (such as R1 Mask2Former).
