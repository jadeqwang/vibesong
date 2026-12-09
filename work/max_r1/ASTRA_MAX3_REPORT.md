# Max turnaround, round 3

The selected models are **am50s standing and am59 playing**, built from am31 and am49 respectively. [Standing GLB](tmp/astra_max3/build/am50s.glb) · [Guitar GLB](tmp/astra_max3/build/am59.glb)

All comparisons use the approved Max turnaround and the round-two cameras. [Comparison sheet](tmp/astra_max3/am_jade_sheet.jpg)

## Guitar eyes and stance

| Measurement | Drawing | am49 | am59 |
|---|---:|---:|---:|
| Front near-eye white height, % of eye width | 13.0 | 29.7 | 17.1 |
| Front far-eye white height, % of eye width | 11.9 | 32.8 | 19.0 |
| Three-quarter near iris center, % from left canthus | 74.8 | 68.0 | 73.2 |
| Three-quarter far iris center, % from left canthus | 49.8 | 50.2 | 50.2 |
| Far-corner contrast, median luminance trough (8-bit levels) | 0.2 | 42.5 | −1.5 |
| Front trouser center spacing, px | 115.5 | 193.5 | 119.5 |
| Three-quarter trouser center spacing, px | 128.5 | 187.0 | 115.5 |

**Eyes, am52.** I fitted two hold-only front lid surfaces and adjusted the pigment on the existing near quarter-view surface. The two front openings now expose less white. The near iris moves toward the fretting hand in the quarter view. The far iris retains its original position. The upper lids look sharper than the drawing to one reader, and the far front eye still exposes too much white. The front measurement samples a vertical line about a quarter of the way across each aperture. It measures bright sclera height with the same color thresholds in drawing and render. A native pixel in the drawing represents roughly five percentage points of eye width. The quarter measurements repeat the original canthus-to-canthus transects. [Measurement code](tmp/astra_max3/measurements.py) · [Hold-only eye construction](tmp/astra_max3/eyes.py)

**Far corner, am54.** Hiding the legacy quarter-view card `r6q34_r1` in the front camera isolated the thin line running down the temple. A narrow hold-only surface samples the skin revealed by that removal. The surrounding upper lash stays visible. At four-times resolution, the line produced a trough deeper than 10 luminance levels on 68 of 68 sampled rows. After the repair the count is zero. Six corresponding native drawing rows also have zero crossings. Negative trough values indicate that the sampled center is brighter than its immediate flanks. The line disappears in the native front close-up and the quarter view stays pixel-identical on this tag. [Layer ablation](tmp/astra_max3/audit/line_source.jpg) · [Corner repair](tmp/astra_max3/corner.py)

**Stance, am53.** The guitar pose had the largest remaining full-figure discrepancy. I solved both ankles 70 mm inward while keeping their heights and sole rotations. This brought the front trouser spacing within 4 px of the drawing. Three-quarter now measures 13 px too narrow. The spacing is the separation of the two denim run centers at row 870 in the original 530 × 985 review crop. The embedded clip changes six leg and foot rotation tracks. The fixed D-major fingering stays in the exported hold. [Stance fit](tmp/astra_max3/stance.py) · [Exported clip check](tmp/astra_max3/audit/am59_clip.json)

## Sleeve caps


**am50s standing and am51s playing won the sleeve review.** I kept am31’s original sewn panels and stripe texture, fitted the top outline of the shirt and underlying arm together, and gave the two span stations extra weight in the fit. The three-quarter picking-side shoulder slope is now 28.6°, against 25.9° drawn and 32.5° in am49. The front slope remains 21.5°, against 25.9° drawn. On standing, the shoulder-roof RMS error improved in three-quarter, profile and back. Front worsened from 1.41 to 2.09 px. These roof measurements use corresponding stations relative to each figure’s center at row 282. The three-quarter figure also has a lateral registration offset. [Shoulder fit](tmp/astra_max3/silhouette.py) · [Roof errors](tmp/astra_max3/audit/roof_rmse.json) · [Absolute outline errors](tmp/astra_max3/audit/standing_outline.json)

Each standing cell gives **drawing / am31 / am50s** in registered drawing pixels. Cap widths measure from the outside of the shirt to the sewn armhole at row 290. A pair gives the visible widths on image left and right.

| Standing view | Span, row 282 | Span, row 300 | Cap widths, row 290 |
|---|---|---|---|
| Front | 228 / 227 / 227 | 236 / 237 / 237 | 26,26 / 46,47 / 46,47 |
| Three-quarter | 207 / 207 / 207 | 215 / 216 / 214 | 13,48 / 18,68 / 20,67 |
| Profile | 112 / 111 / 111 | 117 / 118 / 118 | 74 / 95 / 93 |
| Back | 225 / 225 / 225 | 235 / 236 / 236 | 31,32 / 35,38 / 35,38 |

| Playing measure, drawing / am49 / selected shoulder | Front | Three-quarter |
|---|---|---|
| Span 27 px above shirt V, px | 222 / 223 / 219 | 210 / 214 / 209 |
| Span 5 px above shirt V, px | 241 / 243 / 241 | 229 / 237 / 234 |
| Picking-side cap width, px | 34 / 63 / 61 | 41 / 75 / 72 |

The main remaining sleeve mismatch is the width of the fabric panel. Some trials brought its seam much closer to the drawn location. The initial cut narrowed the playing caps to 30 and 39 px, against 34 and 41 drawn, but introduced abrupt bends in the stripes. Smaller cuts and two attempts to restore the grain also lost. The released shoulder keeps the cleaner stripe path. [All candidate measurements](tmp/astra_max3/audit/measurements.json)

## Blind comparisons

Each reader saw A and B on either side of the approved drawing, with the side assignment reversed for the second reader. Each set included an identical pair. Trial totals below count preferences against the appropriate starting build and exclude controls. [Scores by view and reader](tmp/astra_max3/audit/blind_totals.json) · [Anonymous plates](tmp/astra_max3/blind/)

| Change | New | Starting build | Tie |
|---|---:|---:|---:|
| am50 standing, first seam cut | 2 | 6 | 0 |
| am51 playing, first seam cut | 0 | 4 | 0 |
| am55 standing, shorter seam slide | 2 | 6 | 0 |
| am56 playing, shorter seam slide | 0 | 4 | 0 |
| am57 standing, resampled fabric | 0 | 8 | 0 |
| am58 playing, resampled fabric | 0 | 4 | 0 |
| am57b standing, restored stripe spacing | 1 | 6 | 1 |
| am58b playing, restored stripe spacing | 0 | 4 | 0 |
| **am50s standing, original fabric and new shoulder outline** | **6** | **1** | **1** |
| **am51s playing, original fabric and new shoulder outline** | **4** | **0** | **0** |
| **am52 eyes** | **4** | **0** | **0** |
| **am54 far corner** | **4** | **0** | **0** |
| **am53 stance** | **4** | **0** | **0** |

Both readers preferred the selected standing shoulder in three-quarter and profile. The front split, and the back received one preference and one tie. The winning standing calls were mostly 2–3/5. The guitar three-quarter sleeve won at 4/5 from both readers. All 26 embedded trial controls tied. A separate reader tied five of five identical comparisons at 5/5. [Shoulder verdicts](tmp/astra_max3/audit/roof_verdicts.json) · [Eye and stance verdicts](tmp/astra_max3/audit/first_verdicts.json) · [Independent controls](tmp/astra_max3/audit/control_verdicts.json)

The combined am59 also won **4–0** against am49 at full figure, torso and eye scale. Both fresh readers tied the embedded repeat. They cited the front lids, narrower stance and more gradual shoulder-to-sleeve curve. These votes used fresh renders after the back-strap correction. [Final combined verdicts](tmp/astra_max3/audit/release_verdicts.json)

## Head and release checks

**am50s and am59 each scored 39/39 unmasked and 39/39 masked.** Both have zero changed pixels above either collar line in all 13 canonical views against their respective starting GLBs. All other candidate tags cleared the same canonical gates. [All scores and collar totals](tmp/astra_max3/audit/gates.json) · [Standing per-view pixels](tmp/astra_max3/audit/am50s_canonical_pixels.json) · [Playing model per-view pixels](tmp/astra_max3/audit/am59_canonical_pixels.json)

The standing head retains the original hair, ear position and expressions. The guitar corrections activate with the existing fretting hold. The original arm, hand, instrument and strap tracks are intact. A small back-strap geometry correction is described below. The exporter check recovered the intended joint positions to within 0.001 mm. Across the ±5° eye-pitch and ±6° yaw checks, both irises retain a dark crossing in three-quarter. Near iris center stays between 72.0% and 74.3%. [Gaze sweep](tmp/astra_max3/audit/am59_gaze.json) · [Asset comparison](tmp/astra_max3/audit/am59_asset.json)

In the active guitar hold, every changed pixel above the collar falls inside the projected eye surfaces, including the repaired temporal margin. In the full-figure front and three-quarter cameras, respectively, **441 and 48 pixels** differ from am49. At native eye-close-up scale the counts are **11,395 and 877**. The native front 4× frame changes 176,985 pixels. The +24°, −35°, −60°, +48° and +85° eye close-ups remain identical to am49. The established side-view limitations remain visible. [Changed-pixel overlay](tmp/astra_max3/audit/am59_eye_changes.png) · [Counts and bounding boxes](tmp/astra_max3/audit/am59_eyes_diff.json)

The exact coordinates are recorded as rows of half-open x intervals. Each row starts with the zero-based y coordinate followed by pairs of inclusive start and exclusive end x coordinates. Unlisted rows contain no changed pixels. [Full-figure and torso coordinates](tmp/astra_max3/audit/am59_match_runs.json) · [Nine eye-camera coordinates](tmp/astra_max3/audit/am59_eyes_runs.json) · [2× and 4× coordinates](tmp/astra_max3/audit/am59_detail_runs.json)

The previous round’s two fixed eye boxes also contain every difference in the native, 2× and 4× front and three-quarter renders. Of the 11,395 native front changes, 6,475 are in the near eye region and 4,920 in the far. All 877 quarter-view changes are in the near eye. Both collar rows agree for each playing camera. [Fixed-box counts](tmp/astra_max3/audit/fixed_eye_boxes.json) · [Playing collar checks](tmp/astra_max3/audit/am59_playing_collars.json)

The larger back shoulder intersected the original strap. Six strap vertices registered inside the shirt and 24 webbing edges crossed it in the first merged build. To keep the fitted shoulder, I lifted the webbing locally over the rear surface. The back-strap correction changes 75 front and 55 three-quarter full-figure pixels, all below the collar. The 13 native eye and detail frames match the previous merge pixel for pixel. [Frame comparison](tmp/astra_max3/audit/am59_seat_comparison.json)

The exact Blender test fell from 30 intersecting shirt/strap triangle pairs to zero. The collar has zero crossings and 10.92 mm sampled clearance. Fifteen of 160 cross-sections moved more than 0.1 mm. The maximum lift is 2.96 mm. The guitar buttons, picking hand and fretting hand retain their original positions relative to the instrument. [Strap repair](tmp/astra_max3/seat.py) · [Displacement](tmp/astra_max3/audit/am59_strap_lift.json) · [Exact garment check](tmp/astra_max3/audit/am59_garments.json)

The static D-major index, middle and ring fingers are 0.26, 0.04 and 0.16 mm from their assigned strings. Zero fretting vertices enter the board. The picking forearm clears the lower bout by 0.278 mm. The pick drifts 0.322 mm in the two-second release. In the six-second unpinned 3.6 kg guitar test, the origin and headstock moved 2.25 and 2.81 mm (round two measured 1.46 and 1.04 mm). Both final velocities reached zero. As in round two, this simulation uses the coarse strap chain. The exact garment test checks the exported ribbon. [Static measurements](tmp/astra_max3/audit/am59_quality.json) · [Pick release](tmp/astra_max3/phys/am59_pick_hold.json) · [Guitar release](tmp/astra_max3/phys/am59_string_release.json)

Both delivered GLBs reproduced byte for byte on rebuild. The review sheet retains the 2176 × 3416 round-two layout, with the drawing beside the selected model in every row. The guitar eye rows use native 2× and 4× renders. Cuff length, hem, shoe geometry and fretboard angle retain the round-two treatment. This round tested the static guitar hold and local gaze sweep. A performed strumming or walking animation was outside the comparison. [Rebuild](tmp/astra_max3/rebuild.sh) · [Release checks](tmp/astra_max3/proof_release.sh) · [Asset hashes](tmp/astra_max3/audit/release.sha256)
