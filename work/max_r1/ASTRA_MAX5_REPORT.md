# Max turnaround, round 5

**Release: om42a standing and am60 playing.** The guitar model now carries the standing hand, forearm and cuff proportions with a re-solved static D-major hold. Both geometric sleeve cuts and the collar-leaf adjustment lost their blind comparisons.

[Standing GLB](tmp/astra_max5/build/om42a.glb) · [Guitar GLB](tmp/astra_max5/build/am60.glb) · [Drawing versus newest sheet](tmp/astra_max5/am_jade_sheet.jpg) · [Work log](tmp/astra_max5/LOG.md)

## Guitar hands, forearms and cuffs · am60

I applied om42a’s 0.92 hand scale, 10% radial forearm gain and 7% length increase directly to am59. In the playing pose I re-solved both elbows and wrists, fitted the three D-major finger pads on the actual weighted skin triangles, and rebound the rigid pick at its original size and playing position. The initially resized arm cut into the lower bout. A 3° elbow swivel cleared it while preserving the grip. [Build](tmp/astra_max5/rebuild.sh) · [Hold fit](tmp/astra_max5/hold.py)

These are projected pixels in the same 500 × 470 torso crops used on the review sheet. Hand length runs from wrist to farthest visible digit, including the thumb. Forearm width samples exposed skin halfway from cuff to wrist. Drawing landmarks carry several pixels of uncertainty, especially where the guitar hides the fretting wrist. [Landmark overlay](tmp/astra_max5/audit/measure_play_landmarks.png) · [Method and data](tmp/astra_max5/measure_play_notes.md)

| Guitar measurement, px | Drawing | am59 | am60 |
|---|---:|---:|---:|
| Front picking hand | 72 | 67 | 61 |
| Front picking forearm | 32 | 26 | 28 |
| Front fretting hand | 67 | 64 | 59 |
| Front visible fretting forearm | 29 | 16 | 25 |
| Three-quarter picking hand | 78 | 61 | 56 |
| Three-quarter picking forearm | 32 | 25 | 27 |
| Three-quarter fretting hand | 58 | 64 | 58 |
| Three-quarter visible fretting forearm | 19 | 27 | 29 |

Both picking forearms moved closer. The picking hand was already short in projection and became shorter in both views. The three-quarter fretting hand reached the drawn length. Both physical cuff spans increased from 61.00 to 65.27 mm.

**Blind verdict.** One fresh reader preferred am60 on all four comparisons at confidence 2–3/5, citing the wrist angle, rolled cuff and grouping of the picking fingers. The other tied all four. At figure scale the result was 2 wins and 2 ties. The hand close-ups also had 2 wins and 2 ties. All four identical controls tied. The drawing sat in the middle, and the readers received opposite side assignments. [Reader 1](tmp/astra_max5/audit/measure_play_mica_verdict.txt) · [Reader 2](tmp/astra_max5/audit/measure_play_reed_verdict.txt) · [Key](tmp/astra_max5/audit/measure_play_key.json)

| Exported hold check | am59 | am60 |
|---|---:|---:|
| Index / middle / ring string distance, mm | 0.26 / 0.04 / 0.16 | 0.11 / 0.02 / 0.12 |
| Fretting vertices inside board | 0 | 0 |
| Nearest sampled forearm–lower bout distance, mm | 0.278 | 0.568 |
| Minimum signed axial forearm clearance, mm | 0.425 | 0.975 |
| Shirt / strap intersecting triangle pairs | 0 | 0 |
| Collar / strap sampled clearance, mm | 10.92 | 10.54 |
| Free pick displacement at 2 s, mm | 0.322 | 0.435 |
| Unpinned guitar origin / headstock displacement at 6 s, mm | 2.25 / 2.81 | 1.72 / 2.86 |

The back of the guitar sits 2.50 mm off the torso. The re-solved guitar seat returned the same center to within 0.000001 mm. Thirteen of 160 ribbon sections needed more than 0.1 mm of additional lift, peaking at 1.15 mm. The exact triangle check covers the exported garment and strap. The six-second 3.6 kg dynamics test uses the existing coarse chain and ends at zero linear and angular speed. Both pick faces have 0.005 mm minimum sampled pad clearance. The solved pick and strap coordinates agree with the exported meshes to within 0.001 mm. All six leg and foot rotation tracks are byte-identical to am59, and both ankle displacements are zero. This round tested a static chord. [Contacts](tmp/astra_max5/audit/am60_quality.json) · [Garments](tmp/astra_max5/audit/am60_garments.json) · [Prop verification](tmp/astra_max5/audit/am60_prop_check.json) · [Animation verification](tmp/astra_max5/audit/am60_clip.json)

**am60 head gates.** 39/39 raw and 39/39 masked, with zero pixels changed above either collar line in all 13 canonical and seven playing views against am59. [Canonical](tmp/astra_max5/audit/am60_canonical_pixels.json) · [Playing](tmp/astra_max5/audit/am60_playing_collars.json)

## Sleeve re-cut

The first cut split 158 source triangles along a new armhole. It kept the underarm join and tangent on the original seam, flattened the front cap by up to 2.43 mm, and gave the two fabric panels separate UV charts from one posed-space stripe field. Stripe phase was anchored on both banks. Both readers preferred the starting build across all six figure plates and all six close-ups. They saw doubled stripes at the crown and a chevron above the underarm. All four identical controls tied. [Geometry](tmp/astra_max5/sleeve_cut.py) · [Phase solve](tmp/astra_max5/sleeve_phase.py) · [First trial plates](tmp/astra_max5/blind/am61)

The second cut (am62 standing, am62g playing) kept the measured sleeve stripes up to the cut and extended the torso phase to the opposite bank. The gradient residual dropped from 0.270 to 0.030 stripe cycles. The cap flattened by up to 3.47 mm. Corresponding seam edges coincided in both poses on both cuts. The armhole still read as a pointed flap on the picking shoulder. One reader preferred the second cut on the two back plates at confidence 2/5. The other chose the originals throughout. Combined results were **0–24** for the first cut and **2–22** for the second. All eight controls tied. Sleeve work stopped after the second loss. [Second trial plates](tmp/astra_max5/blind/am62) · [Geometry log](tmp/astra_max5/sleeve_log.md)

| Cap width, px | Drawing | Starting build | am61 | am62 |
|---|---:|---:|---:|---:|
| Standing front, left / right | 26 / 26 | 46 / 47 | 30 / 31 | 27 / 27 |
| Standing three-quarter, left / right | 13 / 48 | 20 / 67 | 11 / 45 | 10 / 40 |
| Standing profile | 74 | 93 | 78 | 73 |
| Standing back, left / right | 31 / 32 | 35 / 38 | 31 / 34 | 30 / 34 |
| Playing front, picking side | 34 | 61 | 43 | 43 |
| Playing three-quarter, picking side | 41 | 72 | 51 | 50 |

All eight standing spans at rows 282 and 300 exactly matched om42a on both trials. Front measured 227/237 px, three-quarter 207/214, profile 111/118 and back 225/236.

The new and original seam curves share a stationary underarm region in the construction. After triangulation, the first departing edge still changes direction relative to the old seam by up to 4.13° on am61 and 3.13° on am62. The zero edge gap verifies that the panels meet. The tangent and stripe measurements explain why the joins can still look pinched.

## Collar leaves · am63 / am63g

The experiment turned the free front leaves inward by up to 13.75° and lifted their tips by up to 5 mm. It changed positions and normals on 169 collar vertices. The sewn stand stayed anchored. Every other geometry buffer, material and animation matched its input. I tested it independently on om42a standing and on the refitted am60 playing hold. [Collar edit](tmp/astra_max5/collar.py) · [Payload check](tmp/astra_max5/leaf_proof.py)

| Registered measurement, px | Drawing | Before | After |
|---|---:|---:|---:|
| Three-quarter opening at row 215 | 46 | 52 | 52 |
| Row 220 | 42 | 55 | 55 |
| Row 225 | 39 | 53 | 53 |
| Row 230 | 36 | 52 | 52 |
| Row 235 | 34 | 49 | 49 |
| Profile front edge x at row 230 | 870 | 882 | 870 |

The edge reached the drawn profile coordinate. In the close-up, the tips projected forward under the chin, and the three-quarter opening retained its former width. Both readers preferred the original on ten plates and tied the two back views. Combined result **0–20, four ties**, with all four identical controls tied. The original’s outward points and smoother fold read closer in both poses. I dropped the tag after this single trial. [Measurements](tmp/astra_max5/audit/am63_measures.json) · [Blind plates](tmp/astra_max5/blind/am63)

## Release verification

Both selected GLBs reproduced byte for byte. Rebuilding standing from am50s also reproduced Opus’s om42a file directly. The final sheet uses the same 2176 × 3416 layout as round four. The four 2× and 4× guitar eye frames on the sheet match am59 pixel for pixel. [Build script](tmp/astra_max5/rebuild.sh) · [Release checks](tmp/astra_max5/proof_release.sh) · [SHA-256 hashes](tmp/astra_max5/audit/release.sha256)

The two hand-reader decks, two sleeve trials and collar trial contained 16 identical-pair controls in total. All 16 tied. The underarm, collar-point spread and projected picking-hand length are still visible differences from the drawing.

All eight reviewed builds scored **39/39 unmasked and 39/39 masked**. The 13 canonical views of each build had **zero changed pixels above either collar line** against its starting asset. All four experimental playing builds also preserved the area above the collar in the seven active-hold cameras. [Gate results for every build](tmp/astra_max5/audit/release_gates.json)
