# Review — R4 (`IDEA-Research/grounding-dino-base`, boxes only)

Heuristic self-review of `cloud_out/R4/overlays/*.png` against `cloud_in/inputs/*.png` for R4's 2 scene-gate classes: `bus_shelter`, `bus_stop_sign` (`road`, `sidewalk`, `curb`, `snow` are `n/a` and not penalized).

## Снимок экрана от 2026-11-25 20-03-13
- visible classes: `bus_stop_sign` (blue rectangular bus sign on right foreground pole). No `bus_shelter` (concrete bridge overpass in mid-ground).
- overlay ok / wrong / missed:
  - **ok:** Foreground `bus_stop_sign` is found (`[751,110,811,196]` tight plate `0.326` + `[750,109,811,452]` sign+pole `0.314`).
  - **wrong:** Two overlapping false-positive `bus_shelter` boxes (`0.354`, `0.345`) on the concrete bridge overpass and pedestrians underneath; duplicate full-pole sign box.
  - **missed:** None.
- grade: `weak`

## Снимок экрана от 2026-11-25 20-12-54
- visible classes: `bus_shelter` (mid-ground stop shelter near intersection). No `bus_stop_sign` (right foreground pole holds lane-direction, no-stopping, and tow-away signs).
- overlay ok / wrong / missed:
  - **ok:** Mid-ground `bus_shelter` (`[408,153,472,228]`, `score=0.309`) is localized (which R3 SAM 3 missed at `0.35`).
  - **wrong:** Three nested/stacked `bus_stop_sign` false positives (`0.300`, `0.291`, `0.284`) on the right foreground pole carrying lane-direction and no-stopping traffic signs.
  - **missed:** None.
- grade: `weak`

## Снимок экрана от 2026-11-25 20-17-31
- visible classes: `bus_shelter` (glass shelter on right). No standard blue `bus_stop_sign` plate.
- overlay ok / wrong / missed:
  - **ok:** Main `bus_shelter` (`[661,171,861,378]`, `score=0.406`) tightly frames the glass shelter.
  - **wrong:** Nested secondary `bus_shelter` box (`0.263`) on the interior ad panel; false-positive `bus_stop_sign` (`[417,160,454,293]`, `0.281`) on a mid-ground traffic sign pole.
  - **missed:** None.
- grade: `weak`

## Снимок экрана от 2026-11-25 20-18-53
- visible classes: `bus_shelter` (right sidewalk), `bus_stop_sign` (top of right foreground pole).
- overlay ok / wrong / missed:
  - **ok:** Clean single detection on the top `bus_stop_sign` plate (`[708,33,763,113]`, `score=0.268`, without grabbing the circular sign below) and clean box on the `bus_shelter` (`[710,195,802,343]`, `score=0.386`), with zero false positives.
  - **wrong:** Shelter box clips the far-right glass bay slightly (`x2=802` vs `~860`).
  - **missed:** None.
- grade: `useful`

## Снимок экрана от 2026-11-25 20-27-01
- visible classes: `bus_shelter` (right sidewalk behind blue bus). No clear `bus_stop_sign`.
- overlay ok / wrong / missed:
  - **ok:** True `bus_shelter` (`[529,161,695,321]`, `score=0.506`) is well framed.
  - **wrong:** High-confidence false-positive `bus_shelter` (`[668,163,911,526]`, `score=0.569`) on the blue city **bus** in the right foreground, plus a false-positive `bus_stop_sign` (`[115,73,265,260]`, `score=0.354`) on the large left Beeline billboard.
  - **missed:** None.
- grade: `weak`

## Снимок экрана от 2026-11-25 20-28-25
- visible classes: `bus_shelter` (right sidewalk), `bus_stop_sign` (pole next to shelter).
- overlay ok / wrong / missed:
  - **ok:** Primary `bus_shelter` (`[559,130,735,285]`, `score=0.457`) accurately frames the shelter.
  - **wrong:** Secondary `bus_shelter` (`[521,2,813,322]`, `0.283`) expands to enclose the large blue billboard above the shelter; `bus_stop_sign` (`[290,83,342,183]`, `0.280`) hits a distant blue road sign on the left/center.
  - **missed:** Foreground `bus_stop_sign` next to the shelter (scored `< 0.26`).
- grade: `weak`

## Снимок экрана от 2026-11-25 20-34-14
- visible classes: `bus_shelter` (main shelter on right + distant shelter), `bus_stop_sign` (right pole).
- overlay ok / wrong / missed:
  - **ok:** Both the main `bus_shelter` (`[503,188,623,296]`, `score=0.417`) and the distant `bus_shelter` (`[354,135,405,239]`, `score=0.299`) are cleanly boxed; `bus_stop_sign` (`[645,140,684,352]`, `score=0.394`) locates the exact bus-stop sign pole, with zero false positives.
  - **wrong:** `bus_stop_sign` box extends down the entire metal pole (`y=140..352`) rather than framing only the top sign plate.
  - **missed:** None.
- grade: `useful`

## Снимок экрана от 2026-11-25 20-36-55
- visible classes: `bus_shelter` (right sidewalk), `bus_stop_sign` (right foreground pole).
- overlay ok / wrong / missed:
  - **ok:** `bus_shelter` (`[600,168,765,326]`, `score=0.359`) catches the shelter structure (missed by R3 SAM 3), and `bus_stop_sign` (`[708,130,758,367]`, `score=0.319`) locates the bus-stop sign + pole.
  - **wrong:** Two overlapping `bus_shelter` boxes (`0.396`, `0.300`) bleed onto the adjacent white "Руставели 14" construction hoarding; `bus_stop_sign` box includes the full pole.
  - **missed:** None.
- grade: `useful`

## Снимок экрана от 2026-11-25 20-38-37
- visible classes: `bus_shelter` (right sidewalk), `bus_stop_sign` (pole next to shelter).
- overlay ok / wrong / missed:
  - **ok:** Clean `bus_shelter` box (`[539,190,627,292]`, `score=0.421`) and exact location on `bus_stop_sign` (`[654,123,692,325]`, `score=0.372`), with zero false positives elsewhere in the scene.
  - **wrong:** `bus_stop_sign` box spans the full support pole (`202 px` tall) instead of just the rectangular sign plate.
  - **missed:** None.
- grade: `useful`

## Снимок экрана от 2026-11-25 20-39-59
- visible classes: `bus_shelter` (right sidewalk), `bus_stop_sign` (far-right foreground pole).
- overlay ok / wrong / missed:
  - **ok:** `bus_shelter` (`[568,153,741,309]`, `score=0.442`) is tightly localized; foreground `bus_stop_sign` is found both as a tight sign plate (`[836,1,901,83]`, `0.265`) and sign+pole (`[836,1,901,336]`, `0.334`).
  - **wrong:** False-positive `bus_stop_sign` (`[422,103,459,262]`, `0.275`) on the mid-ground pole carrying speed-bump warning and `40` speed-limit signs; duplicate pole box on the true sign.
  - **missed:** None.
- grade: `useful`

## Overall

- **Summary by class:**
  - `bus_shelter`: **100% recall (`9/9` true shelters found)** — higher recall than R3 SAM 3 (`9/9` vs `7/9`), catching `20-12-54` and `20-36-55`, **but lower precision**, hallucinating on the blue city bus (`20-27-01`, `0.569`), concrete bridge overpass (`20-03-13`, `0.354`), billboard (`20-28-25`), and adjacent hoarding (`20-36-55`).
  - `bus_stop_sign`: **High recall (`6/7` true signs found), weak box tightness & precision (`weak`)** — regularly encloses the entire support pole rather than just the sign face, and fires on general traffic-sign poles (`20-12-54`, `20-17-31`, `20-28-25`, `20-39-59`) and a billboard (`20-27-01`).
- **Overall stage grade:** `weak` for direct box auto-labeling (`5 useful`, `5 weak`), though `useful` as a high-recall candidate proposal / scene-presence gate (`~5.0 s`/frame on CPU).
- **recommendation:** **Use only in hybrid (second choice behind R3 SAM 3, or as high-recall proposal generator)** — R3 SAM 3 gives far cleaner precision and tight sign-plate geometry (`0` shelter FPs, no pole bloat), whereas R4 Grounding DINO is useful only if maximum shelter recall (`9/9`) is required and paired with Mapillary `Bus`/`Bridge` mask rejection plus sign aspect-ratio cropping.
