# Max round 8 · eye balance

**am80 standing and am80g guitar.** Both eyes regain the drawing’s tapered outer lashes in high front. The front inner corners have a lighter, smoother transition from lid to sclera. The left-profile upper lid follows a continuous arc over the iris. The two three-quarter draws already have different near- and far-eye sizes, and the original apertures won their crop comparisons. Both three-quarter views and the right profile retain their original pixels.

[Drawing and release at head scale and 2×](tmp/astra_max8/am_jade_sheet.jpg) · [Standing GLB](tmp/astra_max8/build/am80.glb) · [Guitar GLB](tmp/astra_max8/build/am80g.glb) · [Combine with another shirt](tmp/astra_max8/combine.py)

## Drawing, before and after

At high front, the drawing’s eye widths are **79.0 / 84.0 px** from image left to right. om42a measured **72.9 / 79.2** and am80 measures **78.7 / 83.2**. The left-profile eye’s visible height is **52.0 px drawn, 49.3 before and 52.0 after**. In front, the drawn openings already agreed with the model to within roughly a pixel. The front change repairs the painted junction at the tear duct. One blind reader still saw roughness there.

These are native 1024 × 1024 turnaround pixels. L/R means image left/right. Each profile shows only its visible eye. Width is the horizontal span between the painted lid junctions. Height spans the highest and lowest painted margins. The width–height pair and corner tilt describe the visible aperture, including its upper ink. I marked the drawing’s canthi and lid extremes, then registered the small feature patches locally on each render. Allow roughly 1–2 px for locating a soft boundary. The decimals show repeatability of the trace. [Drawing, before and after landmarks](tmp/astra_max8/audit/landmarks.png) · [Full measurements](tmp/astra_max8/audit/measures.json) · [Measurement method](tmp/astra_max8/measure.py)

| View | Drawing, px | om42a, px | am80, px |
| --- | --- | --- | --- |
| Front | 74.0 × 40.0 / 77.0 × 40.0 | 74.1 × 39.9 / 77.0 × 40.0 | 74.0 × 39.9 / 76.8 × 40.0 |
| High front | 79.0 × 38.0 / 84.0 × 38.0 | 72.9 × 37.8 / 79.2 × 38.0 | 78.7 × 38.0 / 83.2 × 38.0 |
| Left ¾ | 58.0 × 44.0 / 82.0 × 45.0 | 57.7 × 43.8 / 81.5 × 44.5 | 57.7 × 43.8 / 81.5 × 44.5 |
| Right ¾ | 79.0 × 43.0 / 60.0 × 41.0 | 78.3 × 42.5 / 60.2 × 40.8 | 78.3 × 42.5 / 60.2 × 40.8 |
| Left profile | 53.0 × 52.0 | 53.2 × 49.3 | 52.8 × 52.0 |
| Right profile | 44.0 × 43.0 | 43.8 × 42.5 | 43.8 × 42.5 |

### Eye placement and lid line

Each cell reads **drawing → om42a → am80**. Centre height is the row halfway between the top and bottom margins. Distance is horizontal from the aperture midpoint to the projected bridge midline. I used drawing landmark 168 and registered the model’s bridge once using the lower bridge patch at landmark 6. The oblique and profile distances are estimates. Positive corner tilt means the right junction sits lower. Upper-line thickness is the half-contrast vertical width at the marked station over sclera.

| View · image side | Centre row, px | Distance to midline, px | Corner tilt, px | Upper line, px |
| --- | --- | --- | --- | --- |
| Front · L | 400.0 → 400.0 → 400.0 | 84.8 → 85.9 → 85.9 | 14.0 → 13.9 → 13.9 | 7.8 → 7.5 → 7.5 |
| Front · R | 400.0 → 399.9 → 399.9 | 81.7 → 80.2 → 80.2 | -14.0 → -14.0 → -14.0 | 8.4 → 8.5 → 8.5 |
| High front · L | 580.0 → 580.1 → 580.1 | 89.3 → 86.0 → 88.9 | 26.0 → 25.7 → 25.9 | 5.8 → 5.7 → 5.8 |
| High front · R | 580.0 → 580.0 → 580.0 | 90.2 → 88.2 → 90.1 | -26.0 → -26.3 → -26.0 | 5.9 → 5.8 → 5.8 |
| Left ¾ · L | 399.0 → 398.5 → 398.5 | 59.5 → 57.5 → 57.5 | 20.0 → 20.3 → 20.3 | 8.6 → 8.4 → 8.4 |
| Left ¾ · R | 397.5 → 397.0 → 397.0 | 97.5 → 99.3 → 99.3 | -18.0 → -18.4 → -18.4 | 8.2 → 8.4 → 8.4 |
| Right ¾ · L | 396.5 → 395.9 → 395.9 | 97.5 → 102.5 → 102.5 | 16.0 → 16.5 → 16.5 | 7.0 → 7.2 → 7.2 |
| Right ¾ · R | 395.5 → 395.0 → 395.0 | 56.0 → 51.0 → 51.0 | -19.0 → -18.9 → -18.9 | 4.8 → 5.4 → 5.4 |
| Left profile | 399.0 → 400.4 → 399.0 | 59.4 → 62.7 → 62.9 | 13.0 → 12.0 → 12.9 | 7.7 → 7.2 → 7.2 |
| Right profile | 403.5 → 403.8 → 403.8 | 63.3 → 66.9 → 66.9 | -17.0 → -16.5 → -16.5 | 6.4 → 6.2 → 6.2 |

### Iris size and position

The pigment width comes from the dark mid-iris chord at luminance below 95/255. Height is the visible dark span at its midpoint, including the upper lid where the pigments meet. The horizontal centre runs from 0% at the left junction to 100% at the right. Vertical offset is measured down from the aperture centre in pixels. The original iris pigment and gaze stay on their existing surfaces.

| View · image side | Pigment width × height, px | Horizontal centre, % | Vertical offset, px |
| --- | --- | --- | --- |
| Front · L | 37.4 × 39.5 → 39.0 × 39.4 → 39.0 × 39.4 | 55.0 → 54.2 → 54.3 | -0.0 → -0.0 → -0.0 |
| Front · R | 37.3 × 39.6 → 37.3 × 39.5 → 37.3 × 39.5 | 45.8 → 45.7 → 45.6 | -0.1 → -0.0 → -0.0 |
| High front · L | 42.7 × 34.6 → 42.6 × 34.5 → 42.6 × 34.5 | 56.3 → 52.7 → 56.2 | 0.8 → 0.6 → 0.7 |
| High front · R | 43.0 × 34.8 → 43.0 × 34.7 → 43.0 × 34.8 | 43.6 → 46.2 → 44.0 | 1.0 → 1.0 → 1.0 |
| Left ¾ · L | 35.6 × 42.8 → 35.4 × 42.4 → 35.4 × 42.4 | 53.6 → 53.5 → 53.5 | -0.2 → -0.2 → -0.2 |
| Left ¾ · R | 39.2 × 44.9 → 38.6 × 44.5 → 38.6 × 44.5 | 41.1 → 41.2 → 41.2 | -0.6 → -0.7 → -0.7 |
| Right ¾ · L | 37.1 × 44.4 → 36.7 × 44.0 → 36.7 × 44.0 | 65.0 → 64.8 → 64.8 | -0.6 → -0.5 → -0.5 |
| Right ¾ · R | 31.6 × 42.9 → 31.1 × 42.5 → 31.1 × 42.5 | 56.3 → 55.9 → 55.9 | -0.6 → -0.7 → -0.7 |
| Left profile | 18.2 × 51.8 → 18.1 × 46.9 → 18.1 × 51.5 | 22.5 → 23.3 → 22.7 | -0.5 → 0.5 → -0.4 |
| Right profile | 15.1 × 44.4 → 15.1 × 43.8 → 15.1 × 43.8 | 89.5 → 89.3 → 89.3 | 0.3 → 0.3 → 0.3 |

## Blind comparisons

Maple and Alder received opposite model orders, with the approved drawing in the middle. The head plates used the whole head. The eye crops used fresh 2048 × 2048 renders and the drawings enlarged 2×. In every embedded control both candidate tiles had identical decoded pixel bytes. Each entry below lists Maple, then Alder, with confidence out of five.

| View | Whole head | 2× eye crop |
| --- | --- | --- |
| front | tie (4), tie (4) | tie (5), new (4) |
| high_front | new (4), new (5) | new (5), new (5) |
| q34_l | tie (4), tie (4) | tie (4), tie (4) |
| q34_r | tie (4), tie (4) | tie (4), tie (4) |
| profile_l | new (3), new (4) | new (4), new (5) |
| profile_r | tie (4), tie (4) | tie (5), tie (4) |

Whole heads received 4 wins, 0 losses and 8 ties. Eye crops received 5 wins, 0 losses and 7 ties. All 8 control decisions tied. Both readers preferred the high-front lashes and the left-profile upper lid at both scales. The front crop split between am80 and a tie. [Release votes](tmp/astra_max8/audit/final_votes.tsv) · [Reader observations](tmp/astra_max8/audit/final_reader_notes.md) · [Side key](tmp/astra_max8/audit/key.json)

Two stronger trials informed the selection. The first broad paint pass changed 38 pixels above the closed lids. Removing the trial’s moving-lid edits eliminated all 38. The next broad trial, am83, passed the canonical gates but lost both three-quarter crops with both readers. Its head tally was 2–0–10 and crop tally was 2–4–6, in wins–losses–ties order. It also repainted part of the inherited detached eye image at +48° in the guitar orbit. I removed those quarter and globe edits. [am83 votes](tmp/astra_max8/audit/am83_votes.tsv) · [am83 key](tmp/astra_max8/audit/am83_key.json)

The full-strength frontal paint on am86 won the front crop, but exceeded the per-view cap at **+0.001004** on front and **+0.000693** on frontal smile. Its panel returned 12 wins, 1 loss and 11 ties. The loss was a 2/5 preference for the old left three-quarter head on identical candidate pixels. All eight embedded control decisions tied in each panel. I retained high front and left profile, and blended both frontal corners at the same **35%** in premultiplied linear light. [am86 votes](tmp/astra_max8/audit/am86_votes.tsv) · [am86 key](tmp/astra_max8/audit/am86_key.json)

## Canonical and pixel gates

**Standing and guitar each passed 39/39 unmasked and 39/39 masked.** The largest AlexNet LPIPS rise was **+0.000205** on front. The largest VGG rise was **+0.000068**. Both stay inside +0.000500 on every view and in both modes. The table uses the canonical AlexNet metric. The score file includes absolute before/after values and signed differences for both networks, builds and mask modes. [All per-view scores](tmp/astra_max8/audit/scores.json)

| View | Standing raw, before → after (Δ) | Standing masked, before → after (Δ) | Guitar Δ raw / masked |
| --- | --- | --- | --- |
| front | 0.040612 → 0.040817 (+0.000205) | 0.040305 → 0.040510 (+0.000205) | +0.000205 / +0.000205 |
| q34_l | 0.054069 → 0.054069 (+0.000000) | 0.054069 → 0.054069 (+0.000000) | +0.000000 / +0.000000 |
| q34_r | 0.056586 → 0.056586 (+0.000000) | 0.056441 → 0.056441 (+0.000000) | +0.000000 / +0.000000 |
| profile_l | 0.096602 → 0.094661 (-0.001942) | 0.078725 → 0.076784 (-0.001942) | -0.001942 / -0.001942 |
| profile_r | 0.086825 → 0.086825 (+0.000000) | 0.069471 → 0.069471 (+0.000000) | +0.000000 / +0.000000 |
| q34_high | 0.056913 → 0.056913 (+0.000000) | 0.057127 → 0.057127 (+0.000000) | +0.000000 / +0.000000 |
| q34_low | 0.068680 → 0.068680 (+0.000000) | 0.068680 → 0.068680 (+0.000000) | +0.000000 / +0.000000 |
| high_front | 0.052501 → 0.049935 (-0.002566) | 0.052552 → 0.049994 (-0.002558) | -0.002566 / -0.002558 |
| front_blink | 0.050769 → 0.050769 (+0.000000) | 0.050737 → 0.050737 (+0.000000) | +0.000000 / +0.000000 |
| front_smile | 0.060411 → 0.060562 (+0.000151) | 0.060411 → 0.060562 (+0.000151) | +0.000151 / +0.000151 |
| front_sing | 0.073000 → 0.072998 (-0.000002) | 0.072965 → 0.072962 (-0.000002) | -0.000002 / -0.000002 |
| q34_smile | 0.065881 → 0.065881 (+0.000000) | 0.065921 → 0.065921 (+0.000000) | +0.000000 / +0.000000 |
| q34_sing | 0.084140 → 0.084140 (+0.000000) | 0.084140 → 0.084140 (+0.000000) | +0.000000 / +0.000000 |

All **57 frame comparisons** had **0 changed pixels outside their eye windows** and **0 below the collar** wherever the collar was in frame. Of the 13 canonical views per build, the changed-pixel counts are front **408**, high front **621**, left profile **290**, front smile **404**, and front sing **410**. The other eight had zero differences. Both builds gave the same counts. At 2× they were **1,606**, **2,581**, and **1,048** on front, high front and left profile. In the four standing full-body views, front / 24° / 85° / back changed **34 / 0 / 9 / 0** pixels. The seven active guitar views and nine playing-eye close-ups matched am60 over each complete frame. The inherited −35° and +48° playing-view artifacts remain visible. [Counts, fixed windows and collar rows](tmp/astra_max8/audit/pixels.json) · [Every changed pixel by row](tmp/astra_max8/audit/changed_runs.json)

The 0/25/50/75/100% closure sequence exposed **401/489**, **289/369**, **174/221**, **16/27**, and **0/0** bright sclera pixels on image left/right. The 75% and full closures matched om42a pixel for pixel. The canonical blink, frontal and three-quarter sing, and frontal and three-quarter smile ran with the original shape weights. There are zero below-eye changes in those expression frames. This release was checked in the project’s Godot renderer. The guitar test covers the authored static hold and the nine diagnostic cameras. [Blink counts](tmp/astra_max8/audit/blink.json)

## Rebuild and shirt merge

The edit changes four embedded eye images. Meshes, nodes, skin weights, morph targets, animations, materials and all original binary buffer bytes were verified against each starting GLB. The ears, hair, nose, garments, guitar and body follow their original geometry and paint. Both releases rebuild byte for byte. I also applied the same four final image hashes to local copies of round 7’s am70 standing and am70g guitar and verified the complete scene definitions and source buffer prefixes. The 39-cell scores above apply to the requested round-5-based deliveries. [Asset and shirt-merge verification](tmp/astra_max8/audit/asset.json) · [Drawing-based rebuild](tmp/astra_max8/paint.py) · [Work log](tmp/astra_max8/LOG.md)

From `work/max_r1/tmp/astra_max8/`, use the existing Max Python environment and a separate output path.

```bash
../../.venv/bin/python combine.py ../astra_max7/build/am70.glb build/am80_new_shirt.glb
../../.venv/bin/python combine.py ../astra_max7/build/am70g.glb build/am80g_new_shirt.glb
```
