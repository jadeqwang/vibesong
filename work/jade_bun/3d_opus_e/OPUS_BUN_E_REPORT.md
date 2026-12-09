# Opus · 3D bun e

**The bun is now a round ball in every view. Readers judged it the best of the four builds only from the back, and then only narrowly.** e beat d in front, back and left profile (both readers each time), and beat b from the back and in right three-quarter. In both profiles both readers still chose b and c over e: they called e's ball "detached, far back", even though its position (protrusion x within 8 px of v5) and its centroid height are closer to the painting than any earlier build. Against c, e won only the front (3–11 overall).

[Sheet (aj6 jacket)](../../../assets/concepts/jade_turn_r2_bun/3d_e/sheet.jpg) · [Bun + aj6 GLB](build/oj_core_j1c_bun3d_e_aj6.glb) · [Bun-only GLB](build/oj_core_j1c_bun3d_e.glb) · [LOG](LOG.md)

## What changed (vs d)
- **Ball bun (`ball.py`), no generation spend ($0).** d's seated Hunyuan strand surface (26,774 verts) is remapped radially onto a target ellipsoid (centre y 1.582 m, z −0.118 m, radii 64 / 66 / 48 mm x/y/z), with ±5 % low-frequency lumps. Each strand keeps its depth below d's local outer envelope, so the folds and relief survive, and flow/normals are carried through the map's Jacobian. A closed ellipsoid core, inset 4 mm, fills it (watertight). Six wrap loops swirl round the back-facing pole for the twisted-knot read, and five loose crown loops arch off the top so a messy tuft peeks over the crown from the front. Compared with d, the knot moved ~2 cm down and ~3.5 cm back, and its top dropped from 1.686 m to ~1.66 m.
- **Kept from d, unchanged:** the scalp hair, front hairline, locks and taper, under-shell, nape trim, junction fix and hair material. The only mesh changes from d are in JadeBunHair and the JadePencils positions/normals (`out/mesh_check.json`).
- **Pencils:** c's 1.4× library pencils, refitted to the new knot with `fit_c2.py` under the same constraints. The crossing is hidden inside the closed core, the tips exit below the knot from the back, rear occlusion is 7/7 for both pencils, and the surface gap is 2.9 mm. Pink tip out 42.2 mm, blue 8.5 mm. Knot spans: pink 129 mm, blue 120 mm.

## Table: v5 / b / c / d / e
Protrusion area (H²) and centroid (H above chin) follow measure.py's rules. The back row is the bun width in px: v5 is read by eye, and d/e are the 2–98 % extent of the visible knot.

| View | Area v5 / b / c / d / **e** | Centroid v5 / b / c / d / **e** |
|---|---|---|
| Front | .048 / .049 / .050 / .048 / **.030** | 1.063 / 1.035 / 1.029 / 1.056 / **1.040** |
| High front | .161 / .046 / .050 / .044 / **.039** | .905 / .910 / .909 / .926 / **.920** |
| Q34 L | .134 / .053 / .053 / .062 / **.051** | .787 / 1.010 / 1.011 / .996 / **.976** |
| Q34 R | .135 / .062 / .066 / .050 / **.052** | .754 / 1.044 / 1.016 / 1.073 / **1.017** |
| Profile L | .094 / .097 / .102 / .102 / **.128** | .723 / .913 / .882 / .837 / **.810** |
| Profile R | .090 / .091 / .092 / .089 / **.116** | .691 / .871 / .838 / .797 / **.769** |
| Profile protrusion x (L / R px) | 853 / 245 v5; d 775 / 321; **e 845 / 248** | |
| Back knot x-extent, px | v5 ~400–690 (eye) / d 346–691 / **e 375–653**, y **230–562** | |

e has the lowest profile centroids of any build so far (d→e: −.027 / −.028 H), but they are still .087 / .078 H above v5. Profile area is now **too large** (+.034 / +.026 H²), and the front mound **dropped to .030** (d .048). That is the expected trade: v5 shows the bun higher from the front than its profiles and back allow (c noted this). Shaft widths: front 31.5 / 31.5 px (v5 32 / 31.5). Profile-right still has the pencil colours in the reverse order to the painting, as in c/d.

## Blind readers (2 fresh Sonnet readers, side-swapped, painting in the middle; 24 rows each)

| View | e vs b | e vs c | e vs d |
|---|---|---|---|
| Front | b / e | e / e | e / e |
| High front | b / e | c / c | d / d |
| Q34 L | b / b | c / c | e / d |
| Q34 R | e / e | c / e | d / d |
| Profile L | b / b | c / c | e / e |
| Profile R | b / b | c / c | d / d |
| Back | e / e | c / c | e / e |
| **Total** | **6 e, 8 b** | **3 e, 11 c** | **7 e, 7 d** |

**Controls: weak.** Both readers answered SAME on the c–c pair, but on the b–b and d–d pairs both picked a side (2/6 caught). Treat single-view splits as noise. Readers' reasons: e wins with a "round twisted/swirled knot" (back) and "loose wisps on top" (front). e loses the profiles because its ball looks "detached, far back, small" next to b's and c's bigger masses that sit on the head. [Key](out/judges/key.json) · [Tally](out/judges/tally.json)

## Gates
- **Material-tag pixel audit (vs d and vs the pin): 0 changed px outside hair/pencils** in all 7 sheet views, 9 canonical views and both rear 3/4 views (`out/pixels_e.json`). **Eye zones: 0 px** (front, q34_l, q34_r; `out/eyes_e.json`).
- **Head scorer:** masked **39/39**; unmasked **32/39**, the same seven cells as d (front LPIPS .099 + skin ΔE 2.16; q34_l LPIPS .151 + ΔE 3.95; q34_r landmark 1.61 % + LPIPS .145 + ΔE 5.13). All seven are hair/pencils over the scorer's fixed face mask. The aj6 build also scores 32/39 and 39/39.
- **Jacket (aj60 + aj61 via J6 combine.sh):** only JadeJacket2 and its texture change. **0 px above the collar** in 9 canonical and 9 sheet cameras, and 0 hair/pencil pixels changed.
- **Rapier (placed pose):** pencil–head clearance +48.4 mm pink / +8.6 mm blue. Pencil–pencil +2.9 mm. Pencil–hair −7.4 / −7.8 mm (embedded in the knot, as intended). Friction and animation are untested.
- SHA-256: bun `c8916015…2da3`, bun+aj6 `015d9eff…e826`.

## Failures / untested
- Profiles: the round ball is closer to v5 by the numbers but loses to b and c with the readers. It reads as a small separate ball on a long neck, and the painted bun is a large mass that merges into the gathered hair below it. A next pass should fill the lower outer return (hair gathered from the nape up into the bottom of the ball). That would lower the centroid further and reduce the "detached" read, at the cost of more profile area.
- The front mound is down to .030 H² (d .048); front still won over b (1–1), c and d.
- In profile the pencil caps sit just above the ball (v5 caps rise ~.10 H). High-front cap error is about 90 px, as in c/d.
- The controls were weak (2/6), so these votes are low-power.

**Recommendation: for the back and the round-ball shape, have Jade look at e. For front and profiles, d (front) and b (profiles) are still the references; no single build wins every view yet.**
