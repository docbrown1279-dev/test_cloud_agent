# Review — R3 (`facebook/sam3` via `jetjodh/sam3`)

Heuristic self-review of `cloud_out/R3/overlays/*.png` against `cloud_in/inputs/*.png` across all 6 target classes (`road`, `sidewalk`, `curb`, `snow`, `bus_shelter`, `bus_stop_sign`), directly compared against R0 Grounded-SAM.

## Снимок экрана от 2026-11-25 20-03-13
- visible classes: `road`, `sidewalk` (snow-covered on left and right), `curb` (exposed left road edge), `snow` (snowbanks on both sides), `bus_stop_sign` (blue rectangular bus sign on right foreground pole). No `bus_shelter` (bridge overpass in mid-ground).
- overlay ok / wrong / missed:
  - **ok:** Unlike R0, SAM 3 produces **zero false-positive `bus_shelter`** on the overpass; foreground `bus_stop_sign` (`[752,111,810,195]`, `score=0.802`) is tightly masked on the sign plate without pole bloat; `road` (`151.3k px`), left `curb` (`3.3k px`, orange), and `snow` (`34.5k + 12.7k px`) are well localized.
  - **wrong:** Three lower-score `bus_stop_sign` false positives (`0.40–0.49`) on distant pedestrian-crossing signs; independent `sidewalk` masks (`33.8k + 12.6k px`) overlap the snow-covered banks.
  - **missed:** None of the present classes.
- grade: `useful`

## Снимок экрана от 2026-11-25 20-12-54
- visible classes: `road`, `sidewalk` (cleared path on right + snow-lined edges), `curb` (mostly snow-covered), `snow` (large dirty snowbank on right + median snow), distant `bus_shelter` on left. No `bus_stop_sign`.
- overlay ok / wrong / missed:
  - **ok:** `road` (`195.6k px`, `score=0.965`) is crisp; `snow` (`43.5k + 16.9k + 10.6k px`) captures the dirty plowed snowbank; `sidewalk` (`8.1k px`, `score=0.574`) finds the cleared walking strip, though a broader `52.3k px` (`0.435`) `sidewalk` query also spans the snowy right roadside.
  - **wrong:** One low-score `bus_stop_sign` FP (`[782,106,842,173]`, `score=0.369`) on the circular no-stopping sign (vs 3 stacked boxes in R0); minor `snow` speckles (`1.8k–5.0k px`) on overcast upper trees/sky.
  - **missed:** Distant left-side `bus_shelter` (`presence=0.078`, below `0.35`).
- grade: `weak`

## Снимок экрана от 2026-11-25 20-17-31
- visible classes: `road`, `sidewalk` (cleared right corridor), `curb` (mostly under snow), `snow` (flanking snowbanks), `bus_shelter` (glass shelter on right + Moscow Transport totem). No standard blue `bus_stop_sign` plate.
- overlay ok / wrong / missed:
  - **ok:** `bus_shelter` (`[662,173,862,380]`, `score=0.890`, `34.3k px`) is cleanly segmented; `road` (`98.2k px`, `score=0.942`), `snow` (`67.9k + 35.2k px`), and the cleared `sidewalk` path (`30.0k px`, `score=0.809`) are all found.
  - **wrong:** Lower-score broad `sidewalk` mask (`112.4k px`, `score=0.436`) paints yellow over the entire right snowbank zone; secondary `road` query (`0.448`) overlaps the right walkway; `bus_stop_sign` (`[858,158,909,417]`, `score=0.418`) fires on the tall black Moscow Transport information totem next to the shelter (a transit stop marker, though not the standard blue bus sign).
  - **missed:** Short exposed `curb` strip.
- grade: `useful`

## Снимок экрана от 2026-11-25 20-18-53
- visible classes: `road`, `sidewalk` (right), `curb` (snow-covered), `snow` (both curbsides), `bus_shelter` (right), `bus_stop_sign` (top of right foreground pole).
- overlay ok / wrong / missed:
  - **ok:** `road` (`140.7k px`, `0.963`), `bus_shelter` (`[705,193,865,341]`, `score=0.756`, single clean mask with no nested duplicate), top `bus_stop_sign` (`[710,35,762,113]`, `score=0.563`), `snow` (`29.2k + 13.9k px`), and cleared `sidewalk` (`19.1k px`, `0.663`) are all detected.
  - **wrong:** Second `bus_stop_sign` box (`[708,112,766,170]`, `score=0.446`) on the circular no-stopping sign + sub-plaque directly below the bus sign; broad secondary `sidewalk` mask (`56.7k px`, `0.630`) overlaps the snowbank.
  - **missed:** `curb` (buried under snow).
- grade: `useful`

## Снимок экрана от 2026-11-25 20-27-01
- visible classes: `road`, `sidewalk` (around right shelter), `curb` (right sidewalk edge), `snow` (left/center embankment and roadside mounds), `bus_shelter` (right sidewalk behind blue bus). No clear `bus_stop_sign`.
- overlay ok / wrong / missed:
  - **ok:** Major upgrade over R0 — **zero false positive on the foreground blue city bus**, while the actual glass `bus_shelter` (`[533,176,680,320]`, `score=0.819`, `16.9k px`), `sidewalk` (`20.3k px`, `score=0.890`, yellow), `curb` (`3.5k px`, `score=0.937`, crisp orange line), `road` (`111.2k px`), and embankment `snow` (`24.1k px`) are all sharply segmented!
  - **wrong:** One low-score `bus_stop_sign` FP (`[398,142,428,172]`, `score=0.369`) on a mid-ground blue directional sign; minor `snow` spillover onto `sidewalk` (`20.4k px`, `0.581`).
  - **missed:** None of the present classes.
- grade: `useful`

## Снимок экрана от 2026-11-25 20-28-25
- visible classes: `road`, `sidewalk` (snow-covered on right), `curb` (right road edge), `snow` (heavy snowbanks on right), `bus_shelter` (right), `bus_stop_sign` (pole next to shelter).
- overlay ok / wrong / missed:
  - **ok:** `bus_shelter` (`[563,134,734,283]`, `score=0.571`) cleanly bounds the shelter without leaking onto the large overhead billboard (fixing R0's leak); `road` (`101.1k px`), `curb` (`5.7k px`, `score=0.850`), and `snow` (`83.7k px`) are accurate.
  - **wrong:** `sidewalk` (`65.0k px`, `0.898`) overlaps the snow-covered right sidewalk area; tiny `snow` patches (`1.5k–4.3k px`) on snowy/reflective foreground car surfaces.
  - **missed:** `bus_stop_sign` next to the shelter (scored below `0.35`).
- grade: `weak`

## Снимок экрана от 2026-11-25 20-34-14
- visible classes: `road`, `sidewalk` (cleared path on right), `curb` (under snow ridge), `snow` (plowed curbside ridge + left snow), `bus_shelter` (main shelter on right + distant shelter), `bus_stop_sign` (right pole).
- overlay ok / wrong / missed:
  - **ok:** All 6 classes found with strong geometry — main `bus_shelter` (`[505,190,623,288]`, `0.603`, even cutting out the two pedestrians standing inside!) + distant shelter (`[356,138,403,230]`, `0.684`), tight `bus_stop_sign` (`[647,142,683,196]`, `0.534`), cleared `sidewalk` (`19.3k px`, `0.817`), `road` (`126.9k + 13.2k px`), and `snow` (`26.8k + 13.5k px`).
  - **wrong:** `curb` (`18.9k px`, `0.505`) expands too broadly along the roadside gutter/snowbank edge; small `snow` patch (`3.1k px`, `0.391`) on upper-left clouds.
  - **missed:** None.
- grade: `useful`

## Снимок экрана от 2026-11-25 20-36-55
- visible classes: `road`, `sidewalk` (right), `curb` (left edge + snow-buried right edge), `snow` (curbside snowbanks), `bus_shelter` (flat-roofed shelter integrated with hoarding), `bus_stop_sign` (right foreground pole).
- overlay ok / wrong / missed:
  - **ok:** Tight `bus_stop_sign` (`[710,132,753,196]`, `score=0.740`), `road` (`124.7k px`), `snow` (`51.3k + 25.8k px`), `sidewalk` (`22.1k px`, `0.676`), and left `curb` (`2.1k px`).
  - **wrong:** Broad secondary `sidewalk` (`75.0k px`, `0.382`) and right `curb` (`13.3k px`, `0.372`) overlap the snowbanks.
  - **missed:** `bus_shelter` (the unusual flat-roofed shelter adjoining the white hoarding scored below `0.35`).
- grade: `weak`

## Снимок экрана от 2026-11-25 20-38-37
- visible classes: `road`, `sidewalk` (partially cleared right footpath), `curb` (left road edge), `snow` (large right snowbanks), `bus_shelter` (right), `bus_stop_sign` (pole next to shelter).
- overlay ok / wrong / missed:
  - **ok:** `bus_shelter` (`[546,192,629,290]`, `score=0.399`), `bus_stop_sign` (`[658,126,690,173]`, `0.387`), cleared `sidewalk` (`19.3k px`, `0.733` — recovering the footpath that R1/R2 misclassified as `road`, though a secondary `road` query `13.4k px` also competes there), left `curb` (`6.6k px`, `0.740`), `road` (`117.7k px`), and `snow` (`49.4k px`).
  - **wrong:** Second `bus_stop_sign` box at the far-right frame edge (`[890,70,911,121]`, `0.522`); broader secondary `sidewalk` mask (`82.1k px`, `0.564`) covers the snowbank zone.
  - **missed:** None.
- grade: `useful`

## Снимок экрана от 2026-11-25 20-39-59
- visible classes: `road` (wet asphalt + zebra crosswalk), `sidewalk` (cleared patches around shelter), `curb` (left edge exposed), `snow` (thick right snowbank), `bus_shelter` (right), `bus_stop_sign` (top-right pole).
- overlay ok / wrong / missed:
  - **ok:** High-confidence `bus_shelter` (`[569,155,739,308]`, `score=0.902`) and `bus_stop_sign` (`[840,0,900,82]`, `score=0.853`, **eliminating all 3 mid-ground traffic-sign FPs that R0 suffered on this frame!**), plus `road` (`132.0k px`), left `curb` (`3.8k px`, `0.759`), `snow` (`49.7k + 13.8k px`), and cleared `sidewalk` (`11.8k px`, `0.685`).
  - **wrong:** Broad secondary `sidewalk` query (`88.6k px`, `0.475`) overlaps the right snowbank; minor secondary `road` patch (`11.6k px`, `0.413`) on the cleared sidewalk strip.
  - **missed:** None.
- grade: `useful`

## Overall

- **Summary vs R0 Grounded-SAM:**
  - `bus_shelter`: **Substantially cleaner (`useful`, 7/9 recall, 100% precision — 0 false positives)** — eliminates R0's false positives on the city bus (`20-27-01`), bridge overpass (`20-03-13`), and billboard (`20-28-25`), and yields much sharper pixel masks (even carving out standing pedestrians inside shelters), at the cost of missing 2 harder/distant shelters (`20-12-54`, `20-36-55`) at `threshold=0.35`.
  - `bus_stop_sign`: **Cleaner geometry & calibration (`useful`, 6/7 recall)** — segments tight sign plates (`0.53–0.85` on foreground signs) without Grounding DINO's duplicate full-pole boxes; raising the sign threshold to `~0.50` would eliminate almost all remaining traffic-sign FPs (`0.37–0.49`).
  - `road` / `snow` / `sidewalk` / `curb`: Much stronger `sidewalk` (10/10) and `curb` (8/10) recall than R0, **but** because concept prompts are independent rather than mutually exclusive, SAM 3 often emits both a tight cleared-pavement `sidewalk` mask (`score ~0.68–0.89`) and a second lower-score corridor `sidewalk` mask (`score ~0.38–0.63`) overlapping snow-covered sidewalks. Street-domain panoptic models (R1/R2) remain cleaner for mutually exclusive ground stuff masks.
- **Overall stage grade:** `useful` (7 `useful`, 3 `weak`; ~`18.5 s`/frame on CPU).
- **recommendation:** **Keep as top open-vocabulary component for `bus_shelter` + `bus_stop_sign` in the hybrid pipeline** — pair R1 Mask2Former (for mutually exclusive `road`/`sidewalk`/`curb`/`snow` stuff masks) with R3 SAM 3 on `bus shelter` (`threshold ~0.30`) and `bus stop sign` (`threshold ~0.50`) for high-precision shelter/sign masks and boxes.
