# Opus · 3D bun c

**Build:** `build/oj_core_j1c_bun3d_c.glb` (sha256 b68c5146…ae778). Sheet + PNGs: `assets/concepts/jade_turn_r2_bun/3d_c/`. Look: bun b's `out/look_b.json`, unchanged. Rebuild: `trial/kp_kc9.txt` (knot.py on `trial/base_w4.npz`) + `out/pens_kc9.json`, then `final_c.sh trial/kc9.npz out/pens_kc9.json`. No fal/Codex spend ($0).

**Bottom line:** c improves the pencils (v5 thickness, X through the knot, tips exit below it) and the back and 3/4 reads. Blind readers preferred **c in back, q34_l, q34_r (6 votes)** and **b in front, high_front, profile_l, profile_r (8 votes)**. They called c's knot a neat "braided/rope coil", which reads as a "stacked column" in profile, where the painting shows a messy bun. **b remains the better build for front and profile views.**

## What changed (vs b)
- **Pencils:** library pencils with the cross-section widened 1.4× (radius 5 → 7 mm, hex, ferrule, eraser and sharpened tip kept; length unchanged at 24.2 cm). Each line is fitted from a cap near the cap triangulated from the painted caps (front/back/profile_l) through the knot core. Constraints: ≥85% of the in-knot shaft hidden by the knot from the back camera, axis-to-skull ≥ r+6 mm, tip exits 8–45 mm, ≥70 mm in hair, axes ≥ 2r+2 mm apart (`fit_c2.py`).
- **Knot:** the old Hunyuan bun is removed, including 733 junction faces (10 cm triangles from crown to bun that b's fan came from). The new knot is a procedural two-ply twisted rope coiled ~2.3 turns into a dome, with a hair core filling the coil. It is seated on the skull by an anchor ray at 46° elevation, base cupped to the head and resting 4 mm off a 15 mm hair under-shell. The under-shell closes the hole the old bun left. Posterior scalp cards are clamped to 18 mm, with normals recomputed (`knot.py`).
- **Locks:** side-lock depth squeezed to 75% around its per-height median; frontal width unchanged.
- **Nape:** centre-back cards cut below y 1.39 m. The dark streak on the neck is painted in the Body skin texture (also visible in bun a), so the nape cards must keep covering it. The skin was not touched.

## Table (v5 / a / b / c)
Silhouette = protrusion area outside the dilated skull, H² (measure.py rules, `qm.py`); centroid height above chin, H.

| View | Area v5 / a / b / c | Centroid H v5 / b / c | Lock coverage v5 / a / b / c | Blind (2 readers) |
|---|---|---|---|---|
| front | .048 / .004 / .049 / .050 | 1.063 / 1.035 / 1.029 | .171 / .104 / .152 / .158 | b b |
| high_front | .161 / .017 / .046 / .050 | .905 / .910 / .909 | .157 / .091 / .135 / .143 | b b |
| q34_l | .134 / .025 / .053 / .053 (cx 801 / 587 / 591) | .787 / 1.010 / 1.011 | .158 / .112 / .149 / .148 | c c |
| q34_r | .135 / .027 / .062 / .066 (cx 212 / 457 / 422) | .754 / 1.044 / 1.016 | .168 / .127 / .164 / .160 | c c |
| profile_l | .094 / .151 / .097 / .102 | .723 / .913 / .882 | .136 / .133 / .162 / .150 | b b |
| profile_r | .090 / .137 / .091 / .092 | .691 / .871 / .838 | .122 / .132 / .144 / .148 | b b |
| back | knot read (v5 round twisted knot) | .987 / 1.023 / 1.017 | – | c c |
| control (identical pair) | | | | SAME SAME |

**Pencil shaft width, px (yellow run, p75; v5 / b / c), pink | blue:** front 32/22.5/32 | 31.5/22.5/31.4; high_front 29/18/25.5 | 29.5/19/27; q34_l 28.6/23.5/32 | 28.5/23.5/32.9; q34_r 28/25/34 | 24/16/22.5; profile_l 34.6/22/32.3 | 33.3/23/32.5; profile_r 30/23.5/33.5 | 38.8/23.5/10 (blue mostly behind the knot); back 33/23/31.5 | 32/23/32.5.

**Cap position error vs painted cap, px (b → c), pink | blue:** front 73→36 | 58→22; profile_l 64→14 | 53→28; back ~94→36 | ~90→32; high_front 60→98 | 82→97 (worse); q34/profile_r 90–240 (painted 3/4 turn and the mirrored profile_r X are not reachable with these cameras, same as a/b).
**Cap rise above hair top, H (v5 / c), pink | blue:** front −.034/.031 | −.034/−.012; back .076/.030 | .081/.003; profile_l .099/.006 | .099/.013. In c the caps sit lower, near the knot top; v5's front value is negative because of painted flyaways.
**Angles (v5 / c):** front 42.9/48.1, −43.4/−48.4; back −47.1/−48.6, 46.0/47.8; profile_l 16.5/14.6, −24.6/−21.7 (X opening 41.1 → 36.3°).
**Entry/exit:** back view: both shafts enter the knot's upper rim, cross inside it (axes 22–29 mm from the knot centre, crossing hidden), and the tips exit below the knot, pink 40.8 mm and blue 13.9 mm out of the hair, like v5. Profile_l: caps above the knot, tips exit low-back.

## Gates
- Canonical head scorer: **31/39 unmasked** (b 30/39, a 32/39). Same failure kinds as b: front LPIPS .101 + skin ΔE 2.24; q34_l contour 1.03 / LPIPS .167 / ΔE 4.30; q34_r landmark 1.71 / LPIPS .159 / ΔE 5.34. **Masked 39/39.**
- **Item 5 answer:** the unmasked drops are hair/pencils over the scorer's fixed face mask, not a face change. The material-tag pixel audit (`pixel_proof_c.py`, vs b) finds **0 changed px outside hair/pencils** in all 7 v5 views, all 9 canonical views and both rear 3/4 views. The same holds vs the pin. Eye-zone sample masks: **0 px** changed vs b and vs pin (front, q34_l, q34_r).
- Rapier (convex hulls, placed pose): pencil–head +19.54 mm pink / +10.08 mm blue (no contact); pink–blue +3.33 mm (no overlap); pencil–hair −7.4 / −7.3 mm with 42k/73k contact points (both embedded). Friction/animation not simulated.

## Honest failures / untested
- Blind: b wins front, high_front and both profiles. The procedural rope knot is too neat/ropey; v5 is a messy bun with loose loops and flyaways. In profile it reads as a stacked column on top of the head, and from the front c's mound is flatter/wider.
- v5 is self-inconsistent: its back/profile knot centre is ~4 cm lower than any seated knot that still shows above the crown in front. c keeps the front mound, so the profile centroid improves only .913 → .882 (v5 .723).
- 3/4 area/centroid barely moved (cx 587 → 591 l). The painted 3/4 bun is a turn cheat.
- profile_r lock coverage got slightly worse (.144 → .148; v5 .122); profile_l improved (.162 → .150). Hooked lock tips and taper were not addressed.
- Pencil X opening in profile_l dropped 41 → 36°; front angles 48° vs 43° painted; caps sit lower above the hair than painted.

## Suggested next step (bun d)
Keep c's pencils (shaft width, through-knot fit, `fit_c2.py`) and its seating/under-shell/junction fix. Replace the neat rope with a messy knot: either (a) b's Hunyuan bun surface re-seated at c's knot position, or (b) a Hunyuan3D regeneration of the bun alone, guided by c's knot as the 3D target, plus loose loops and flyaway cards over the coil. Judge profile and front first.
