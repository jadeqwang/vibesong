# 3D bun g · Opus (polish pass on f)

**Recommendation for Jade: keep f.** g fixes the crown spike, the crown-to-ball dip and the blotchy profile surface, but fresh blind readers still preferred f (2–8 with 4 ties on the seven painted views). Their reason: in the front and three-quarter views, f's taller, messier top reads more like a bun above the crown.

[Sheet](../../../assets/concepts/jade_turn_r2_bun/3d_g/sheet.jpg) · [GLB with aj60 + aj61](build/oj_core_j1c_bun3d_g_aj6.glb) · [Log](LOG.md) · [Sculpt](sculpt_g.py) · params `out/params_g.txt`

## What changed (hair only; f's knot, pencils and attachment kept)
1. **Spike removed.** The spike was one strand loop of d's upper fold, reaching y = 1.681 m. That loop (1,530 vertices) is deleted. The rest of the fold is widened by up to 45% at the top (fuller front crest, d's reason) and topped at 1.672 m.
2. **Dip filled.** A smooth sagittal dome envelope (PCHIP) soft-clamps the crown hair and side cards (tanh, w = 2 cm). Eleven thick swept locks run from the crown over the envelope and tuck into the knot's front-top, so the profile outline is one curve with a gentle saddle under the pencil crossing (as in v5).
3. **Blotches removed.** These had a texture cause, not a geometry one. The left half (u < .5) of `JadeBunHairStreak` is a baked Hunyuan atlas full of light patches, and f's scalp and fold UVs sampled it (99% / 62%). The scalp and fold now get flow-aligned UVs: per-triangle gradient least squares with the across coordinate constant along the flow (weight 8) and metric across it (weight 1), flow oriented toward the knot, folded into the clean striped right half. A few faint chevrons remain on the nape.
4. **Pencils** are f's exact fit (c2 constraints) and were not refit. The knot is untouched (`knot_clamp=0`), so cap rise above the knot equals f's.

## Numbers (CPU raster = measure.py; H = painted chin-to-top)
| View | v5 | b | d | f | **g** | g-lo (rejected, see below) |
|---|---|---|---|---|---|---|
| Front area H² / centroid H | .0479/1.063 | .0489/1.035 | .0481/1.056 | .0463/1.043 | **.0633/1.042** | .0524/1.031 |
| High front | .1611/.905 | .0457/.910 | .0435/.926 | .0331/.906 | **.0445/.906** | .0374/.897 |
| Q34 L | .1337/.787 | .0533/1.010 | .0617/.996 | .0490/1.014 | **.0641/1.019** | .0537/1.007 |
| Q34 R | .1353/.754 | .0617/1.044 | .0502/1.073 | .0489/1.051 | **.0631/1.055** | .0525/1.042 |
| Profile L | .0944/.723 | .0972/.913 | .1017/.837 | .0927/.738 | **.0928/.738** | .0860/.720 |
| Profile R | .0896/.691 | .0906/.871 | .0888/.797 | .0865/.694 | **.0865/.694** | .0808/.678 |
| Back | .0053/.987 | .0559/1.023 | .0553/1.042 | .0492/1.025 | **.0663/1.025** | .0554/1.015 |
| Profile top above v5, L / R (H) | 0 | .120/.147 | .157/.180 | .143/.171 | **.112/.140** | .091/.119 |
| Profile top-outline MAE vs v5, L (px) | 0 | – | – | 37.5 | **37.4** | 27.6 |

The profile area and centroid are identical to f: they are dominated by the unchanged knot. The top-outline MAE (mean |row difference| of the first hair pixel per column, crown to ball) barely moves for the delivered g, because its crest stays tall. The rejected g-lo lowered the whole dome toward v5's profile and cut the MAE to 27.6, but lost the front read.

Profile caps above the knot (seat_check): unchanged from f, .072/.101 H (L) and .115/.033 H (R). The right blue cap stays low (v5 ~.10). It was not refit.

## Blind judges (fresh readers, side-swapped, drawing in the middle, byte-identical controls)
Two rounds, two fresh readers each, 27 real comparisons + 3 controls per reader.

| Painted 7 views, g wins–losses (ties) | g vs f | g vs d | g vs b | controls |
|---|---|---|---|---|
| Round 1: g-lo (low rounded dome) | 2–10 (2) | 5–9 | 1–13 | 5/6 |
| **Round 2: delivered g** | **2–8 (4)** | **4–10** | **1–13** | 5/6 |
| Rear three-quarters (round 2) | 0–2 (2) | 2–2 | 1–3 | |

Round 2 per view: g beat d in back (2–0) and split profile_l / profile_r with d (1–1 each). Against f, g won one reader each in profile_r and high front; profile_l, back and rear34_r were called **same** by every reader. At the panel's thumbnail scale (382×304), the spike, dip and surface fixes are too small to separate g from f. Readers chose by whether a round bun reads above the crown in the front and three-quarter views, where b and d win and f's taller loopy crest beats g's. In both rounds one reader (reader 1) missed one control (a b|b front pair), for 5/6 instead of 6/6. Ballots: `out/judges/` (round 2), `keep_lo/judges_lo2/` (round 1).

## Gates (delivered g)
- Pixels outside hair/pencil masks vs f: **0** in all 7 sheet cameras, 9 canonical cameras and both rear three-quarters (`out/pixels_g.json`). The jacket build is 0 as well (`out/pixels_g_aj6.json`).
- Eye zones: **0** changed vs f and vs pin (front, q34 L/R) (`out/eyes_g.json`).
- Canonical head scorer: **39/39 masked** (g and g_aj6). **Unmasked 32/39**, the same seven failure kinds as f/e: front LPIPS .098 and skin ΔE 2.15; q34_l LPIPS .151 and ΔE 3.94; q34_r landmark RMS 1.537% (aj6 1.568%), LPIPS .145 and ΔE 5.11.
- Jacket aj60 + aj61: 0 above-collar px in 9 canonical + 9 sheet cameras, and 0 hair/pencil px (`out/jacket_g.json`, `out/jacket_sheet_g.json`).
- Pencils: core watertight with both crossings inside, back occlusion 7/7, tips out 22.4 / 15.5 mm, tips visible from the back. Rapier placed-pose skull clearance +19.33 / +17.93 mm, pencil–pencil 3.67 mm, all identical to f (`out/core_fit_g.json`, `fit_g.json`, `phys_g.json`, `tips_g.json`).
- Not run: f's `mesh_check.py` (its e→f GLB diff); the pixel audits above cover the same claim. Retention under animation is untested.

## Rebuild
`sculpt_g.py $(cat out/params_g.txt) out/hair_g.npz` → `build_g.py` → `gates_g.sh` (GPU via gpu_yield). g-lo params and hair are in `keep_lo/`.

| Release | SHA-256 |
|---|---|
| g | `7cd9b16476ddaeb2b43a89fce28c754bf63a8e6e1296bd0cf82962837ae1bd70` |
| g aj6 | `9044340a7ce2732a2f5527bcec8698f4b1034fb72503bd1d52d64b5d024f55a5` |
