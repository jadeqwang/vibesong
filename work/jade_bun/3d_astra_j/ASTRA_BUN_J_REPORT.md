# 3D bun j · Astra · 2026-12-09

**J won the front and both profiles 2–0 each against i. B still won both profiles 2–0 each against j.** The smaller scalp and clearer pencil crossing helped most around the ears. From the back, both readers preferred i’s lower-seated coil. Both chose j in the rear three-quarter views.

[Jacketed GLB, aj70 + aj61 + aj62](build/oj_core_j1c_bun3d_j_aj7.glb) · [Bare GLB](build/oj_core_j1c_bun3d_j.glb) · [Turnaround sheet](../../../assets/concepts/jade_turn_r2_bun/3d_j/sheet.jpg) · [Nine head renders](../../../assets/concepts/jade_turn_r2_bun/3d_j/) · [Log](LOG.md)

## Scalp, bun and nape

The base is i’s released bare GLB. J uses b’s swept scalp strands, draws in the hair behind the temples and turns the longest nape tips toward the neck. The face-framing locks retain i’s frontal projection. The knot retains i’s top tuft, closed core and rear winding. A rounded front coil and shallow side folds sit beneath the rear wrap. The highest bun vertex rises from 1.677 m in i to 1.684 m in j and stands 20 mm above j’s highest non-bun strand. [Sculpt](sculpt_j.py)

| Profile measurement, left / right | v5 | b | i | j |
|---|---:|---:|---:|---:|
| Projected scalp alone, px | — | 250,883 / 267,645 | 261,316 / 279,981 | 234,983 / 250,608 |
| Bun outline width / height | — | .805 / .789 | .743 / .730 | .769 / .763 |
| Hair-covered pixels in fixed ear patch | — | 3,544 / 2,708 | 5,937 / 6,360 | 3,237 / 2,506 |
| Pencil opening, degrees | 41.1 / 37.2 | 41.1 / 40.8 | 33.8 / 31.9 | 38.3 / 39.0 |

The scalp projects about 10% smaller on each side than i. Coverage of the same ear patch drops from 64% to 35% on the left and from 69% to 27% on the right. The drawing has no corresponding mesh labels for these tests. The bun is rounder than i by width/height on both sides, and b remains rounder still. [Profile measurements](out/profile_checks.json)

In the middle 203 columns of the back render, the median lower hair edge moved up 40 px, from row 853 to 813. The deepest tip moved from 878 to 846. Six short wisps remain. Local edge irregularity increased from 2.24 to 4.80 px mean absolute deviation from a 31 px median filter. The nape is shorter and the exposed ear clearer, but the back hem still breaks into individual points. [Back contour](out/nape_contour.json)

## Drawing comparison

Each cell gives the largest connected area of hair beyond a 33 mm expansion of the skull silhouette, in head heights squared (H²), followed by the height of that area’s centroid above the chin (H). This measurement includes the bun. The separate scalp-only measurements above exclude it. [Release measurements](renders/j/measure.json)

| View | v5 drawing | b | i | **j** |
|---|---:|---:|---:|---:|
| Front | 0.0479 / 1.063 | 0.0489 / 1.035 | 0.0487 / 1.042 | 0.0561 / 1.052 |
| High front | 0.1611 / 0.905 | 0.0457 / 0.910 | 0.0536 / 0.926 | 0.0567 / 0.923 |
| Three-quarter left | 0.1337 / 0.787 | 0.0533 / 1.010 | 0.0733 / 0.984 | 0.0682 / 1.018 |
| Three-quarter right | 0.1353 / 0.754 | 0.0617 / 1.044 | 0.0763 / 1.019 | 0.0741 / 1.050 |
| Profile left | 0.0944 / 0.723 | 0.0972 / 0.913 | 0.1490 / 0.822 | 0.1075 / 0.932 |
| Profile right | 0.0896 / 0.691 | 0.0906 / 0.871 | 0.1374 / 0.773 | 0.0977 / 0.886 |
| Back | 0.0053 / 0.987 | 0.0559 / 1.023 | 0.0593 / 1.033 | 0.0677 / 1.035 |

Profile area exceeds the drawing by 14% left and 9% right, down from 58% and 53% in i. Raising the knot moves both profile centroids farther above v5. The front centroid moves closer to the painting, although its area overshoots. High front and both front quarters still have less protruding hair area than painted. Back area increases from i and remains the largest proportional mismatch.

### Pencil cap height

Positive values put the highest visible colored cap above the highest hair. Each cell gives pink / blue in H.

| View | v5 drawing | b | i | **j** |
|---|---:|---:|---:|---:|
| Front | -0.034 / -0.034 | +0.096 / +0.047 | -0.008 / -0.002 | +0.052 / +0.052 |
| High front | +0.019 / +0.011 | +0.075 / +0.073 | -0.022 / -0.005 | +0.038 / +0.054 |
| Three-quarter left | +0.119 / +0.099 | +0.087 / +0.052 | -0.012 / +0.005 | +0.046 / +0.057 |
| Three-quarter right | +0.103 / +0.074 | +0.105 / +0.044 | -0.003 / -0.010 | +0.062 / +0.049 |
| Profile left | +0.099 / +0.099 | +0.068 / +0.065 | -0.029 / +0.023 | +0.024 / +0.069 |
| Profile right | +0.125 / +0.140 | +0.119 / +0.014 | +0.018 / -0.035 | +0.079 / +0.021 |
| Back | +0.076 / +0.081 | +0.093 / +0.063 | -0.014 / +0.001 | +0.049 / +0.060 |

The projected axes cross inside the knot in both profiles, at (770, 336) left and (320, 311) right. Both caps clear the bun, though the right blue cap is still .119 H below its painted rise. The front caps now sit higher than painted. Front shaft widths are 32.0 px pink and 31.0 px blue, against 32.0 and 31.5 px in v5. [Widths](renders/j/penwidth.json)

### Physical fit

The c2 search holds the physical axes 16.03 mm apart, down from i’s 16.38 mm and near the 16 mm minimum. The closest point on each shaft lies inside the watertight core. Both sharpened tips emerge below the rear coil and all seven interior visibility samples per pencil are hidden from the back. [Fitted axes](out/pens_j.json) · [Core check](out/core_fit_j.json) · [Tip visibility](out/tips_j.json)

| Placed-pose measurement | Pink | Blue |
|---|---:|---:|
| Cap to first hair contact | 72.34 mm | 70.27 mm |
| Shaft span through hair | 131.25 mm | 151.21 mm |
| Exposed sharpened end | 38.78 mm | 20.90 mm |
| Rapier clearance to head | +34.29 mm | +9.71 mm |
| Rapier signed distance to hair | −10.53 mm | −7.72 mm |

Rapier reports a **+2.25 mm surface gap** between the pencils in the delivered pose. Its separate, unconstrained gravity step reports −0.49 mm between the pencils. The check establishes the static fit only. Hair grip, animation and motion stability are untested. [Rapier results](phys/out.json) · [Shaft fit](out/fit_j.json)

## Fresh blind readers

Each reader saw 18 comparisons and three identical-pair controls. The readers received opposite left/right assignments with the painting centered. Both rear-quarter rows used the back painting as the nearest available reference. All six control votes were SAME. The release ballot panels regenerated byte-for-byte from the final bare renders. Jacketed and bare renders match above the collar. Each cell below gives the choices of readers one and two. [Votes and key](out/judges/) · [Control hashes](out/judges/control_sha256.json)

| View | j vs i | j vs b |
|---|---|---|
| Front | j / j | j / b |
| High front | j / j | j / b |
| Three-quarter left | j / i | j / j |
| Three-quarter right | j / i | b / b |
| Profile left | j / j | b / b |
| Profile right | j / j | b / b |
| Back | i / i | j / j |
| Rear three-quarter left | j / j | j / j |
| Rear three-quarter right | j / j | j / j |

Across nine cameras, j scored **14–4–0 against i** and **10–8–0 against b**. On the seven views with matching paintings, j scored 10–4–0 and 6–8–0 respectively. Both readers preferred j’s curved sweep over the ear to i’s profile. Both preferred the outline of b’s looped bun and the curve into its nape to j’s. In direct back, i’s lower seat, fuller taper and shorter exposed upper shafts won. Against b in back, the readers favored j’s visible lower tips and coil.

| Separate sculpt trial | Votes vs i | Votes vs b | Selection evidence |
|---|---:|---:|---|
| 1 · continuous scalp shell | 7–11–0 | 0–18–0 | Near-painted profile area, blunt hem |
| 2 · b sweep with i core | 14–4–0 | 13–5–0 | Front split vs i, both profiles lost to b |
| 3 · fuller side folds | 12–6–0 | 9–9–0 | Both profiles split vs b, all six back and rear-quarter votes lost to i |
| **4 · protected rear winding** | **14–4–0** | **10–8–0** | **Front and profiles unanimous vs i, both rear quarters recovered** |
| 5 · single broad side roll | 7–11–0 | 6–12–0 | Front split vs i, both profiles still lost to b |

The fourth sculpt retains the most consistent front and rear-quarter support while improving both profiles over i. Each row used a fresh pair of readers. These are separate selection rounds, with two release readers and no independent holdout after selection. [Trial log](LOG.md)

## Face, jacket and canonical head gates

| Compared with the corresponding i build | Bare j | Jacketed j |
|---|---:|---:|
| Changed pixels outside old/new hair and pencil masks, 9 sheet + 9 canonical frames | 0 | 0 |
| Changed eye-zone pixels vs i and vs pinned head | 0 | 0 |
| Masked canonical head scorer | 39/39 | 39/39 |
| Unmasked canonical head scorer | 30/39 | 30/39 |

The fixed eye masks contain 7,075 front, 7,107 left-quarter and 7,353 right-quarter pixels. The jacket assembly uses aj70, aj61 and aj62 through the relay’s combine script. Jacketed versus bare j changes zero pixels above the collar across all 18 frames. The accessory mask also picks up 21 below-collar jacket differences in three canonical views (16 left-quarter, 4 right-quarter and 1 front blink). Every one has identical RGB values to the corresponding i bare and jacketed images. Their coordinates are in the jacket audit. The structural check matched 20 non-accessory meshes, 208 mesh accessors, 40 materials and 17 embedded images to the corresponding i builds. [Eye masks audit](out/eyes.json) · [Jacket audit](out/jacket.json) · [GLB audit](out/structure.json)

The exact changed pixels versus i are white in the full-resolution difference masks. The accompanying JSON records full-frame and above-collar counts per view. For example, the front release render changed 73,230 pixels above the collar, all within the old or new accessory masks. [Bare masks](out/diff_masks_j/) · [Jacketed masks](out/diff_masks_j_aj7/) · [Bare counts](out/pixels_j.json) · [Jacketed counts](out/pixels_j_aj7.json)

The unmasked house target of 39/39 is unmet. The scorer passed 32/39 on i. J adds contour failures in the two front three-quarter views. The nine failures below use the raw unmasked results. Paired values are bare / jacketed wherever they differ. [All values and thresholds](out/score_cells.txt)

| Camera | Failed metrics and measured value | Maximum accepted |
|---|---|---|
| Front | LPIPS .1023, skin ΔE 2.332 | .060, 2.000 |
| Three-quarter left | Contour 1.0284%, LPIPS .1626, skin ΔE 4.192 | 1.0000%, .060, 2.000 |
| Three-quarter right | Landmark 1.706 / 1.694, contour 1.0459%, LPIPS .1673, skin ΔE 5.514 | 1.500, 1.0000%, .060, 2.000 |

Both GLBs reproduced byte-for-byte. From this folder, run `./rebuild_j.sh` with the relay inputs present to regenerate both from the saved pencil fit. Rendering and canonical scoring use `./gates_j.sh`. The release sheet uses the same layout and camera order as i. Paid generation spend was $0. [Build hashes](out/release.sha256) · [Published image hashes](out/published.json)
