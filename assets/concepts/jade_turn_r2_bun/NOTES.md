# Jade r2 turnaround: bun + two pencils, v2

v1 (a top-knot set too high, with bun size and pencils varying ~15% between views) is in `v1/` (notes in `v1/NOTES_v1.md`).
v2 answers Jade's note of 2026-12-06 17:20: keep the bun within the range of her other two-pencil bun drawings.

## Method
- **Survey:** `BUN_RANGE.md` and `survey_contact.jpg`. The rewind-take-two origin is weighted highest. Drawings only; no photo was looked at or sent.
- **Generation:** openai/gpt-image-2 edits via Cloudflare (`tools/gen/cf.py`), quality high, 1024x1280. The script is `work/jade_bun/v2/gen.py`.
  - References: the padded r2 view, a canonical bun crop for that view angle (`work/jade_bun/v2/in/canon_*.png`, built by `make_refs.py` from the RW origin sheet and the paper turnaround, with eraser hues swapped to one 3D layout), and `pencils_ref.png`.
  - Prompts are in `work/jade_bun/v2/prompts/`.
- **Alignment:**
  - Face views use `work/jade_bun/tools/align.py` (edge correlation below the eyes).
  - The back view was aligned by hand on the ears (`place.py`).
  - Aligned takes are in `work/jade_bun/v2/al/`; the raw picks with their JSON are in `raw/`.

## Picks (scale, dx, dy)
- head_front = d (1.14, -80, -96)
- head_high_front = c (1.07, -48, -76)
- head_q34_l = j (1.24, -136, -208). This is a re-edit of take a. The face is slightly more frontal than r2, so there is mild ghosting in the blend.
- head_q34_r = c (1.23, -156, -200)
- head_profile_l = a (1.10, -44, -68). This is the bun master.
- head_profile_r = c (1.23, -84, -184)
- head_back = g (manual 1.204, -99, -181)
- body_turn = b (1.00, 4, -4). In its side figure the X is narrow, with pink forward.

Rejected takes:
- back h and i: the caps sat below the head top.
- back k: oversized head.
- Earlier q34_l takes: the face turned too frontal.
- Other takes were discarded for bun height or size outliers.

## Pencil layout (one 3D arrangement)
Pink leans to her right (slightly forward) and blue to her left (slightly back): a wide X across the head through the bun, with the crossing hidden inside it.
- Front: pink L, blue R.
- Back: blue L, pink R.
- Both 3/4 views: pink L, blue R.
- Profiles: pink on the face side.
- Tips: hidden in front views; they peek below the bun at about ear height in side and back views. Blue has the rainbow core, pink the graphite core.

## Consistency
See `BUN_RANGE.md`, section "Where v2 sits".
- Bun diameter is 0.418 H ±2%; bun centre is 0.72 H ±3%.
- Pencil eraser rise varies from 0.02 to 0.16 H, and spread varies by view. The pencils are less consistent than the bun.
- For the 3D model, take the pencils from front + profile_l.

## Audit
`audit_crops.jpg` holds 2x crops of every head view. All pass:
- caps up, one blue and one pink, never matching;
- an X, not parallel, with the crossing hidden;
- tips not in front of the face;
- no loose long hair, no glasses, no freckles.

The faces were checked against r2 via the blend sheets in `work/jade_bun/v2/` (check.py).

## Spend
42 gpt-image-2 calls tagged `jade_bun_v2_*` in `media/genlog.jsonl`, about $9.97.

## Open items
- The pencils are not as consistent as the bun.
- q34_l shows slight face drift.
- The bun is at the large end of the range; it could be shrunk to ~0.36 H in 3D if Jade prefers.

# v3 (2026-12-06, late): pencils in low at the bun base, from one 3D layout; bun slightly messier

Answers Jade 23:55 ("the back and front look good because the pencils are inserted near the base ... can you have the profile and 3/4 match?") and 23:58 ("also make the bun slightly messier"), plus the coordinator's follow-up: the pencils must be geometrically consistent across views so a 3D model can be built from them.
The v2 images are kept in `v2a/`. body_turn was not changed.

## 3D proxy (`proxy/`)
- `cams.py`: the solved r2 turnaround cameras of r34x1 (`work/jade_r15/build/r34x1_shots.json`, viewer.gd convention), mapped to the padded 1024x1280 bun frame (+256 px headroom). There is no solved back camera; the back uses the front solve turned 180 deg (`back_fit.json` = no extra offset).
- `proxy.py`: fits the bun ellipsoid to the v2 bun (profiles + back) and the two pencils to the approved v2 front and back (caps, image angles, back crossing). Depth, which front/back cannot see, follows Jade's note: the crossing sits inside the lower bun right next to the head (the bun base), pink tilted 10 deg forward, blue 10 deg back. Writes `proxy.json` (3D points, per-view pixel positions) and `proxy.glb`.
- `render_guides.py` / `render_pencils.py` (Blender 4.5, `blender -b --factory-startup -P ...`) and `compose.py`: the flat guides `guides/VIEW_guide.png` and shaded pencil layers `guides/VIEW_pencils.png`. The head occluder is the r34x1 skull plus a 3.3 cm hair shell (r2's painted hair stands 74-90 px above the skull).
- Result (glTF metres, +x her left, +y up, +z forward): bun centre (0.00, 1.554, -0.126), radii 0.071 / 0.061 / 0.058; crossing (0.00, 1.543, -0.095) = 0.63 H above the chin in front/back, 0.04 H below the bun centre and 3.2 cm in front of it (toward the head); pencils 0.20 m long (about 17 cm at the model's 1.17x head scale), 39-40 deg from vertical, spread 74 deg, both clear the skull. Fit to the front/back caps: 17 px RMS (front and back as drawn disagree by about that much with each other).

## Where the drawings and the 3D disagree (not fixable by placement alone)
- **3/4 views:** the v2 3/4 drawings put the bun about 200 px further behind the head than one 3D bun can be under the solved 3/4 cameras (the face is drawn at ~21 deg, the bun as if at ~45-50 deg). Jade asked to keep each drawn bun, so the 3/4 guides move bun + pencils together by a 2D shift (`view_shift_px` in proxy.json): the pencils keep their 3D relation to the bun. For the 3D model, take the bun from the profiles/back, not from the 3/4 views.
- **high_front:** the painted hair top is 145 px (about 7 cm) above the skull there versus ~3.3 cm in the other views, so the proxy's caps land just at the hair line (0.01 H) while the painting has them 0.15-0.18 H above it. A take painted to the proxy (`work/jade_bun/v3/al/head_high_front_b.png`) read as caps floating over the crown, so high_front keeps the v2 pencils (messier bun only). Not for 3D measurement.
- **front:** kept as v2 (approved); its caps sit 25 px (0.04 H) higher than the proxy, the price of fitting front and back together.

## Method
- Bun mess: master = back take b (v2 back edited: a few loose strands and wisps, the coil less perfect, two flyaways at the base, pencils untouched). The other views got it as a reference.
- Profiles and 3/4: v2 view edited for mess (take a) -> old pencils removed and the proxy's shaded pencils pasted at their 3D positions (`work/jade_bun/v3/prepaste.py`) -> gpt-image-2 finishing pass with the 3D guide and the master as references (prompt `prompts/_integrate.txt`) -> aligned and composited back onto v2 so only the bun/pencil region changes (`comp.py`) -> ghost clean-up of old pencil remnants on the background (`clean.py`).
- Scripts: `work/jade_bun/v3/` (gen.py, prepaste.py, comp.py, clean.py, check.py, sheet.py); raw takes and JSON in `raw/`, composites in `al/`, picks in `final/` with `final/check.jsonl`.

## Picks
front a, high_front a, back b, profile_l e, profile_r d, q34_l c, q34_r c.
Rejected: back a (tip cores swapped), profile/q34 a (painted without the 3D layout; pencils still high), b (model shortened the pencils), profile_l c/d/f and q34 d/q34_r e (caps 40-120 px off the guide), high_front b/c (see above), extend.py hack (cut-and-slide caps; looked pasted).

## Checks (`work/jade_bun/v3/check.py`, final/check.jsonl)
Eraser-cap centre minus the 3D guide's cap centre, px (dx, dy); cap height above the hair top in H:
| view | pink | blue | caps above top (H) | dark-hair area vs v2 |
|---|---|---|---|---|
| profile_l | +4, -13 | +20, -5 | 0.08 / 0.11 | -1.4% |
| profile_r | +12, -10 | -1, -6 | 0.07 / 0.01 | -1.5% |
| q34_l | -2, -27 | -3, -14 | 0.18 / 0.17 | -3.3% |
| q34_r | -3, +9 | -23, +13 | 0.15 / 0.13 | -1.3% |
| back | +30, -5 | -26, -4 | 0.11 / 0.12 | +2.4% |
| front | +16, -25 | -12, -25 | 0.15 / 0.15 | -0.5% |
| high_front | -35, -112 | +14, -106 | 0.18 / 0.18 | -0.1% |
- Hair/bun silhouette bounding boxes are within 12 px of v2 in every view (q34_l right edge 936 -> 924, under 5% of the bun width); the mess did not grow the bun.
- Audit at 2x: `audit_crops_v3.jpg`. All views: caps up, one pink and one blue, an X with the crossing hidden in the lower bun, pencils going into the bun at its base, not lying on the hair; tips hidden or just peeking under the bun (graphite on the pink pencil, rainbow on the blue one where visible); no glasses, earrings or freckles added; face, ears and jacket are v2 pixels.
- Minor: a faint speck below the bun in profile_r; in q34 the pink pencil enters at the crown/bun join, which reads right but is a shifted (2D) placement.

## Spend
25 gpt-image-2 calls tagged `jade_bun_v3_*` in `media/genlog.jsonl`, about $5.61.
