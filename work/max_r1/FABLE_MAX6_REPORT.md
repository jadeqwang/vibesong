# Max turnaround, round 6 (Fable, tags fm6x) · 9 December 2026

**Nothing changes: om42a standing and am60 playing stay.** The one build of this round, fm60 / fm60g, drew its blind comparison 11–11 with 2 ties. The rule was "keep only if it wins", so it is not kept and there is no new sheet. It is the first sleeve trial that did not lose, and it hits the drawn cap widths, but the readers split by view.

[Diagnosis](tmp/fable_max6/DIAGNOSIS.md) · [Standing trial GLB](tmp/fable_max6/build/fm60.glb) · [Guitar trial GLB](tmp/fable_max6/build/fm60g.glb) · [Blind plates](tmp/fable_max6/blind/fm60) · [Work log](tmp/fable_max6/LOG.md)

## Diagnosis

The judge's hypothesis is right about the drawing and only half right about the model.

- **Drawing.** Two panels, each with straight stripes on its own grain, no phase continuity. The seam starts at the shoulder corner and runs into the armpit crease. In profile it is an arch over the arm.
- **Model (om42a).** The sleeve already is its own chart with a stripe break at the armhole. What is wrong is where the armhole sits: its top is 4 cm inboard of the shoulder corner, so the whole shoulder dome is sleeve. That makes the sleeve stripes fan to a pole at the cap top and stops the body stripes short of the shoulder. In profile the armhole reads as a raglan line from the front underarm to the collar.
- **Why rounds 3–5 read as hooks and flaps.**
  - The new seam was built as an offset from the old armhole that had to rejoin it above the armpit: that is the kink and the pointed flap.
  - The strip of new body fabric was a Poisson field tied to measured phase along the old armhole. The body texture has no single straight grain there (the back panel even has stripe forks), so the field had to bend: hooks and doubling.
  - The old armhole's split normals and paint were left inside the new body fabric and read as a second seam.

## What fm60 does

Texture and normals only, no vertex moves ([planeseam.py](tmp/fable_max6/planeseam.py)).

- **Seam = a plane** per side in the posed standing space, through the model's armpit and two points on the front and back of the shoulder. It runs straight from the shoulder corner into the armpit and meets the old armhole only there.
- **Body bank:** one linear stripe phase per side and body part (front, back, yoke), fitted to the measured body phase next to the old armhole. Front and back gradients are horizontal, so the stripes are vertical planes and straight by construction. The fit is circular, so stripe forks cannot corrupt it.
- **Sleeve bank:** existing sleeve fabric kept. The fan's pole is in the part that became body.
- Old painted armhole erased, normals averaged across it on 64 vertex pairs, new seam drawn as a thin line.
- **fm60g** is am60 with the same atlas and the same normal averaging ([port_guitar.py](tmp/fable_max6/port_guitar.py)). The two shirts share vertices and UVs. Positions are byte-identical to am60.

## Numbers

Registered drawing pixels, cap width at row 290.

| Cap width | Drawing | om42a / am60 | fm60 / fm60g |
|---|---:|---:|---:|
| Standing front, left / right | 26 / 26 | 46 / 47 | 27 / 26 |
| Standing three-quarter, left / right | 13 / 48 | 20 / 67 | 10 / 40 |
| Standing profile | 74 | 93 | 74 |
| Standing back, left / right | 31 / 32 | 35 / 38 | 31 / 34 |
| Playing front, picking side | 34 | 61 (64) | (44) |
| Playing three-quarter, picking side | 41 | 72 (74) | (52) |

Playing values in brackets come from my mask-render measurement, which reads 2–3 px wider than Astra's panel raster on am60 (64 / 74 against 61 / 72).

- **Spans:** all eight standing spans at rows 282 / 300 are identical to om42a (front 227 / 237, three-quarter 207 / 214, profile 111 / 118, back 225 / 236).
- **Head gates:** fm60 and fm60g each 39/39 unmasked and 39/39 masked, 0 pixels changed above either collar line in all 13 canonical views. fm60g also has 0 pixels changed above the collar in all seven playing views against am60.
- **Guitar garment check:** identical to am60: 0 intersecting shirt/strap triangle pairs, collar to strap 10.54 mm, cuff spans 65.27 mm. The hold is untouched.

## Blind result: 11–11, 2 ties

Two fresh readers, sides swapped between them, drawing in the middle, 12 comparisons each (six figure-scale, six shoulder close-ups) plus two controls.

| View | Reader 1 | Reader 2 |
|---|---|---|
| Front figure | before | new |
| Front close-up | before | before |
| Three-quarter figure | new | before |
| Three-quarter close-up | new | new |
| Profile figure | new | before |
| Profile close-up | before | new |
| Back figure | before | new |
| Back close-up | new | before |
| Guitar front figure | tie | tie |
| Guitar front close-up | before | new |
| Guitar three-quarter figure | before | before |
| Guitar three-quarter close-up | new | new |
| **Total new – before – tie** | 5 – 6 – 1 | 6 – 5 – 1 |

- **Controls:** each reader tied one control and picked a side on the other, at confidence 1 and 2. That second control pair has the same content but was not pixel-identical: the plate was saved as JPEG and the two panels differ by compression noise (max 20 levels). So one control per reader failed, and the low-confidence figure-scale votes carry little weight.
- **Where it won:** both three-quarter close-ups (standing and guitar). Readers called the old seam "a heavy dark line with a kink like an overlapping flap" and the new one cleaner.
- **Where it lost:** the front close-up, with both readers. They read the new seam as "a strong diagonal from a pointed shoulder tip" where the drawn seam is closer to vertical, and the shoulders as squarer.
- Other complaints about the new build: wavy body stripes beside the seam on the picking shoulder, and a faint doubled line at the top of the cap.

## What I learned, and what to do with the sleeve

- The plane does what it was meant to: no kink, no flap, no hooked stripes in any reader's notes on the standing views, and the cap widths land on the drawing in all four views.
- The cap-width number is not what the eye judges. To reach 26 px with a seam that still ends in the model's armpit, the seam has to lean 28° (the old one leans 13.5°). The drawn seam looks steeper than that because the drawn armpit sits further out and lower than the model's. The seam angle cannot be fixed in the texture.
- Putting body stripes on the shoulder dome also exposes how round the dome is. The drawn shoulder is a straight slope with a corner.
- So the remaining gap is the **shape** of the shoulder and armpit: dome roundness and where the arm leaves the torso. That is a geometry change with the spans locked, and it moves the silhouette Jade has already accepted.

**Recommendation: leave the sleeve for Jade's eye.** No further automatic sleeve rounds. If she wants to look, the plates in `blind/fm60/r1` show om42a and fm60 on either side of the drawing; the three-quarter and profile close-ups are fm60's best case and the front close-up its worst. If she prefers fm60, it can be released as is (gates and garment checks already pass). If she wants the drawn seam angle, the next step is a shoulder and armpit reshape, not another seam move.

## Not done / untested

- No second variant. The option I had in reserve (repainting the sleeve bank with stripes exactly parallel to the arm) would not address the front-seam objection, so I stopped at one judged build.
- No sheet, because no tag won.
- fm60g uses the standing-pose stripe solve. On the raised picking arm the strip's stripes tilt with the arm; a reader noticed the waviness.
- Before the judged build I tuned the plane position twice on measurements (fm60a, fm60b); neither was judged.
- Not touched: guitar eyeliner, hair, ear, face, eyes, collar leaves, picking-hand length.
