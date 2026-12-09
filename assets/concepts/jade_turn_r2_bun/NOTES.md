# 3D bun b (Astra, 2026-12-08)

The fitted coil moved 3.2 cm up and 6.0 cm forward on average. Its narrower upper layers form a mound over the part. Both library pencils are 1.25× size, with colored erasers, ringed metal cuffs and a hidden crossing inside the hair. The lower face-framing locks are fuller. Two tapered, closed hair meshes smooth the temple edges. The original face geometry, morphs and paint are byte-identical.

| Measure | v5 | Bun a | Bun b |
|---|---:|---:|---:|
| Front mound, H² | .0479 | .0035 | .0489 |
| Three-quarter L / R, H² | .1337 / .1353 | .0246 / .0265 | .0533 / .0617 |
| Profile protrusion L / R, H² | .0944 / .0896 | .1508 / .1371 | .0972 / .0906 |
| Profile X opening L / R, degrees | 41.1 / 37.2 | 7.1 / 3.7 | 41.1 / 40.8 |
| Front lock coverage, H² | .1706 | .1042 | .1516 |

The three-quarter bun remains too central and is short by .0804 / .0736 H². The back and profile bun sit higher than painted. Both front caps clear the highest hair pixel, pink by 60 px and blue by 29 px. The right profile reverses the painting's pencil-color order. Rapier measured 12.70 / 8.25 mm pencil–head clearance, 13.12 mm between pencils and contact with hair on both. The static checks do not measure friction or animation.

Both side-swapped blind readers chose b in all seven painted views (14–0), and both identified their identical pair. One preferred a's bun height in back and left profile. Uncovered face change is 0 px throughout. The canonical score is 30/39 unmasked versus a's 32/39, and 39/39 with the accessory mask for both. All three primary iris/sclera fields match exactly. The report gives every failed field, the auxiliary eye results, per-view pencil coordinates and lock coverage.

[Comparison sheet and nine renders](3d_b/sheet.jpg) · [Local GLB](../../../work/jade_bun/3d_astra/build/oj_core_j1c_bun3d_b.glb) · [Astra's report and notes for Opus](../../../work/jade_bun/3d_astra/ASTRA_BUN_B_REPORT.md) · [Work log](../../../work/jade_bun/3d_astra/LOG.md)

# 3D bun a (2026-12-08): first real 3D updo (Hunyuan3D hair + library pencils) on oj_core_j1c

Answers Jade 12-08 "start it": try Hunyuan3D first, built to the v5 hairstyle, with pencils placed as in the origin sheet and the paper turnarounds. GLB: `work/jade_bun/3d/build/oj_core_j1c_bun3d.glb` (not committed). Sheet: `3d/sheet.jpg` (v5 painting | 3D, same camera, 7 views, plus two back-3/4 views). Renders: `3d/head_*.png`. Work and log: `work/jade_bun/3d/` (`LOG.md`).

## Method
- **Hunyuan3D** (fal, v3.1 pro, multi-view; drawings only). Three runs: four views (front, back, both profiles), six views (adds the 3/4 views), and front only. Total cost $1.90 (balance went from $62.58 to $60.68). The pick is the four-view run. The six-view run needed a 14.8 deg turn to fit, and its 3/4 inputs pulled the bun high and lopsided. The front-only run made a high top-knot.
- **Fit** (`align.py`): a similarity transform of the whole Hunyuan head to the v5 silhouettes above the chin, through the solved turnaround cameras. IoU: front .83, back .87, profiles .89/.83.
- **Hair** (`extract.py`, `dec.py`, `fit.py`): the dark-texture region, without the black top, brows and eyes, is decimated to 90k triangles. Then:
  - Any hair within 2.5 mm of the head is pushed out; 34 vertices stay inside.
  - Hair in front of the eyes, brows, nose or mouth is moved sideways.
  - The hairline edge is set 1.5 mm off the skin and smoothed.
  - Strand flow is set per region: scalp toward the bun, round the bun, down the locks.
  - The strand map is taken from the Hunyuan texture.
- **Pencils**: Poly Haven "Stationery Supplies" pencil_new_a (CC0), real size 19.39 cm x 7.9 mm, recoloured by zone (`pencil_lib.py`). Each pencil is one rigid straight stick (`pencil_fit2.py`), fitted to:
  - the drawn pencil pieces in front, back and profile_l (profile_r mirrors profile_l, so the two contradict each other on the X tilt);
  - at least 12 mm of tip out of the hair;
  - at least 6 cm inside the hair;
  - at least 6 mm clear of the skull;
  - at least 9 mm between the two pencil axes.
- **GLB** (`build.py`): a splice of oj_core_j1c. The new mesh JadeBunHair (film_hair, flow in COLOR_0) and the mesh JadePencils are rigid on the Head joint. The hair-down JadeHair is cut to nothing. All other meshes keep their bytes.
- **Renders** (`render.sh`): a copy of the opus_j5 Godot viewer (no_focus=true), through gpu_yield, at the v5 framing (`make_shots.py`).

## Checks
- **Face**: face core = eyes, brows, nose and mouth (`facegate.py`, compared with the bare head render). Uncovered face pixels changed: 0 in every view.
  - Core pixels covered by the new hair: front 802 (the hair-down build covered 4101), q34 4451 / 2964 (6429 / 5651), profiles 9138 / 9925 (1339 / 1293).
  - In profile, the face-framing lock in front of the ear covers the temple and the cheek behind the eye.
  - The canonical head scorer gives **32/39** (hair-down build: 39/39 in the same session). The 7 fails are lpips (front, q34_l, q34_r), contour (q34_l, q34_r) and dE.skin (q34_l, q34_r). Its fixed face masks and the hair-down r2 reference include the face edge, and the new locks cross that edge. Iris and eye fields are identical.
- **Pencils** (`phys/pencil_check.mjs`, Rapier; convex hulls of the real pencil meshes):
  - no contact with the head (23.1 mm and 36.7 mm clear);
  - the two pencils are 0.64 mm apart where they cross;
  - both are embedded in the hair (6.5k contact points each), not floating;
  - 102-103 mm of each pencil is inside the hair, and the sharpened tips come out 11-12 mm under the bun;
  - caps up, pink on her right and blue on her left, an X crossing inside the bun near its base.
  - Hair friction holding the pencils is not simulated.
- **Measures vs v5** (`measure.py`, `renders/e/measure.json`; H = v5 chin to hair top):
  | view | 3D bun centre (H above chin) | bun outline behind the head, centre v5 / 3D (H) | area v5 / 3D (H^2) | caps vs drawn (px) pink; blue | pencil angle 3D / drawn (deg) | locks v5 / 3D |
  |---|---|---|---|---|---|---|
  | front | 0.76 | (mound) 1.06 / 1.00 | .048 / .004 | +12,+23; -4,+25 | 41 / 43; -42 / -43 | .171 / .121 |
  | high_front | 0.75 | - | - | +69,+108; -30,+108 | 41 / 39; -43 / -40 | .157 / .107 |
  | q34_l | 0.77 | .79 / .90 | .134 / .025 | -170,+51; -121,+34 | 42 / 40; -39 / -42 | .158 / .119 |
  | q34_r | 0.78 | .75 / .93 | .135 / .027 | +218,+1; +219,-7 | 35 / 38; -41 / -40 | .168 / .134 |
  | profile_l | 0.745 | .72 / .74 | .094 / .151 | +58,+23; -65,-1 | 10 / 17; 3 / -25 | .136 / .171 |
  | profile_r | 0.705 | .69 / .70 | .090 / .137 | +80,-3; -37,+43 | -7 / 24; -3 / -13 | .122 / .142 |
  | back | 0.77 | - | - | -56,-11; +31,-7 | -41 / -47; 42 / 46 | - |
  - The bun centre is one 3D point: 0.745 H in profile_l, against BUN_RANGE target 0.76 and the v2 profile 0.70.
  - Hair top vs v5: front -0.15 H, high_front -0.23 H, other views within 0.04 H.

## Open items (honest)
- **3/4 views**: the painted 3/4 bun is drawn about 200 px further back than one 3D bun can sit (known since v3). The 3D bun stays close to the head, so the 3/4 caps are 120-220 px off and the bun outline behind the head is about 1/5 of the painted one.
- **Front**: no bun mound over the crown (painted .048 H^2, 3D .004), and the hair top is 0.15 H lower. The painted front hair is taller than the 3D head allows.
- **Profiles**: the bun and back hair stick out about 55% more than painted (outline 0.89 H wide against 0.60). The pencil X is narrow in profile (about 11 deg, drawn about 41). A blue tip tilted toward the face would run into the skull, and the two profile drawings contradict each other anyway.
- **Real pencils are shorter and thinner** than the painted ones (painted about 0.85 H, real 0.74 H). So the caps sit at the hair top in front, and only about 1 cm of tip shows under the bun (the canon allows hidden tips).
- **Locks** are thinner than v5 in front and 3/4 (about v4 level) and fuller in profile.
- **Hairline**: smoothed, but there is a step on her right temple, where a lock ends at brow level beside the brow tail.
- **Untested**: no spring bones or motion (rigid on the Head joint), no lip-sync or turn tests, no cast shadows (viewer). There is only one candidate, so no blind readers were run.
- Hunyuan3D output terms: check them before release (see docs/credits_models.md).

# v5 (2026-12-08): fuller face-framing locks, messier bun; face, jacket and pencils = v4 pixels

Answers Jade 12-08: "run a v5 with fuller face-framing locks and a messier back bun." Only the hair changes. Picks are in `v5/` (v4 and the top-level files are untouched). Sheet: `v5/sheet.jpg` (origin | paper | v4 | v5 per view). Audit: `v5/audit_crops_v5.jpg`. Work: `work/jade_bun/v5/` (log in `LOG.md`).

## Method (`work/jade_bun/v5/`)
- **Refs** (drawings only; no photo sent): the v4 drawing crops (`in/rw_*`, `in/pt_*`, copied from v4) and the v4 pick padded to 1024x1536 as the edit base (`make_refs.py`).
- **Generation**: gpt-image via the Codex CLI (`gen.sh`, one tmux session per job). Prompts (`prompts/`) ask for hair-only changes and include the pencil and hair rules. Round 1: all 7 views, takes a/b (3 refs). Round 2: takes c/d for the other 6 views with a 4th ref: front b (match its locks), or profile_r b for the back (the same messy bun).
- **Pencil mask**: pencil pieces read by hand on gridded v4 crops (`pencils.json`, `grid/`) -> capsules (`pmask.py`, half-width 24 px). Inside each capsule, `pmask2.py` keeps only the pencil body (pencil-coloured pixels, closed and hole-filled, plus the graphite/rainbow point, dilated 2 px) -> `in/ptight_*`.
- **Composite** (`comp.py`): align to the v4 base (all picks aligned at s=1.00, dx/dy=0). Exact v4 pixels (weight 0) in the face core (v4 skin eroded 34 px), the jacket (below chin + 0.10 H) and the tight pencil body. Inside the capsule, v4 pixels are also used wherever the take painted pencil colours ("ghost" pencils). The blend is feathered only outward from these areas. Outer cheeks/temples take new pixels only where the take paints hair (the locks).
- A first composite kept the whole capsule as v4. That left straight seams where old hair met new hair at the pencil ends (visible at 2x), so the tight mask replaced it.

## Picks
front = a, high_front = c, q34_l = d, q34_r = c, profile_l = d, profile_r = d, back = c.
- front a over front b: b had slightly fuller locks (coverage 0.177 vs 0.171) but its bun top rose 0.076 H above v4 (a: 0.04 H).
- Round-2 views were matched to front b. Its locks are the same shape as front a's, so the views stay consistent.

Rejects:
- profile_l a: drew a back view (align score 233).
- q34_l c: bun back edge +0.06 H (bigger bun). q34_r d: top +0.06 H.
- back a/b/d: a and b still close to a coil; d has many flyaways on top (top +0.05 H). back c has clearly loose loops.
- Others: less full or less messy than the picks.

## Checks (`final/check.jsonl`, `final/lockcov.json`)
**Pixels vs v4** (on the saved PNGs):
| view | face core px / changed | pencil body px / changed | capsule px / changed (hair beside pencil) | jacket changed | extra pencil px |
|---|---|---|---|---|---|
| front | 43545 / 0 | 12168 / 0 | 16662 / 4442 | 0 | 0 |
| high_front | 25486 / 0 | 12534 / 0 | 17449 / 4602 | 0 | 0 |
| q34_l | 29252 / 0 | 18253 / 0 | 30200 / 10826 | 0 | 0 |
| q34_r | 38402 / 0 | 16538 / 0 | 29339 / 12490 | 0 | 0 |
| profile_l | 5140 / 0 | 17422 / 0 | 26654 / 8792 | 0 | 0 |
| profile_r | 8049 / 0 | 16361 / 0 | 26437 / 9938 | 0 | 0 |
| back | (no face) | 22473 / 0 | 35756 / 11054 | 0 | 0 |
"Extra pencil px" counts pencil-coloured pixels that the composite has on former v4 hair or background, away from the pencils. A value of 0 means no added or moved pencil.

Because the pencils are v4 pixels, every v4 pencil check carries over unchanged: caps up, one pink and one blue, never matching; X with the crossing hidden; straight lower ends; pink graphite, blue rainbow; no tips in front of the face, ears or hairline. Re-checked by eye on the 2x audit.

**Lock coverage** (dark hair, not inside the filled skin region, from top + 0.42 H to the chin, in front of the ear; per H^2; origin landmarks read by hand on `grid/rw_*`):
| view | v3 | v4 | v5 | origin |
|---|---|---|---|---|
| front | 0.063 | 0.107 | 0.171 | 0.192 |
| high_front | 0.068 | 0.092 | 0.157 | 0.192 (front) |
| q34_l | 0.053 | 0.113 | 0.158 | 0.176 |
| q34_r | 0.058 | 0.125 | 0.168 | 0.176 (mirrored) |
| profile_l | 0.062 | 0.115 | 0.136 | 0.130 |
| profile_r | 0.067 | 0.102 | 0.122 | 0.130 |
v5 is 40-70% fuller than v4 in the front and 3/4 views. It is 10-20% below the origin's front and 3/4 values and level with the origin's profile.
**Locks end at the jaw / top of the collar** in all views. This holds by construction (below chin + 0.10 H everything is v4's jacket), and the 2x audit confirms it. No locks over the chest or in front of the shoulders. No hair over the eyes (the face core, which holds the eyes and brows, is v4).

**Bun silhouette vs v4** (`bun.py`, now measured against v4; + = higher / further out):
- Top: front +0.04 H, high_front +0.02, q34_l +0.01, q34_r +0.035, profile_l +0.01, profile_r +0.01, back +0.01.
- Bun back edge: q34_l +0.015, q34_r +0.03, profile_l +0.03, profile_r +0.01.
- Back band width: +0.03 H.
- All within BUN_RANGE.md. The small growth comes from loose loops and flyaways, not a bigger bun core.

## Open items
- **Front bun top** is 0.04 H higher than v4 (loose loops on top).
- **Locks still a little thinner than the origin** in the front and 3/4 views (coverage about 10-20% under). A front-b-style take would be fuller, but it raises the bun.
- **Inherited v4 blemishes** on the pencils are kept, because the pencils are v4 pixels: a dark dot on the back's blue (rainbow) tip, and a light dot on the profile_l pink tip's wood.
- **Hair-pencil contact**: next to the pencil body the new hair meets v4 pixels with a 3 px feather. At 2x it reads as hair passing behind the pencil; one faint light edge remains beside the q34_l lower end.
- The lock-coverage metric is approximate (thresholded dark pixels; the drawings' black outlines count as hair).

## Spend
26 Codex image_gen calls (ChatGPT plan; round 1: 14, round 2: 12). No Cloudflare calls. No GPU.

# v4 (2026-12-08): origin-sheet hairstyle (face-framing locks, messier bun) and paper-turnaround pencil placement, pencils straight

Answers Jade 12-08: "have the 2d reference do another take using the first pencil drawing as reference for the face framing pieces of hair and how messy the bun should be", and her follow-up: "the top left [RW origin bun sheet], and the paper turnarounds are pretty good in terms of pencil in bun placement position. the 3d looking model should emulate that, and the hairstyle." So v4 takes the hairstyle from the origin sheet and the pencil placement from the origin + paper turnaround (these replace v2a as the pencil-position reference). It keeps the 12-07 rule that each pencil is one straight rigid stick. The face is the approved r2/v3 face (v3 pixels; only the hair and pencils change). Picks are in `v4/` (v3's top-level files are untouched). Sheet: `v4/sheet.jpg` (origin | paper | v3 | v4 per view). Audit: `v4/audit_crops_v4.jpg`.

## Method (`work/jade_bun/v4/`)
- **Refs** (`make_refs.py`, drawings only): for each view, a crop of the RW origin bun sheet and of the paper turnaround at that angle. Where a drawing's eraser sides disagree with the one 3D layout (front pink L / blue R; back blue L / pink R; 3/4 pink L / blue R; profile pink on the face side), the eraser hues are swapped and/or the crop is mirrored (as in v2). The back uses the paper back (mirrored), plus the origin profile for the bun mess. The v3 view is padded to 1024x1536 because Codex image_gen returns 2:3 portrait.
- **Generation**: gpt-image through the Codex CLI (`gen.sh`, one tmux session per job, `codex exec`, built-in image_gen tool). 3 refs per call: padded v3 view (the edit base), origin crop, paper crop. Prompts are in `prompts/`; each job's prompt, refs and log are in `raw/`.
- **Composite** (`comp.py`): align the take to v3 (tools/align.py, on face and jacket edges) and keep v3 pixels for the face core (v3 skin eroded 34 px: eyes, brows, nose, mouth) and the jacket (below chin + 0.10 H). New pixels are used for the hair, bun, pencils and the area around the head. On the outer cheeks and temples, new pixels are used only where the take paints hair over skin (the locks).
- **Straight pencils**: the takes followed the drawings' pencil placement, but the lower ends that poke out under the bun were 6-11 deg (back: 8 deg and 70-80 px) off the line of the pencil's upper part. That is the same incoherence Jade flagged in v3. Fix:
  - `tipfix.py` moves each lower piece onto the straight line cap -> entry (points read by hand on gridded crops, `grid.py`; specs in `fix/*.json`). Each piece keeps its length and its distance from the cap.
  - Back only: `rotfix.py` first turns each upper part about its cap so that the line goes through the drawn lower end. This gives the paper back's wide X, with the tips coming out at the bun's lower sides.
  - A Codex finishing pass (`fin.sh`, 1 ref) repaints the patched areas. `final.py` uses its pixels ONLY in the old-piece areas, and only where it painted hair or background. The finishing passes kept painting pencils back at the old spots, adding a second tip or rainbow cores on the pink pencil, so those pixels are rejected and the pencils stay exactly as placed.
  - `ghost.py` cleans faint leftovers. `recolor.py` turns the pink pencil's point back to graphite where the model painted a rainbow core.

## Picks
front = a, high_front = a (no pencil fix needed: tips hidden behind the head), q34_l = b + tip fix (finishing d/c/a/b) + graphite tip, q34_r = a + tip fix (c/d/a/b), profile_l = b + tip fix (c/d/b) + graphite tip, profile_r = a + tip fix (c/a/b) + graphite tip, back = a + upper parts turned (-9.2 / +8.3 deg) + tip fix (d/c/a/b).

Rejects:
- front b and high_front b: the model drew a different view (a profile).
- profile_l a: the head turned to 3/4.
- Finishing passes a/b: they had the original as a second ref and moved the tips back to their old, bent positions.
- Finishing passes c/d, used whole: extra tip at the old spot (q34_l c, profile_l d), rainbow point on the pink pencil.
- back with tips moved inward (back_a pre, under the bun): it was straight, but it lost the paper back's wide X.

## Checks (`final/check.jsonl`, `straight.py`/hand readings)
**Caps vs the v3 3D guide** (`v3/check.py`, eraser centre minus the guide's, px), and cap height above the hair top (H):

| view | pink dx, dy | blue dx, dy | caps above top (H) |
|---|---|---|---|
| front | +21, -29 | -14, -25 | 0.15 / 0.15 |
| high_front | -41, -117 | +13, -107 | 0.18 / 0.18 |
| q34_l | -9, -34 | -113, -6 | 0.18 / 0.16 |
| q34_r | -2, +4 | -26, +15 | 0.14 / 0.13 |
| profile_l | -19, -29 | +41, 0 | 0.09 / 0.11 |
| profile_r | +6, -18 | -51, -36 | 0.07 / 0.06 |
| back | +18, +13 | -21, +4 | 0.07 / 0.11 |

Caps are above the hair top in every view. The guide is the v3 proxy, which is no longer the target: the paper/origin placement crosses the pencils higher in the bun. So the large offsets (q34_l blue, profile blues, and high_front, which was already off in v3) follow the drawings, not the proxy.

**Straightness**: perpendicular offset of the visible lower end from the line of its own upper part (cap -> entry), read by hand.
- Before the fix: q34_l 16-45 px (10.6 deg), q34_r 16-23 px (3.4 deg), profile_l 19-24 px (1.9 deg), profile_r 7-14 px (2.5 deg), back 68-80 px (6-8 deg).
- After the fix: 0 by construction (each piece is resampled onto the line). Re-read on the final back: 6-14 px, which is within hand-reading error and under half a pencil width.
- Front views show no lower ends.

**Angles vs the paper turnaround** (from vertical, pink / blue; spread):
- front: v4 41 / 43 (83) vs paper 42 / 46 (88).
- q34_l: v4 40 / 42 (81) vs paper 43 / 38 (81).
- q34_r: v4 37 / 39 (76) vs paper (mirrored) 43 / 38 (81).
- profile_l: v4 18 / 22 (40) vs paper 16 / 27 (43).
- profile_r: v4 11 / 23 (34) vs paper 16 / 27 (43).
- back: v4 ~45 / ~46 (91) vs paper 48 / 45 (93).

Entry/crossing: as in the drawings. Front: the pencils come out beside the bun at the crown. 3/4 and profile: the shafts go into the upper bun and cross inside it; one sharpened tip (graphite) comes out below and behind the bun at about ear-top height (q34_r: the blue pencil's rainbow tip). Back: the X crosses in the bun and the tips come out at the bun's lower sides.

**Bun silhouette vs v3** (`bun.py`, opened dark-hair mask; + = higher / further out):
- Hair-and-bun top: front +0.04 H, high_front +0.06, q34_l +0.10, q34_r +0.03, profile_l +0.03, profile_r +0.02, back -0.01.
- Bun back edge: q34_l -0.01 H, q34_r +0.02, profile_l -0.04, profile_r -0.02.
- Back bun band width: -0.01 H.
- The top rises mostly from the origin-style crown volume and the loose loops on top. In q34_l the bun itself sits higher (centre ~0.82 H, inside the 3/4 range of 0.80-0.85 in BUN_RANGE.md; diameter ~0.36-0.40 H).

**Audit at 2x** (`v4/audit_crops_v4.jpg`): passes in all views:
- caps up; one pink and one blue, never matching;
- an X with the crossing hidden in the bun;
- no tips in front of the face, ears or hairline;
- pink pencil's point graphite, blue pencil's rainbow;
- face = v3 pixels (eyes, brows, nose, mouth unchanged); no glasses, earrings or freckles;
- locks end at the jaw / top of the collar, none over the chest or in front of the shoulders.

## Open items
- **Back bun is tidier than the origin.** It is a smooth coil with flyaways on top and a few loose strands below; less messy than v3's back and the origin's loose loops. It is the paper back's coil, so if Jade wants it messier, that is a hair-only follow-up.
- **q34_l bun is higher and bigger.** It reads a little higher and larger than in v3 and the other views (origin 3/4 style).
- **Base patch in q34_l.** There is a faint warm patch at the base of the lower pencil end.
- **Lower ends are pasted.** The lower pencil ends were moved deterministically, so hair does not wrap over their upper ends as much as the model would paint it. They come out from under the bun edge.
- **Profile tip side.** In the profiles the visible tip is the pink pencil's (down and back). That is consistent with one 3D X (pink: her right-front-top to her left-back-low).

## Spend
38 Codex image_gen calls (ChatGPT plan; 14 takes + 24 finishing passes). No Cloudflare calls.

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

# 3D bun c (Opus, 2026-12-09)

Pencils widened 1.4× in cross-section to v5's ~30–33 px shafts, length kept. They are refitted from the painted caps through the knot: the X crosses hidden inside the knot and the tips exit below it in the back view. The old bun is replaced by a seated, procedural two-ply twisted knot with a hair core and a hair under-shell. That also removed 733 crown-to-bun junction faces (b's fan). Side locks are 25% shallower; the hanging nape cards are trimmed. The face is untouched: 0 changed px outside hair/pencils, eye zones 0 px, masked 39/39 (unmasked 31/39, hair over the scorer mask).

| Measure | v5 | Bun b | Bun c |
|---|---:|---:|---:|
| Front mound, H² | .048 | .049 | .050 |
| Three-quarter L / R, H² | .134 / .135 | .053 / .062 | .053 / .066 |
| Profile protrusion L / R, H² | .094 / .090 | .097 / .091 | .102 / .092 |
| Profile centroid L, H above chin | .723 | .913 | .882 |
| Shaft width front / back, px | 32 / 33 | 22.5 / 23 | 32 / 31.5 |
| Front cap error pink / blue, px | – | 73 / 58 | 36 / 22 |

Blind readers (2, side-swapped, control caught): **c** in back and both three-quarters, **b** in front, high front and both profiles. c's rope knot reads too neat ("braided coil", "stacked column" in profile). Next: keep c's pencils and seating, and give the knot a messy surface. Details: `work/jade_bun/3d_opus/OPUS_BUN_C_REPORT.md`.

# 3D bun d (Astra, 2026-12-09)

A re-seated Hunyuan knot with two loose crown loops replaces c's rope coil. An inset closed core holds the original c pencil lines. The pink and blue tips exit by 31.6 and 13.9 mm. The lower locks bend back towards the neck, and the sheet shows the aj60 sleeve patch and aj61 chest correction. [Turnaround sheet](3d_d/sheet.jpg) · [Build, gates and per-view votes](../../../work/jade_bun/3d_astra_d/ASTRA_BUN_D_REPORT.md)

| Measure | v5 | Bun b | Bun c | Bun d |
|---|---:|---:|---:|---:|
| Front mound, H² | .0479 | .0489 | .0505 | .0481 |
| Left profile centroid, H | .723 | .913 | .882 | .837 |
| Right profile centroid, H | .691 | .871 | .838 | .797 |
| Right profile lock coverage, H² | .1223 | .1436 | .1479 | .1415 |

Both blind readers chose d over b and c from the front. Overall d won 5 of 14 votes against b and 8 of 14 against c. Both readers preferred b in both profiles, and both earlier builds beat d from the back. All four identical-pair controls passed. Uncovered face and primary eye-zone changes were 0 px. The bun scores 39/39 masked and 32/39 unmasked. The jacket merge changed 0 above-collar pixels across the canonical and sheet cameras.

# 3D bun e (Opus, 2026-12-09)

d's Hunyuan strand surface is remapped onto a round ball (closed core, wrap loops, crown wisps) sitting lower and further back, ~2 cm down and ~3.5 cm back. The pencils are refitted with c's constraints: the crossing is hidden in the core and the tips exit below the knot. d's scalp, locks and jacket are kept. [Sheet](3d_e/sheet.jpg) · [Report](../../../work/jade_bun/3d_opus_e/OPUS_BUN_E_REPORT.md)

| Measure | v5 | b | c | d | e |
|---|---:|---:|---:|---:|---:|
| Front mound, H² | .048 | .049 | .050 | .048 | .030 |
| Profile centroid L / R, H | .723 / .691 | .913 / .871 | .882 / .838 | .837 / .797 | .810 / .769 |
| Profile area L / R, H² | .094 / .090 | .097 / .091 | .102 / .092 | .102 / .089 | .128 / .116 |

Blind readers (2): e vs b 6–8 (e wins back and q34_r), e vs c 3–11 (e wins front only), e vs d 7–7 (e wins front, back and profile_l). Both readers chose b and c over e in both profiles ("ball detached, far back"). Controls were weak (2/6). Face 0 px outside hair/pencils, eyes 0 px, masked 39/39, unmasked 32/39. aj6 jacket 0 above-collar px.

# 3D bun f (Astra, 2026-12-09)

E’s round knot sits 12 mm farther forward and 26 mm lower. Fifteen tapered locks gather the nape and sides into its base. D’s upper fold restores the frontal mound. The refitted straight pencils keep c’s thickness and have 3.67 mm of surface clearance between them. [Sheet](3d_f/sheet.jpg) · [Report](../../../work/jade_bun/3d_astra_f/ASTRA_BUN_F_REPORT.md)

| Measure | v5 | e | f |
|---|---:|---:|---:|
| Front mound, H² | .0479 | .0296 | .0463 |
| Profile centroid L / R, H | .723 / .691 | .810 / .769 | .738 / .694 |
| Profile area L / R, H² | .0944 / .0896 | .1281 / .1159 | .0927 / .0865 |

Both blind readers chose f over e and d in both profiles. They chose f in every back and rear-quarter comparison, b for its smoother profile sweep, and d from the front. On the seven matched paintings f scored 5–9 against b, 6–8 against d and 10–4 against e. All six identical-pair controls passed. The jacketed build scores 39/39 masked and 32/39 unmasked. Uncovered face, eye and jacket-only above-collar differences are all 0 px.

# 3D bun g (Opus, 2026-12-09)

Polish pass on f. One d fold loop made the crown spike and is now deleted. Eleven swept locks under a smooth dome fill the crown-to-ball dip. The scalp and fold got new flow-aligned UVs on the clean striped half of the streak texture, which removes the light blotches (they came from its baked left half). The fold is up to 45% wider for the front crest. Knot, pencils and attachment are unchanged from f. [Sheet](3d_g/sheet.jpg) · [Report](../../../work/jade_bun/3d_opus_g/OPUS_BUN_G_REPORT.md)

| Measure | v5 | f | g |
|---|---:|---:|---:|
| Front mound, H² | .0479 | .0463 | .0633 |
| Profile centroid L / R, H | .723 / .691 | .738 / .694 | .738 / .694 |
| Profile area L / R, H² | .0944 / .0896 | .0927 / .0865 | .0928 / .0865 |
| Profile top above v5 L / R, H | 0 | .143 / .171 | .112 / .140 |

Fresh blind readers still preferred f: g scored 2–8 against it (4 ties), 4–10 against d and 1–13 against b, with 5/6 controls correct. At judging-panel size every reader called the profile_l, back and rear-right pairs of f and g identical. In the front and three-quarter views, f's taller, messier crest reads more like a bun. A lower, rounder dome scored the same (2–10 against f) and was rejected. Gates: 0 px outside hair and pencils, 0 eye px, 39/39 masked, 32/39 unmasked (same failures as f), jacket 0 px. **Recommendation: keep f.**

## 3D bun h

Jade’s selected f crest keeps its front read. Both blind readers tied h with f head-on. Front protrusion measured .0479 H² in v5, .0463 in f and .0465 in h. High front and the two front quarters gained area, reaching .0413 / .0648 / .0581 H² against the drawings’ .1611 / .1337 / .1353. H arches the loose top strand in depth, fills the crown-to-knot dip and adds three rear turns. The refitted blue cap improved from −.096 to −.060 H above the highest hair in right profile, against +.140 H painted.

Across nine cameras h scored 10–6–2 against f and 9–9 against both b and d. Both readers chose h over f for high front, right three-quarter, back and rear-left three-quarter. Both still chose f and b in both profiles. All six controls were recognized. The delivered aj60 + aj61 build changed zero uncovered-face and eye pixels. It scored 39/39 masked and 32/39 unmasked. [Sheet](3d_h/sheet.jpg) · [Report, scores and release files](../../../work/jade_bun/3d_astra_h/ASTRA_BUN_H_REPORT.md)

## 3D bun i (Opus, 2026-12-09)

Starts from h's exact mesh. The crown behind the frontal fold is pressed toward the skull (35 → 18 mm), removing h's flat 1.68 m "helmet" plateau. The knot moves 14 mm back and 12 mm up, is stretched in depth and soft-clamped into a round ball. Upward loops keep a tuft above the crown for the front read. The pencils were refit with the c2 search. In profile the hair now runs from a 1.652 m crown down a smooth saddle (1.611) and up to a separate 1.675 m ball. [Sheet](3d_i/sheet.jpg) · [Report](../../../work/jade_bun/3d_opus_i/OPUS_BUN_I_REPORT.md)

| Measure | v5 | h | i |
|---|---:|---:|---:|
| Front mound, H² / centroid H | .0479 / 1.063 | .0465 / 1.041 | .0487 / 1.042 |
| Q34 L / R area, H² | .1337 / .1353 | .0648 / .0581 | .0733 / .0763 |
| Profile centroid L / R, H | .723 / .691 | .877 / .827 | .822 / .773 |
| Right-profile blue cap above hair, H | +.140 | −.060 | −.035 |

Fresh blind readers chose i over h in 17 of 18 votes across all nine cameras, with no losses and one tie (high front); front went 2–0. Against b, i won 12–6, but both readers still chose b in both profiles (b's bun sits higher and rounder, with a clear pencil V). Controls scored 5/6. Gates: 0 uncovered pixels, 0 eye-zone pixels, scorer 39/39 masked and 32/39 unmasked (same seven kinds as h), jacket aj70 aj61 aj62 kept. Open: nape/ear strand clean-up not done; profile hair envelope is still ~55% larger than painted.

## 3D bun j

J keeps i’s front tuft and rear wrap, narrows the scalp around the ears, and raises the coiled bun. Left/right profile protrusion fell from .1490/.1374 H² in i to .1075/.0977 in j, against .0944/.0896 in v5. Both pencil caps clear the hair in both profiles. The right blue rose from −.035 H to +.021 H, still below the drawing’s +.140 H.

Two fresh blind readers chose j over i at the front, high front, both profiles and both rear quarters. Across nine cameras j won 14–4 over i and 10–8 over b. Both readers still chose b in both profiles for its rounder outer coil and smoother curve to the nape. Both chose i in direct back. All six identical controls passed. Both GLBs scored 39/39 masked and 30/39 unmasked, with zero changed uncovered or eye-zone pixels. The jacket is aj70 + aj61 + aj62. [Sheet](3d_j/sheet.jpg) · [Report, build files and per-view votes](../../../work/jade_bun/3d_astra_j/ASTRA_BUN_J_REPORT.md)
