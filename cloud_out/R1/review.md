# Review — R1 (`facebook/mask2former-swin-large-mapillary-vistas-panoptic`)

Heuristic self-review of `cloud_out/R1/overlays/*.png` against `cloud_in/inputs/*.png` for R1's 4 target classes: `road`, `sidewalk`, `curb`, `snow` (`bus_shelter` and `bus_stop_sign` are `n/a` for this stage and are not penalized).

## Снимок экрана от 2026-11-25 20-03-13
- visible classes: `road` (wet multi-lane asphalt), `sidewalk` (completely covered in snow on both left and right), `curb` (left curb edge exposed; right curb buried under snowbank), `snow` (thick snowbanks on left and right sides).
- overlay ok / wrong / missed:
  - **ok:** `road` cleanly covers the wet carriageway without spilling onto snowbanks; `snow` accurately segments both the large right-side snowfield (`50.4k px`) and left-side snowbanks (`13.5k px`); `curb` (`2.2k px`, orange) accurately traces the exposed left curb line between asphalt and snow.
  - **wrong:** None of note (no sky/building snow false positives).
  - **missed:** `sidewalk` (`0 px`), because the sidewalks on both sides are buried under continuous white snow (assigned to `snow`).
- grade: `useful`

## Снимок экрана от 2026-11-25 20-12-54
- visible classes: `road` (wet asphalt + intersection), `sidewalk` (cleared/walkable strips on right and near intersection), `curb` (mostly covered by dirty snow piles), `snow` (large plowed snowbank along right curb and snow patches).
- overlay ok / wrong / missed:
  - **ok:** `road` (`211k px`) cleanly captures all lanes and lane markings up to the snow edge; `snow` (`62.1k px`) isolates the large dirty roadside snowbank; `sidewalk` (`8.1k px`, yellow) picks up the walkable right-side pedestrian path where the pedestrian in orange is walking plus intersection walkway patches.
  - **wrong:** Minor fragmentation of `sidewalk` around pedestrians/poles.
  - **missed:** `curb` (`0 px`, obscured by plowed snow along the right road edge).
- grade: `useful`

## Снимок экрана от 2026-11-25 20-17-31
- visible classes: `road` (wet/slushy lanes), `sidewalk` (wide partially cleared walkway on right beside bus shelter), `curb` (short exposed transition segment), `snow` (snowbanks bordering sidewalk/road and snow behind walkway).
- overlay ok / wrong / missed:
  - **ok:** Very sharp separation between wet/slushy `road` (`105.2k px`), the cleared walkable `sidewalk` corridor on the right (`29.8k px`, yellow), `snow` (`94.6k px`) flanking the walkway (while ignoring snow on tree branches and car roofs, which Mapillary assigns to `Vegetation` and `Car`), and a short exposed `curb` strip (`1.0k px`).
  - **wrong:** Thin slushy tire-track strip near the foreground car bumper slightly fragments a small secondary `road` patch.
  - **missed:** Most of the curb length buried beneath roadside snow/slush.
- grade: `useful`

## Снимок экрана от 2026-11-25 20-18-53
- visible classes: `road` (wet multi-lane asphalt), `sidewalk` (cleared patches near bus shelter on right), `curb` (snow-covered), `snow` (heavy snow along both curbs and sidewalk borders).
- overlay ok / wrong / missed:
  - **ok:** `road` (`149.1k px`) cleanly follows the asphalt boundary around parked cars and snowbanks; `sidewalk` (`26.0k px`, yellow) accurately highlights the cleared pedestrian standing/walking zones in front of and past the right-side bus shelter; `snow` (`60.2k px`) captures both right and left roadside snow accumulations.
  - **wrong:** None major.
  - **missed:** `curb` (`0 px`, hidden under snow).
- grade: `useful`

## Снимок экрана от 2026-11-25 20-27-01
- visible classes: `road` (wet/slushy asphalt), `sidewalk` (small slushy/occluded area behind blue bus near shelter), `curb` (exposed right-hand curb/road-edge beside snow/bus stop), `snow` (snow-covered center/left embankment and roadside snow piles).
- overlay ok / wrong / missed:
  - **ok:** `road` (`121.5k px`) handles dark muddy slush on the carriageway without confusing it with snow; `snow` (`29.6k px`) cleanly masks the snowy embankment and mid-ground snow mounds; `curb` (`5.3k px`, orange) strongly traces the right-side curb edge.
  - **wrong:** None major.
  - **missed:** `sidewalk` (`0 px`) around the bus shelter (partly occluded by the large blue bus in the right foreground and covered in dark slush/curb transition).
- grade: `useful`

## Снимок экрана от 2026-11-25 20-28-25
- visible classes: `road` (wet multi-lane asphalt), `sidewalk` (heavily snow-covered on right), `curb` (right road-to-snowbank curb line), `snow` (large continuous snowbanks covering right curb/sidewalk).
- overlay ok / wrong / missed:
  - **ok:** `road` (`109.6k px`) and `snow` (`82.5k px`) partition the wet carriageway and snow-covered right roadside cleanly; `curb` (`7.1k px`, orange) traces a long continuous boundary along the right road edge.
  - **wrong:** None major.
  - **missed:** `sidewalk` (`0 px`), as the right sidewalk surface is covered in snow and absorbed into `snow`.
- grade: `useful`

## Снимок экрана от 2026-11-25 20-34-14
- visible classes: `road` (wet asphalt), `sidewalk` (cleared pedestrian path along right beside bus shelter), `curb` (buried under dirty plowed snow ridge), `snow` (dirty brown-white plowed ridge between road and sidewalk + snow patches).
- overlay ok / wrong / missed:
  - **ok:** Textbook separation for the snow-clearing use case — `road` (`140.9k px`), the dirty plowed `snow` bank (`52.2k px`), and the cleared walkable `sidewalk` paths (`21.4k px`, yellow) in front of and past the shelter are cleanly and accurately delineated.
  - **wrong:** None.
  - **missed:** `curb` (`0 px`, buried under the plowed snow ridge).
- grade: `useful`

## Снимок экрана от 2026-11-25 20-36-55
- visible classes: `road` (wet asphalt), `sidewalk` (cleared walkway patches around bus shelter and hoarding on right), `curb` (buried under snow mounds), `snow` (thick snowbanks between road and sidewalk).
- overlay ok / wrong / missed:
  - **ok:** Clean three-way split between wet `road` (`137.0k px`), curbside `snow` mounds (`58.4k px`), and three cleared `sidewalk` sections (`19.6k px`, yellow) directly in front of and flanking the bus shelter.
  - **wrong:** None.
  - **missed:** `curb` (`0 px`, buried under snowbanks).
- grade: `useful`

## Снимок экрана от 2026-11-25 20-38-37
- visible classes: `road` (wet asphalt), `sidewalk` (narrow cleared grey path cut between snowbanks on right), `curb` (buried under large snowbanks), `snow` (large plowed snowbanks on right).
- overlay ok / wrong / missed:
  - **ok:** Main `road` carriageway (`137.3k px`) and large roadside `snow` banks (`95.5k px`) are well segmented, cleanly cutting out pedestrians and oncoming cars.
  - **wrong:** Two cleared dark-asphalt footpath patches on the right sidewalk (`[682,305,835,358]`, `4.5k px` and `[556,284,667,317]`, `1.8k px`), isolated inside white snowbanks, are misclassified as `road` instead of `sidewalk`.
  - **missed:** `sidewalk` (`0 px` due to the `road` confusion on the cleared footpath) and snow-buried `curb`.
- grade: `weak`

## Снимок экрана от 2026-11-25 20-39-59
- visible classes: `road` (wet asphalt + foreground zebra crosswalk), `sidewalk` (cleared patches around right bus shelter), `curb` (left road edge exposed; right curb under snowbank), `snow` (high dirty plowed snowbank between road and sidewalk).
- overlay ok / wrong / missed:
  - **ok:** Merging `Lane Marking - Crosswalk` + `Road` yields a seamless `road` mask (`139.9k px`) across the foreground zebra crossing; `snow` (`89.4k px`) accurately isolates the massive dirty snowbank on the right; `sidewalk` (`10.9k px`, yellow) highlights cleared standing/walking patches around the bus shelter; `curb` (`2.4k px`, orange) marks the exposed left curb edge.
  - **wrong:** None.
  - **missed:** Right-side `curb` (buried under the 1m snowbank).
- grade: `useful`

## Overall

- **Summary by class:**
  - `road`: **Excellent (`useful`, 10/10)** — crisp boundaries on wet/dark winter asphalt, zero confusion with snowbanks, only one localized confusion in `20-38-37` where a dark asphalt footpath isolated inside snowbanks was labeled `Road` instead of `Sidewalk`.
  - `snow`: **Excellent (`useful`, 10/10)** — reliably separates both white snow and dirty brown plowed snow ridges from wet asphalt, overcast sky, white walls/fences, and snowy tree branches/vehicles.
  - `sidewalk`: **Strong on visible cleared pavement (`useful`, 6/10 detected; 9/10 consistent with visual exposure)** — cleanly traces cleared pedestrian walkways around bus stops (`20-12-54`, `20-17-31`, `20-18-53`, `20-34-14`, `20-36-55`, `20-39-59`). Because Mapillary panoptic assigns each pixel to one class, completely snow-covered sidewalks (`20-03-13`, `20-28-25`) are labeled `snow` rather than `sidewalk` (only `20-38-37` and bus-occluded `20-27-01` miss visible/partial sidewalk).
  - `curb`: **Moderate (`weak`–`useful`, 5/10)** — accurate when physically exposed (`20-03-13`, `20-17-31`, `20-27-01`, `20-28-25`, `20-39-59`), naturally absent when buried beneath plowed snowbanks.
- **Overall stage grade:** `useful` (9 `useful`, 1 `weak`; fast ~`0.9 s`/frame on CPU).
- **recommendation:** **Keep as the primary stuff auto-labeler in a hybrid pipeline** — use R1 Mask2Former (`facebook/mask2former-swin-large-mapillary-vistas-panoptic`) for `road`, `sidewalk`, `curb`, and `snow`, and combine it with an open-vocabulary detector/segmenter (such as R0 Grounded-SAM or dedicated detector stages) for `bus_shelter` and `bus_stop_sign`.
