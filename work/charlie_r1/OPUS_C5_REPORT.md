# Opus round c5 — Charlie (after Astra c4 / ac4z)

**Result: new build `oc5u` = ac4z + head tag oc5k + boots tag oc52.** Both tags won narrowly against ac4z with blind readers. The gains are modest; the back-view head silhouette and the front hem are NOT solved.

Sheet (drawing vs oc5u only): `tmp/opus_c5/oc_jade_sheet.jpg`
GLB: `tmp/opus_c5/head/build/oc5u.glb` · turnaround poses/cameras: `tmp/opus_c5/body/build/oc5u_views.json` · renders: `tmp/opus_c5/body/r_oc5u/`
Rollbacks: body-only `tmp/opus_c5/body/build/oc52.glb`, head-only `tmp/opus_c5/head/build/oc5k.glb`, start `tmp/astra_c4/build/ac4z.glb`.

## Tag oc5k — head silhouette (cap + rear curls only)
Smooth bind-space deformation of the cap and curl meshes (`head/scripts/deform.py`, `apply.py`, params `head/p_oc5k.json`). It pulls the back of the cap in and lower, and tucks the upper rear curls under it. It has a skull clamp so the hair can't sink into the head, and protection masks so nothing near visible skin moves: the face, ears and neck are frozen, as are the cap front and everything below y = 1.46 m.

| measure (turnaround px) | drawing | ac4z | oc5k |
|---|---|---|---|
| profile outline IoU | – | .807 | .845 |
| profile cap+hair IoU | – | .595 | .647 |
| profile rear-most x | 193 | 209 | 198 |
| profile cap rear-low row | 146 | 140 | 146 |
| profile cap lower-edge slope | 23.5° | 8.7° | 9.9° |
| back outline IoU | – | .919 | .919 |
| back hair width | 130 | 139 | 139 |
| back bare-neck rows | 20.1 | 21.6 | 21.6 |
| back hair L* | 11.3 | 9.8 | 9.7 |

- Gates: canonical scorer 39/39 unmasked and 39/39 garment-masked.
- Face proof: 0 changed px inside the protected face mask across the 13 portraits plus the neutral blink. The 108,945 px changed above the collar are all on the cap and rear hair, mostly in the profile portraits.
- Turnaround: no real skin pixels changed. turn_face's "warm skin" hits are all on the beige cap (classifier false positive, `head/view/turnskin_oc5k.jpg`).
- **Back view and cap tilt are essentially unchanged.** The drawing's tipped-forward cap (23.5°) and the rounder, lower curl mass over the nape were not reached.
- A small dark speck shows at the left cap rim in the back render (two readers noticed it). Not fixed.

**oc5c (not adopted):** best silhouette, but it failed the face gate.
- Profile IoU .873, rear-most x 191 against 193 drawn, cap slope 14.4°.
- Changes 1,212 px inside the face mask, along the hair/skin edge at the temple, ears and jaw. Eyes, nose and mouth are untouched.
- It needs Jade's call: does the face gate cover hair-edge pixels? Files: `head/build/oc5c.glb`, `head/view/heads_oc5c.jpg`, `head/view/facediff_oc5c.jpg`.

## Tag oc52 — front boots
Per-view toe-in of 5–9° on the foot bones. ac4z already poses every turnaround view separately, so this follows the existing convention. The boot shell's upper is lowered to ×0.906 (8,452 of 9,600 vertices move, max 15 mm; height 196 → 181 mm), and the jeans are 11 mm longer. Laces and tongue stay visible.

| measure | drawing | ac4z | oc52 |
|---|---|---|---|
| front boot area px² | 9715 | 12218 | 10544 |
| front IoU | 1 | .751 | .834 |
| front widths | 93/94 | 99/95 | 91/87 |
| q34 area px² | 11534 | 13113 | 11576 |
| q34 IoU | 1 | .789 | .880 |
| q34 toe-cap height | 36/38 | 42/48 | 39/45 |
| profile / back IoU | 1 | .84 / .823 | .85 / .846 |
| visible lace px, front / q34 | – | 1779 / 2258 | 1748 / 2042 |

- Gates: 0 px changed in all 13 portraits; ROM visible proxy 0 in all 8 motion poses; Jolt boot pairs 0/12.
- oc53 adds a further ×0.97 boot scale. It measured about the same, so it was not judged.

## Front hem (gap 3) — not done
The ~500 row edge is the tee hem. Dropping the tee's front-centre hem by 8 mm (oc54) or 6 mm (oc55) improved the front view (496 → 501 for oc54), but:
- it worsened q34 (505 → 506);
- both failed ROM with 2 visible proxy px in `sit`.

Skipped.

## Blind judges
Fresh readers saw drawing-in-middle panels, side-swapped between readers, with one identical-pair control per reader. There were two rounds with different shuffles: `tmp/opus_c5/judge/blind1`, `blind2` (key, votes, results).

| tag | round 1 (W-L-same) | round 2 | total |
|---|---|---|---|
| oc5k head (profile, back) | 2-0-2 | 1-0-3 | **3-0-5** |
| oc52 boots (4 views) | 2-3-3 | 4-1-3 | **6-4-6** (front 3-1, q34 2-2, profile 1-0, back 0-1) |
| controls | 2/2 same | 2/2 same | 4/4 |

Honest read:
- The head win is narrow: most readers saw no difference.
- The boots are a net positive driven by the front view. Some readers preferred ac4z's taller, chunkier toe caps in q34, against the measured toe-cap heights.

## Union oc5u gates
Head pixels are identical to oc5k (0 px diff above row 230). Boots match oc52 to within 0–41 stray px per view.

- Canonical scorer 39/39 unmasked and 39/39 garment-masked.
- Face proof: 0 px.
- ROM: 0 in all 8 motion poses.
- Boot pairs: 0/12.

## Open / untested
- Back-view curl mass (wide, flat-bottomed) and the cap's forward tilt: no deformation variant moved them within the face gate. They probably need a rear curl re-groom or re-sculpt, not a deformation field.
- Dark speck at the back cap rim (oc5k).
- Back curl lightening was not attempted.
- Front hem.
- The front boots are still about 830 px² over the drawing, and the toe caps are still taller than drawn.

Process note: run 1 was non-interactive and launched background subagents, which were killed when it ended. Run 2 resumed with foreground subagents only.
