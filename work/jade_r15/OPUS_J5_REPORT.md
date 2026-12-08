# Jade body and clothes · Opus J5 (oj_core)

December 8, 2026 · Opus lead after Astra's four rounds, starting from **aj12**. [Four-view sheet](tmp/opus_j5/oj_jade_sheet.jpg) · [oj_core GLB](tmp/opus_j5/build/oj_core.glb) · J1 previews with the same body changes: [oj_core_j1b](tmp/opus_j5/build/oj_core_j1b.glb), [oj_core_j1c](tmp/opus_j5/build/oj_core_j1c.glb) · [Work log](tmp/opus_j5/LOG.md)

**oj_core = aj12 + four kept tags: the hands, the cuff, the 1420 patch and the shoes.** Two tags lost and were dropped: the first hand variant and the pockets. The hair "white fringe" job found that the hair isn't the cause, so it has no tag. The back-hair length (J1) is untouched.

Every tag is a small script that edits aj12's GLB in place (`splice.py`). The stacking script `combine.sh` applies them, and anything a tag doesn't touch stays byte-for-byte identical to aj12. Compared with aj12, oj_core changes only:
- JadeBody positions and normals (fingers and wrist)
- JadeShoes2 positions
- three textures (jacket, shoe and sole)
- 18 finger inverse binds and the matching node rotations

## Kept tags

| Tag | What changed | Measure | Drawing | aj12 | oj_core |
|---|---|---|---|---|---|
| **oj_hand** (variant E) | Rest-pose re-bind of the finger joints: the fan between fingers reduced to 15 %, no curl, thumb unchanged | Finger-gap error vs drawing (1 − skin/convex hull per hand crop), mean over 7 crops | 0 | 0.044 | **0.032** |
| | | Profile hand gap | 0.104 | 0.230 | 0.158 |
| | | Spread from the middle finger, index / ring / pinky | – | 15.6° / 10.7° / 17.6° | 2.3° / 1.6° / 2.6° |
| **oj_cuff** | 18 wrist-skin vertices pulled radially to 3 mm inside the sleeve (max move 3.8 mm). Up to 0.8 mm of skin poked through the right cuff, showing a skin-coloured square in the back view | Skin pixels on the cuff, back view | 0 | ~300 | **0** |
| **oj_patch** (r2) | 1420 MHz sleeve patch ×1.15, same canonical artwork. It is now turned forward 40° by rotating it around the sleeve itself, instead of Astra's sideways shift that smeared the far edge into a thick crescent | Patch width/height px, front | 29/46 | 18/41 | **27/46** |
| | | q34 | 34/48 | 27/40 | **37/47** |
| | | profile | 38/48 | 39/42 | **40/48** |
| | | Total error, all views | 0 | 26 | **8** |
| **oj_sh** (subagent) | Light shoe texels lifted to the drawing's white, and the toe box lowered ×0.7 so the laces show. The sole geometry and the floor contact (lowest point −0.0800) are unchanged | Upper colour, median BGR, front | 197,200,208 | 167,173,182 | **195,199,207** |
| | | Shoe IoU, front / q34 / profile / back | – | .657 / .450 / .596 / .526 | .656 / .458 / **.623** / .526 |

Silhouette IoU below the collar (Astra's colour-key method, same registration), aj12 → oj_core:

| View | aj12 | oj_core |
|---|---|---|
| Front | .8685 | .8684 |
| Three-quarter | .8125 | .8134 |
| Profile | .8780 | .8809 |
| Back | .8313 | .8313 |

## Blind readers

- **Readers and controls:** every round used two fresh Sonnet readers. They saw LEFT | DRAWING | RIGHT crops with sides swapped between the two readers and one identical-pair control each. Answer keys are in `tmp/opus_j5/readers/*_key.json` and the decoded answers in `readers/decoded.txt`.
- **Card scale:** cards were crops at 1.2–3× of the region each tag touches. No whole-figure round was run on oj_core.

| Tag | Candidate / aj12 / tie | Controls | Outcome |
|---|---|---|---|
| Hand variant C (spread closed, curl 12°/10°) | 2 / 6 / 4 | both tied | **Lost.** The curl shortened the fingers ("drawing fingers long and straight") |
| Hand variant E (spread only) | 0 / 0 / 12 | both tied | Readers saw no difference. **Kept on the measurement alone** (spread 0.044 → 0.032, and readers judged it no worse). It goes straight at the readers' recurring "spread fingers" note, but no blind reader confirmed it |
| Cuff | 2 (both strong) / 0 / 4 | both tied | Kept |
| Patch, round 1 | 4 / 2 | **both failed** (left-position bias; one reader answered LEFT on every card) | Discarded and re-run |
| Patch, round 2 (fresh readers) | 5 / 1 | both tied | Kept. The one loss (profile) called the badge "egg-shaped with a thicker outline" |
| Shoes | 5 / 1 / 2 | both tied | Kept |
| Pockets (oj_pk) | 2 / 5 / 1 | both tied | **Dropped** |

**Why the pockets were dropped.** The subagent's numbers favoured them:
- The pockets bulged the leg outline by 11.2 px at the thigh (front) and now bulge it by 4.6.
- IoU went up in all four views; front rose from .8685 to .8787 and back from .8313 to .8436.
- The lean-side ROM flags fell from 190 to 4.

But the readers saw "jagged serrated pocket tops", "frayed strap edges" and "lumpy fabric", and I saw a new lump on the q34 thigh outline. The build and scripts stay in `tmp/opus_j5/pockets/` (POCKETS.md) as a starting point. The next attempt should keep aj12's edge texture and webbing and change only the bulge.

## Head gate

- **Pixels:** the nine head shots of oj_core, rendered in the same session as aj12, show **0 changed pixels** in every shot. (Between sessions the renderer has up to 1 level of GPU noise, so comparisons are always same-session.)
- **Canonical scorer: 39/39** ([scores](tmp/opus_j5/audit/proof/oj_core/scores.json)).
- **Masked scorer:** not run separately. The head pixels are identical, so the masked score is aj12's.
- **Protected meshes:** Body, Eyes, Hair, Lash, Teeth, Tongue and NeckTop are byte-identical. The head mesh "Body" has 3,012 hidden finger vertices that no triangle draws, and they were left untouched.

## Hair-tip white fringe (separate job): cause found, no hair fix possible

- **What the fringe is:** the jacket's brightest band, the upper back below the collar (240–248 sRGB), showing between sparse 1–3 px hair "teeth" where J1b/J1c fade the cut tips to zero alpha.
- **What it is not:** an alpha, edge or material fault in the hair. Every near-white pixel in the hair render is also near-white with the hair removed (2,713,506 of 2,713,507 in the back view). The hair shader reads only the texture's alpha over a dark base colour.
- **Why it shows:** nothing casts a visible shadow on the jacket in this viewer and look (0 shadow pixels even with a side key light).

Fixing it without changing hair shape means changing something else. **For Jade:**
1. Bake a soft 10–20 % darkening into the jacket under the hair line.
2. Find out why the viewer draws no cast shadows. This changes every render, including the head scorer.
3. Give the cut tips a longer or softer fade. That changes the J1 shape, which waits on Jade.

Evidence: [HAIRFIX.md](tmp/opus_j5/hairfix/HAIRFIX.md) · [hair vs bare jacket](tmp/opus_j5/hairfix/evidence_hair_vs_bare.png)

## Not done or untested

- **Shoe placement:** the sole pair still sits about 22 px forward of the drawing in profile. That is foot placement, not shoe shape, and the shoe subagent found the dark outsole is not actually thinner than the drawing's.
- **Right wrist:** still 9 px out in front. Not attempted.
- **Collar and twist flags:** the arms-forward collar flags and the 6 waist flags in the twist were not attempted. ROM is unchanged, because no garment mesh in oj_core changed. The cuff tag only moves skin inward.
- **Bare GLB:** the hand tag was not applied to the bare body (aj_r2_bare).
- **No whole-figure blind round** was run on the combined oj_core.

## Reproduce

From `work/jade_r15/tmp/opus_j5`:
- Build: `./combine.sh build/aj12.glb build/oj_core.glb "hand cuff patch shoes"`
- Patch texture: `PATCH_ROT=1 TAG=r2 PATCH_K=1.15 PATCH_TURN=.70 PATCH_GATE=-.2 ../../.venv/bin/python oj_patch_tex.py`, saved as `tex_oj/jacket_patch_r2.png`
- Renders: `./run ./render build/X.glb audit/body4.json OUT`
- Sheet: `comparison.py oj_core aj12`
- Measurement scripts: `handgap.py`, `patchmask.py`, `shoes/measure_shoes.py`
- Reader cards: `cards.py`
