# Max sleeve cap / armhole: diagnosis (Fable, round 6)

Written before building. Numbers are posed standing metres (x lateral, y up, z front) or registered drawing pixels.

## What the drawing does

- **Front.** Body stripes are vertical and evenly spaced right out to the shoulder. The seam starts at the silhouette corner of the shoulder and runs in a nearly straight line, about 28° off vertical, down and inward into the armpit crease, where it ends. Sleeve stripes run parallel to the sleeve's outer edge and are simply cut off by the seam. Cap width 26 px at row 290.
- **Three-quarter.** Same seam, seen as a gentle arc from the shoulder corner into the armpit. Body stripes stay straight up to it. Sleeve stripes are parallel to the arm. No fold or flap at the armpit.
- **Profile.** The seam is an arch over the arm: top at the shoulder roof, front leg dropping almost vertically down the front of the arm. Sleeve stripes inside the arch are vertical and are cut by the arch. Above the arch there is body/yoke fabric with its own stripe direction. Arch width 74 px.
- **Back.** Yoke with horizontal stripes, vertical stripes below it. The armhole seam drops from the shoulder corner into the armpit. Sleeve stripes follow the arm. Caps 31/32 px.
- **Guitar drawing.** Same shirt: on the picking shoulder the body stripes reach the shoulder corner and the sleeve stripes follow the raised upper arm.

So the judge's hypothesis is right about the drawing: two panels, each with straight stripes on its own grain, no phase continuity, a clean seam at the shoulder point.

## What the model does (om42a)

- The sleeve **already is** a separate chart with its own stripes, discontinuous at the armhole. That part of the hypothesis is not what is missing.
- The armhole ring is nearly planar (normal 0.97, −0.22, 0.07) but sits inboard: top at x = 0.161, y = 1.307, which is 4 cm inside the shoulder corner (x ≈ 0.195–0.20, y ≈ 1.28). It is only 13.5° off vertical. In profile it reads like a raglan line running from the front underarm up to the collar (93 px wide).
- Because the whole shoulder dome is on the sleeve side, the sleeve stripes converge to a pole at the cap top (the fan), and the body stripes stop 4 cm short of the shoulder.
- The surface itself is mostly a smooth convex turn at the armhole. The dark "gully" is mainly the painted seam line plus split normals between the two mesh components, with a real ~1 cm fold only near the armpit.
- Registration check: row 290 is y ≈ 1.22. The drawn 26 px puts the seam at x ≈ 0.163 there. The shoulder corner (0.195, 1.28), that point, and the model's armpit (0.12, 1.14) are **collinear in the front view** (slope 0.53). So one plane through the shoulder corner and the armpit reproduces the drawn front seam and the drawn cap width.

## Why the earlier trials read as hooks, chevrons and flaps

1. **Seam built as an offset from the old armhole** (D(θ) going to zero at the underarm; Astra's ring cut sharing the old underarm arc and tangent). The new curve has to peel away from the old one and rejoin it, so it carries an S-bend or a corner a few centimetres above the armpit. That is the "kink", "jagged step" and "pointed flap". Nearest-sample distance tests also stair-step.
2. **Body fabric in the new strip solved as a Poisson field** anchored to measured phase along the old armhole (and, in am61, on the far bank as well). The body texture was painted to wrap the chest, so its measured phase along the armhole is not one straight grain. A field that honours every anchor has to bend: hooked and doubled stripes. am62 dropped the far anchor (residual 0.27 → 0.03 cycles) and the doubling went, but the strip still followed per-sample local gradients over a dome.
3. **Old armhole left visible**: split normals and leftover paint at the old line, sitting inside what is now body fabric, read as a second seam (the "flap", "doubled").
4. The geometric re-cuts added triangle-level direction changes (3–4° at the join) for no visual gain: the cut edge is not what the eye reads, the stripe field and the painted line are.

## Construction for fm60

One idea: **the seam is a plane, and each bank has one straight grain.** No offsets, no Poisson, no vertex moves.

1. **Seam = plane ∩ shirt surface** in posed standing space, per side, through the shoulder corner T and the armpit point U of the model, with the remaining twist taken from the old ring's plane. Sleeve-component texels on the inboard side of the plane become body fabric. Body-component texels never change side. The new seam therefore runs straight from the shoulder corner into the armpit and meets the old ring only at the armpit itself, where the arm/body crease hides the junction, as in the drawing. Tune T so the masked cap widths land on the drawing (target front ≈ 26–30).
2. **Body bank.** For each side and each body part (front panel, back panel, yoke): one linear phase φ = g·X + b fitted to the measured body phase within a few centimetres of the old armhole, with g horizontal for front and back (vertical stripes in every view) and free for the yoke. The strip is painted from that single linear function, so stripes are straight lines by construction. Body texels within ~2.5 cm of the old armhole are blended from measured to fitted phase so there is no jog at the old line. Front/back and yoke boundaries are straight continuations of the existing shoulder and yoke seams.
3. **Sleeve bank.** fm60 keeps the existing sleeve fabric outboard of the plane: the pole of the fan lies in the part that becomes body. If the remaining sleeve stripes still visibly converge, variant fm61 repaints the sleeve bank down to a ring below the armpit as ψ(θ) about the arm axis (stripes exactly parallel to the arm, continuous with the lower sleeve).
4. **Old line removed, new line drawn.** Old painted armhole erased on both banks, normals averaged across the old ring wherever it is no longer the seam, atlas padding widened there. New seam drawn as a thin (≈1.5 mm) soft dark line along the plane, fading into the armpit.
5. **Cap flattening: none in the first build.** The surface is smooth and the spans are locked. With zero vertex moves the spans, head gates, hold and garment clearances are unchanged by construction; they are still re-measured.

Known risk: on the 45°-facing front of the shoulder, straight vertical-plane stripes look right from the front but wider in the profile. And in the guitar pose the strip rides the raised upper arm, so its stripes tilt with the arm at the picking shoulder.
