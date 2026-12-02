# Research plan — snow cleaning quality at bus stops (CV)

## Product context

Assess snow-cleaning quality at public transport stops from photos/video using computer vision.

**Target classes for detection/segmentation (auto-label candidates):**

| Class id | Meaning | Role for cleaning quality |
|---|---|---|
| `road` | carriageway | context / not boarding zone |
| `sidewalk` | pedestrian pavement | waiting / approach zone |
| `curb` | curb / kerb | where snow is often piled |
| `snow` | snow cover / piles / slush (see aliases) | primary condition signal |
| `bus_shelter` | stop pavilion | scene anchor / ROI |
| `bus_stop_sign` | blue bus-stop pictogram sign | gate: “this is a stop” |

No single pretrained model covers the full set → expect a **hybrid** stack later (street-seg + open-vocab).

**Sample images (R0):** `docs/screenshots/*.png` (winter stop scenes). No other raw set yet.

---

## Stage machine (research)

| Stage | Goal | Cloud? | Status |
|---|---|---|---|
| **R0** | One pretrained model as auto-labeler: install → label → overlay → Gemini (agent) free-form review | yes | **CURRENT** |
| R1+ | Next models one-at-a-time (same loop); compare reviews | yes | queued |
| R-gt | Small human GT / IoU only after useful auto-labelers emerge | local | later |

IoU grids and product metrics are **out of scope for R0** (no GT yet).

---

## Model queue (one cloud run = one model)

| Priority | Model | Expected classes | Output |
|---|---|---|---|
| **R0 (now)** | **Grounded-SAM / LangSAM** | all 6 via text prompts | instance masks |
| R1 | Mask2Former (Mapillary Vistas) | road, sidewalk, curb, snow | panoptic |
| R2 | OneFormer (Mapillary) | same as R1 | panoptic |
| R3 | SAM 3 (concept) | all 6 | concept masks |
| R4 | Grounding DINO / YOLO-World | shelter, sign | boxes only |
| R5 | SegFormer (Mapillary), CAT-Seg | stuff / open-vocab | semantic |

**Why Grounded-SAM first:** only open-vocab path can propose pavilion + stop sign in the same pass as snow/road — closest to a full auto-labeler for the dataset.

### Prompt aliases (open-vocab)

```
road
sidewalk
curb
snow
snow pile
slush
bus shelter
bus stop pavilion
bus stop sign
```

Report `snow` / `snow pile` / `slush` separately when the model returns them; map into class `snow` for summary tables.

---

## R0 — cloud loop (single model)

**Platform:** Cursor Cloud Agent (`cloud_in/` → agent → `cloud_out/`).

**Inputs:** copies of `docs/screenshots/` into `cloud_in/inputs/` (no gold labels).

**Agent steps:**

1. Install deps + download weights for **Grounded-SAM / LangSAM** only.
2. Run inference on every image in `cloud_in/inputs/` with the prompt list above.
3. Write raw predictions + one **color overlay PNG per image** (legend with class colors).
4. **Judge:** cloud agent calls **Gemini** (vision) with original + overlay; free-form Russian or English notes per image: present classes, correct / false / missed labels, overall auto-labeler grade `useful` | `weak` | `unusable`.
5. If Gemini fails (API/quota/vision): do **not** invent a review — set run status `judge_failed`, keep overlays, write that in the report; human reviews locally.

**Outputs (`cloud_out/`):**

- `overlays/*.png` — visualization
- `predictions/` — masks/boxes/JSON as produced
- `review.md` — per-image Gemini (or judge_failed) notes + short summary
- `notes.md` — install issues, runtime, prompt tweaks tried
- `run_meta.json` — model id, prompts, image list, status (`ok` | `judge_failed` | `failed`)

**Local after ingest:** look at overlays + `review.md`; decide go/no-go for this model; queue next stage.

### R0 done criteria (qualitative)

**Success (candidate useful):**

- On ≥ ~70% of frames where an object is clearly visible, the overlay is recognizable for that class (shelter/sign/snow piles especially).
- No systematic road↔sidewalk swap on cleared pavement.
- Snow piles vs wet asphalt better than chance (per judge + spot check).

**Fail:**

- Masks systematically wrong class / snow = all white regions (sky, walls).
- Shelter/sign never found with reasonable prompts.
- Install/inference broken → `failed` in `run_meta.json`.

---

## Later comparison (not R0)

When several models have R-stage reports:

| Metric | Street-seg | Open-vocab seg | Detection |
|---|---|---|---|
| road / sidewalk / curb / snow masks | ✓ | ✓ | ✗ |
| shelter / sign presence | ✗ | ✓ | ✓ |
| speed, prompt stability | ✓ | ✓ | ✓ |
| IoU vs GT | only after R-gt | only after R-gt | boxes if GT |

Customer-facing 3×3 grids / CSV IoU — after partial GT exists.

---

## Cloud vs local

| Work | Where |
|---|---|
| Install model, inference, overlays, Gemini judge | **Cloud** |
| Approve stage, pack `cloud_in/`, ingest `cloud_out/` | **Local** (orchestrator) |
| Human spot-check overlays; GT labeling | **Local** |

---

## Handoff artifacts

- Stage prompt (English): `prompts/r0_grounded_sam.md` (archive); active copy → `cloud_in/prompt.md` on handoff.
- Progress: `agent_docs/progress/plan.md`, `agent_docs/progress/log.md`.

**Next after this plan:** cloud-agent-setup (if first run) → pack/push handoff — **not** packing in this planning step unless asked.
