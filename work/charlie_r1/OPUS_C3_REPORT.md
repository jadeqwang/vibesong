# Charlie — Opus C3 turn after Astra ac18

**Result.** Three changes beat ac18 in blind reading and are kept:

- **Body build oc01** has two changes: lighter outsoles and tee shoulders settled onto the body.
- **Head-tag build oc02** adds a lower rear cap on top of oc01, with the hair tucked under it. It is a separate tag and changes no face pixels.

Two other ideas were measured, judged and dropped. Every gate passes.

[Sheet (drawing and oc02; outlines show ac18, then oc02)](tmp/opus_c3/oc_jade_sheet.jpg) · [oc01.glb](tmp/opus_c3/build/oc01.glb) · [oc02.glb](tmp/opus_c3/build/oc02.glb) · bare: `build/oc0{1,2}_bare.glb`, byte-identical to ac18_bare · [Build recipe](tmp/opus_c3/oc_build.sh) · [Log](tmp/opus_c3/LOG.md)

## What changed (separable tags, each judged against ac18)

| Tag | What | Measure: drawing / ac18 / new | Blind |
|---|---|---|---|
| **sole** (kept) | Texture only. The sole and welt atlas strips (bands 3–5 of the right half of XCC_Boots) are lifted toward the drawing's lighter grey-brown outsole (×1.43/1.31/1.23 BGR). The welt-top strip is lifted only ×1.08 so it does not become a pale line. | Dark-sole fraction, front .178 / .219 / .191; 3/4 .135 / .166 / .132; profile .108 / .142 / .089; **back .072 / .350 / .083**. Boot IoU and area are unchanged. | **8/8** |
| **shoulder** (kept) | The tee floated 1.5–2.5 cm above the shoulder tops (bind space, x = .10–.18 m), which gave the "square pad" look. The yoke is lowered to about 5 mm clearance, with Laplacian-smoothed displacement. The collar zone (\|x\| < 8.5 cm) is untouched. | Shoulder-top row at ±75 px from centre: front 249/247 / 239/239 / 243/243; back 250/249 / 239/240 / 243/244. Span at row 268: front 197 / 201 / 200; 3/4 173 / 174 / 172; back 192 / 199 / 197. In 3/4 the right edge moves 1–3 px further from the drawing (+75 px: 254 / 260 / 263). | **4/6** (the reader who passed the control: 3/3) |
| **cap** (head tag, kept as oc02) | Only the cap's rear band (bind z < −3 cm) droops, by up to 2 cm. The brim, sides and crown top stay fixed. Hair inside the new shell footprint at the rear (\|azimuth\| > 110°) is pulled under the shell. | Lowest rear cap row: profile 146 / 132 / 140; back 144 / 128 / 141. Cap area at back 6,805 / 5,725 / 6,782. Hair area at back 5,535 / 7,524 / 6,606; in profile 3,711 / 5,465 / 5,140. Cap top row unchanged (65 / 72). | Round 2: **4 wins, 0 losses, 2 "same"** (3/4) |
| lumbar (dropped) | Pulled the tee's lower back toward the body. Profile back edge at row 440 measured 176 / 188 / 179. | — | Tie twice (R1 2/4; R2 1 win, 1 loss, 2 same). Readers saw a leftover flare at the hem, which is still held out over the seat. |
| cap d2, 3 cm (replaced by d1) | The same droop with 3 cm. | Back rear row 146 overshot the cap area (7,287 vs 6,805). | R1 3/6, back 0/2. |

I also checked and dropped these:

- **Hem lift** ([oc_hem.py](tmp/opus_c3/scripts/oc_hem.py)): the 3/4 hem only moved 508 → 502–504 at the cost of the front centre (501 → 499).
- **Heel widening**: it lowered front and back boot IoU and inflated the area.
- **Chest band in the tee albedo**: the drawing has the same under-chest shadow, at row 340 L 24.6 vs the model's 26.5.
- **Denim blotches**: their low-frequency statistics match the drawing.

## Gates

- **Canonical head scorer.**
  - oc01: 39/39 unmasked and 39/39 masked.
  - oc02: 39/39 unmasked and 39/39 masked.
  - [oc01 scores](tmp/opus_c3/oc01_scores.log) · [oc02 scores](tmp/opus_c3/oc02_scores.log)
- **oc01 (body) pixel proof.**
  - 0 px changed above the collar in all 13 portraits vs ac18, with the same collar rows (697–757).
  - Against the official bare it gives the same 177 total as ac18.
  - [Pixel log](tmp/opus_c3/oc01_pixel.log)
- **oc02 (head tag) face proof** ([log](tmp/opus_c3/oc02_faceproof.log) · [image](tmp/opus_c3/view/oc02_faceproof.jpg)).
  - 154,972 px changed above the collar, all on the cap and hair.
  - **0 px** inside the face mask, in every portrait. The face mask is the filled skin region of either render, so it includes eyes, brows, nose, mouth and ears.
  - Front portraits change 336–480 px each, which are hair specks at the temples. Profiles change about 57–63k px each (cap rear).
  - The scorer's head-region overlap rises in 4 of 5 views: q34_l .937 → .943, q34_r .940 → .947, profile_l .892 → .897, high .886 → .888. Profile_r falls .909 → .907.
- **Jolt shirt rays, oc01 vs ac18.**
  - Identical in 5 of 8 poses.
  - arms_down 244 → 243, reach_fwd 202 → 200, arms_up45 172 → 174 (of 2,071 rays).
  - Legs are identical in all poses.
- **ROM visible proxy pixels.**
  - reach_fwd 43, the same as ac18 (largest patch 16 px).
  - arms_up45 is 1 px (ac18 had 0); all other poses are 0.
  - [ROM sheet](tmp/opus_c3/view/oc01_rom.jpg)

## Blind judging

Readers were fresh subagents shown A | drawing | B region crops. Sides were reversed between the two readers, and each packet held one identical-pair control.

- **Round 1** ([key](tmp/opus_c3/blind/key.json), [results](tmp/opus_c3/blind/results.json)): reader 1 passed the control. Reader 2 **failed** it, choosing B on identical images; it chose B in 12 of 13 items, so its votes are weak.
- **Round 2** ([key](tmp/opus_c3/blind2/key.json), [results](tmp/opus_c3/blind2/results.json)): both new readers passed their controls.

## Not done or still open

- **3/4 tee hem** is still 6 px low (508 vs 502).
- **reach_fwd sleeve proxy** is unchanged at 43 px. I did not attempt it.
- **Front sole shape** (square slab) and the **back heel step** are unchanged. Only their colour improved.
- **Profile tee overhang**:
  - The back edge is still about 11 px past the drawing at the lower back.
  - The jeans seat sits about 8 px back, and the jeans are tight to the body.
  - Fixing this needs a body or pose change, not a garment change.
- **Back curls** still read darker than drawn: hair L* 7.7 vs 11.3. I did not change the hair colour.
- I did not run the guitar-pose render separately; it is covered only by the Jolt and ROM pose set.

## Tooling (reusable)

- [`rend_oc.sh`](tmp/opus_c3/rend_oc.sh) is a private Godot copy behind `gpu_yield` with a `no_focus` check. It reproduces r_ac18 pixel-exactly.
- Scripts in [`scripts/`](tmp/opus_c3/scripts/):
  - per-tag edits: `oc_lumbar`, `oc_shoulder`, `oc_sole`, `oc_cap2`, `oc_heel`, `oc_hem`;
  - measures: `oc_eval` (Astra's metrics), `oc_headmeas` (cap/hair colour classifier, validated against the drawing's segmentation, hair IoU 0.90–0.96), `oc_teemeas`, `oc_denimmeas`;
  - `oc_blind` (packets), `oc_faceproof`, `oc_sheet`.
- The gate runner is [`oc_final.sh`](tmp/opus_c3/oc_final.sh).
