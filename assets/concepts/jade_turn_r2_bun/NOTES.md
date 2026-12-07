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
