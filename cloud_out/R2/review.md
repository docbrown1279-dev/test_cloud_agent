# Review — R2 (`SHI-Labs/OneFormer 250_16_swin_l_oneformer_mapillary_300k.pth`)

Heuristic self-review of `cloud_out/R2/overlays/*.png` against `cloud_in/inputs/*.png` for R2's 4 target classes: `road`, `sidewalk`, `curb`, `snow` (`bus_shelter` and `bus_stop_sign` are `n/a` for this stage and are not penalized).

## Снимок экрана от 2026-11-25 20-03-13
- visible classes: `road` (wet multi-lane asphalt), `sidewalk` (snow-covered on left and right), `curb` (left road edge partially exposed; right curb buried under snow), `snow` (thick snowbanks on both sides).
- overlay ok / wrong / missed:
  - **ok:** `road` (`159.7k px`) cleanly traces the wet carriageway under the overpass without bleeding into roadside snow; `snow` (`72.9k px`, right bank `55.6k px` + left bank `15.6k px`) accurately captures both snow-covered roadsides while ignoring overcast sky and bare trees.
  - **wrong:** None notable.
  - **missed:** `curb` (`0 px` — the exposed left curb edge caught by R1 is absorbed into the `road`/`snow` boundary here) and `sidewalk` (`0 px`, completely snow-covered).
- grade: `useful`

## Снимок экрана от 2026-11-25 20-12-54
- visible classes: `road` (wet multi-lane asphalt + intersection), `sidewalk` (cleared pedestrian strip on right beside snowbank where a pedestrian in orange walks), `curb` (buried under dirty plowed snow), `snow` (large dirty snowbank on right + snow on left median/sidewalk).
- overlay ok / wrong / missed:
  - **ok:** `road` (`203.4k px`) and `snow` (`73.9k px`, including the large dirty plowed snowbank `63.9k px` on the right and left-side snow `3.9k px`) are cleanly separated from wet pavement and vehicles.
  - **wrong:** The cleared walkable path on the right sidewalk beside the snowbank is absorbed into neighboring non-sidewalk/snow regions rather than segmented as `sidewalk`.
  - **missed:** `sidewalk` (`0 px`, regression vs R1's `8.1k px` on the right footpath) and snow-covered `curb` (`58 px` trace only).
- grade: `weak`

## Снимок экрана от 2026-11-25 20-17-31
- visible classes: `road` (slushy multi-lane asphalt), `sidewalk` (cleared walkway on right past bus shelter), `curb` (short exposed transition strip), `snow` (heavy snow flanking the walkway and road).
- overlay ok / wrong / missed:
  - **ok:** Crisp separation between slushy `road` (`95.9k px`), the cleared `sidewalk` corridor on the right (`28.2k px`, yellow), surrounding `snow` (`105.1k px`, excluding snowy trees and foreground car), and a short exposed `curb` segment (`640 px`).
  - **wrong:** Minor fragmentation at the bottom-left bumper edge of `road`.
  - **missed:** Curb segments buried under snow/slush.
- grade: `useful`

## Снимок экрана от 2026-11-25 20-18-53
- visible classes: `road` (wet multi-lane asphalt), `sidewalk` (cleared path segments on right leading to bus shelter), `curb` (buried under snow), `snow` (snowbanks along both sides of the street).
- overlay ok / wrong / missed:
  - **ok:** `road` (`147.2k px`) cleanly covers all wet lanes and lane markings; `sidewalk` (`21.3k px`, yellow) accurately follows the cleared pedestrian walking path around snow piles up to the bus shelter; `snow` (`71.1k px`) captures right and left snowbanks cleanly.
  - **wrong:** None major.
  - **missed:** `curb` (`0 px`, hidden under snow).
- grade: `useful`

## Снимок экрана от 2026-11-25 20-27-01
- visible classes: `road` (wet/slushy asphalt), `sidewalk` (cleared/slushy sidewalk around the right bus shelter behind the blue bus + small left patch), `curb` (exposed right-hand curb along sidewalk), `snow` (snowbanks along left/center embankment and behind curb).
- overlay ok / wrong / missed:
  - **ok:** Standout improvement over R1 — `road` (`118.6k px`), `snow` (`36.2k px`), `curb` (`4.3k px`, crisp orange boundary along the right sidewalk), AND `sidewalk` (`14.2k px`, yellow mask covering the walkable bus-stop platform area plus a small left-side patch) are all cleanly recovered.
  - **wrong:** None.
  - **missed:** None of the visible target classes.
- grade: `useful`

## Снимок экрана от 2026-11-25 20-28-25
- visible classes: `road` (wet multi-lane asphalt), `sidewalk` (buried under thick snow on right), `curb` (long right-hand road-to-snowbank curb edge), `snow` (thick snowbanks covering right sidewalk and bushes).
- overlay ok / wrong / missed:
  - **ok:** `road` (`110.9k px`), `snow` (`85.6k px`), and the continuous `curb` line (`6.1k px`, orange) along the right road edge are all sharply delineated.
  - **wrong:** None.
  - **missed:** `sidewalk` (`0 px`, completely covered by snowbank).
- grade: `useful`

## Снимок экрана от 2026-11-25 20-34-14
- visible classes: `road` (wet asphalt), `sidewalk` (cleared pedestrian walkway on right leading to bus shelter), `curb` (buried under dirty plowed snowbank), `snow` (dirty plowed ridge between road and sidewalk + left background snow).
- overlay ok / wrong / missed:
  - **ok:** Clean three-way partition between `road` (`143.5k px`), plowed `snow` (`54.6k px`), and the cleared `sidewalk` path (`19.0k px`, yellow) used by pedestrians near the shelter, cutting out cars and pedestrians accurately.
  - **wrong:** None.
  - **missed:** `curb` (`0 px`, under snow ridge).
- grade: `useful`

## Снимок экрана от 2026-11-25 20-36-55
- visible classes: `road` (wet asphalt), `sidewalk` (cleared path through bus shelter and along white hoarding on right), `curb` (mostly snow-covered; small left curb edge), `snow` (snowbanks separating road from sidewalk).
- overlay ok / wrong / missed:
  - **ok:** `road` (`134.9k px`), curbside `snow` mounds (`64.6k px`), and the cleared `sidewalk` path (`19.3k px`, yellow) running through the bus shelter and past "Руставели 14" are well segmented, plus a small left `curb` strip (`194 px`).
  - **wrong:** Small `snow` patches (`~1.1k px`) on the snow-covered flat roof of the shelter (physically snow, though elevated rather than ground).
  - **missed:** Right-side `curb` buried under snow mounds.
- grade: `useful`

## Снимок экрана от 2026-11-25 20-38-37
- visible classes: `road` (wet asphalt), `sidewalk` (narrow dark cleared footpath surrounded by snowbanks on right), `curb` (buried under snowbanks), `snow` (heavy plowed snowbanks on right).
- overlay ok / wrong / missed:
  - **ok:** Main `road` carriageway (`137.5k px`) and large `snow` banks (`88.1k px`) are accurately segmented, cleanly carving out vehicles and pedestrians.
  - **wrong:** Same failure mode as R1 — two dark cleared footpath patches on the right sidewalk (`[421,255,533,294]`, `2.1k px` and `[556,290,670,319]`, `1.4k px`) surrounded by snowbanks are misclassified as `road` instead of `sidewalk`.
  - **missed:** `sidewalk` (`0 px`) and snow-buried `curb`.
- grade: `weak`

## Снимок экрана от 2026-11-25 20-39-59
- visible classes: `road` (wet asphalt + foreground zebra crosswalk), `sidewalk` (cleared patches directly in front of right bus shelter), `curb` (buried under snowbank on right; tiny left edge), `snow` (thick dirty snowbank along right road edge).
- overlay ok / wrong / missed:
  - **ok:** Seamless `road` mask (`142.7k px`) across the foreground zebra crossing, accurate `snow` mask (`95.0k px`) on the dirty curbside snowbank, and clean `sidewalk` patches (`10.3k px`, yellow) directly in front of and beneath the bus shelter.
  - **wrong:** None.
  - **missed:** Right `curb` (buried under snowbank; only `44 px` trace on left).
- grade: `useful`

## Overall

- **Summary by class (vs R1 Mask2Former):**
  - `road`: **Excellent (`useful`, 10/10)** — matches R1 quality across wet/slushy asphalt and crosswalk markings, sharing the same isolated footpath->`road` confusion on `20-38-37`.
  - `snow`: **Excellent (`useful`, 10/10)** — cleanly segments both bright white snow and dirty brown plowed snow ridges without sky/wall false positives.
  - `sidewalk`: **Strong (`useful`, 6/10)** — recovers `20-27-01` (`14.2k px` around the bus shelter, which R1 missed), matches R1 on `20-17-31`, `20-18-53`, `20-34-14`, `20-36-55`, `20-39-59`, but misses the narrower right footpath on `20-12-54` that R1 caught.
  - `curb`: **Moderate (`weak`, 3 substantial + 3 trace)** — strong on `20-27-01` and `20-28-25` and partial on `20-17-31`, slightly less sensitive than R1 on thin far-side curbs (`20-03-13`, `20-39-59`).
- **Overall stage grade:** `useful` (8 `useful`, 2 `weak`; ~`12.2 s`/frame on CPU).
- **recommendation:** **Keep as strong secondary/ensemble alternative to R1 in hybrid** — R2 OneFormer (`250_16_swin_l_oneformer_mapillary_300k.pth`) delivers nearly identical panoptic stuff quality to R1 Mask2Former (better on `20-27-01` bus-stop sidewalk, slightly weaker on `20-12-54` footpath and thin curbs), though R1 is ~11× faster on CPU and simpler to load directly from HuggingFace Hub without Detectron2-to-HF weight remapping.
