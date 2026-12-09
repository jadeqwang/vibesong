# Max round 9 · Collared button-down

The standing and playing exports retain the approved round-7 sleeves, caps, cuffs and elbow folds, with round-8 eyes. Max now wears a folded collar on a separate stand. The fronts overlap and fasten with six modelled four-hole buttons, including the open neck button. [Drawing and model sheet](tmp/astra_max9/am_jade_sheet.jpg) · [Standing GLB](tmp/astra_max9/build/am90.glb) · [Guitar GLB](tmp/astra_max9/build/am90g.glb)

## Fit against the drawing

All image measurements use the fixed standing registrations on the 1536 × 1024 turnaround. Opening depth is the vertical distance from a common horizontal through the drawn front fold ends (row 240 in front, 232 in three-quarter) to the lowest connected neck-skin pixel. I used the same RGB threshold on all three images. Point length is the projected straight chord from each fold end to its free point. Spread is horizontal tip-to-tip distance. The drawing landmarks and the historical placket edges have approximately 2 px tracing uncertainty. [Measurement code](tmp/astra_max9/measure.py) · [Landmarks, rows and button centres](tmp/astra_max9/audit/measurements.json)

| Registered measurement | Drawing | eyes_am70 | am90 |
|---|---:|---:|---:|
| Opening depth, front / three-quarter, px | 48 / 44 | 40 / 48 | 33 / 40 |
| Front point chords, image left / right, px | 31.1 / 31.8 | 38.9 / 39.2 | 37.6 / 36.9 |
| Front tip spread, px | 107 | 95.2 | 109.6 |
| Three-quarter point chords, left / right, px | 25.1 / 31.1 | 41.7 / 34.7 | 35.6 / 35.5 |
| Three-quarter tip spread, px | 88 | 86.7 | 99.8 |
| Front placket width near row 380, px | ≈13 | ≈12 | 11.7 |
| Buttons, closed + open | 5 + 1 | 5 + 0 | 5 + 1 |
| Mean closed-button spacing, front, px | 44.8 | 43.8 | 44.7 |

The original exposed skin already ended 8 px higher than the front drawing. Its opening ended 4 px lower in three-quarter. The new cut follows Jade’s shallower-opening direction in both views. It ends 15 px above the drawn front apex and 4 px above the three-quarter apex. The front point spread is within 3 px of the drawing. The oblique spread is about 12 px wider.

## Construction and guitar hold

The standing fit uses two collar plies with 1.45 mm nominal separation, a closed free edge, a curved roll and pointed ends. The grain crosses the back neck and turns down the front points. The 21.5 mm closed front facings overlap by 19.6 mm and turn back 2.1 mm at the edge. The 10.6 mm buttons have bevelled rims, recessed caps, four through-bores and crossed thread. Each buttonhole pierces both facing plies and has a stitched lip. The patch has a free upper lip, edge thickness and stitched sides. The curved stitched back yoke meets the vertical back stripes, and the existing shirttail has a turned-under edge. The GLB retains 4,352 original drawn-shirt triangles, including the approved sleeve construction. The replacement pieces add 33,300 triangles. Every original shirt vertex and attribute survives verbatim in the prefix of its accessor. [Pattern and tailoring](tmp/astra_max9/tailoring.py) · [Buttonholes](tmp/astra_max9/eyelets.py) · [Button seating](tmp/astra_max9/seat_buttons.py) · [Guitar payload proof](tmp/astra_max9/audit/am90g_proof.json)

The six buttons and their thread are original project geometry. The inherited garment is MakeHuman’s *male_casualsuit03*. Its installed material header records the September 2020 CC0 1.0 release by Data Collection AB, Joel Palmius and Jonas Hauquier. [Asset credit](../../docs/credits_models.md)

Each export passed the exact triangle checks at 325 sampled poses. These comprise 289 standing-to-project-pose samples and 36 additional pitch/yaw/roll combinations from standing and the D hold. Each added garment piece cleared the body, neck and jaw meshes. In the exported D hold the entire visible shirt and strap have **0 intersecting triangle pairs**. Minimum sampled collar-to-strap distance is **5.73 mm**, compared with **10.54 mm** in round 7. The round-9 distance uses collar and stand vertices plus 25,000 seeded surface samples. The round-7 measurement used the strap-side leaf. Each button also cleared the facing triangles in the ten project poses. Continuous motion between samples and other choreography remain untested. [Standing contacts](tmp/astra_max9/audit/am90_fit.json) · [Playing contacts](tmp/astra_max9/audit/am90g_fit.json) · [Button fit](tmp/astra_max9/audit/am90g_button_fit.json)

| D hold or release | Round 7 | Round 9 |
|---|---:|---:|
| Index / middle / ring pad to string, mm | 0.11 / 0.02 / 0.12 | 0.11 / 0.02 / 0.12 |
| Fretting vertices inside board | 0 | 0 |
| Closest forearm-to-bout / minimum axial gap, mm | 0.568 / 0.975 | 0.568 / 0.975 |
| Unpinned pick displacement at 2 s, mm | 0.435 | 0.435 |
| Unpinned guitar origin / headstock at 6 s, approved supports, mm | 1.72 / 2.86 | 1.72 / 2.86 |
| Origin / headstock with regenerated round-7 cells and route, mm | 1.91 / 2.79 | 1.91 / 2.79 |

The guitar GLB declares the approved skinned garment collision surface in the MaxShirt mesh extras under `vibesongHoldSurface`. Its accessors reference original bytes already in the file. Extracting this surface reproduced the complete round-7 physics inputs and both release trajectories exactly. The guitar pose, strap mesh and all 65 animation channels are unchanged. [Collider storage and extraction](tmp/astra_max9/hold_proxy.py) · [Physics equality check](tmp/astra_max9/hold_authoritative.sh) · [Release results](tmp/astra_max9/audit/hold_proxy.log)

A diagnostic that discards the declared collider and generates a new strap route and support cells from the visible folds, pocket and buttons moves the origin / headstock **39.65 / 78.23 mm** at 6 s. That workflow fails the hold target. Keeping the fixed supports and chain but substituting visible triangles for the strap-contact surface gives **1.72 / 2.85 mm**. Consumers that regenerate physics from render geometry must select the declared surface to reproduce the published hold. [Visible-surface stress tests](tmp/astra_max9/audit/hold.log)

## Blind comparison

Two fresh readers each saw 16 comparisons and two hidden controls. The drawing was always in the middle. A and B swapped for every plate between readers. The controls contained byte-identical decoded candidate panels. The questions were “Which reads as a real collared button-down shirt?” and “Which matches the drawing?” [Blinding and pixel check](tmp/astra_max9/review.py) · [Side key](tmp/astra_max9/audit/blind_key.json) · [Reader 1](tmp/astra_max9/audit/reader1.tsv) · [Reader 2](tmp/astra_max9/audit/reader2.tsv)

| Final plates | Realism, am90–start | Drawing match, am90–start |
|---|---:|---:|
| Standing front, figure / collar / closure | 6–0 | 6–0 |
| Standing three-quarter, figure / collar / closure | 6–0 | 6–0 |
| Standing profile, figure / collar / closure | 6–0 | 3–3 |
| Standing back, figure / collar / yoke | 6–0 | 6–0 |
| Guitar front, figure / collar and closure | 4–0 | 4–0 |
| Guitar three-quarter, figure / collar and closure | 4–0 | 4–0 |
| **Total** | **32–0** | **29–3** |

Both readers tied both controls on both questions. Both preferred the starting shirt’s flatter chest on the profile pocket close-up. One also preferred its profile at figure scale. Both chose the new profile collar close-up. An earlier independently judged cut scored 32–0 for realism and 31–1 for fidelity. A later magnified inspection showed that the facing partly covered two lower buttons. The final six rigid buttons follow the local facing slope and clear it in all ten tested project poses. The table grades that correction. [Final decoded votes](tmp/astra_max9/audit/judging.json) · [Earlier decoded votes](tmp/astra_max9/audit/first_judging.json)

## Head, eyes and rebuild

The facial blend-shape check sampled both drawn singing expressions, both smiles and the full jaw-open shape at nine strengths, in standing and D. All 90 checks per export returned zero collar-to-face intersections. [Standing jaw](tmp/astra_max9/audit/am90_jaw.json) · [Guitar jaw](tmp/astra_max9/audit/am90g_jaw.json)

A separate standing textile check found ten intersecting triangle pairs within the image-right leaf’s returned lower ply and edge strips. In the guitar D pose there are 108 and 97 internal pairs in the image-left and image-right leaves, and 16 left stand-to-leaf contacts. Most involve a returned ply and an edge strip. The visible shirt still clears the strap, neck and jaw. Full cloth-versus-cloth self-contact across motion was not certified. [Internal leaf check](tmp/astra_max9/audit/internal_leaf.json)

Both exports score **39/39 unmasked and 39/39 masked**. All published round-8 eye windows are pixel-identical across the canonical frames of both rigs, the doubled eye views, blink sequence, playing eyes, active hold and figure views. [Scorer cells](tmp/astra_max9/audit/head_scores.txt) · [Eye and collar-line counts](tmp/astra_max9/audit/pixels.json)

The table counts decoded RGB pixels. A raised collar can cover skin visible in the start, and a lowered edge can uncover it. The final column counts changed pixels above the lower of the two collar lines that cannot be accounted for by the independent collar-removal renders.

| Frames | Above starting collar | Above release collar | Above either line outside the collar effect |
|---|---:|---:|---:|
| Standing, 13 canonical | 867 | 12 | 0 |
| Guitar, 13 canonical | 867 | 12 | 0 |
| Active D hold, 7 | 160 | 0 | 0 |

The active-hold collar-removal render confirms the changed pixel at (403, 87) in mt_q24_fret_side. It sits one pixel beyond the legacy dilated garment-ID mask. The exact coordinate files use a top-left origin. Each row lists half-open integer x intervals as consecutive start/end pairs. The first file identifies every changed pixel above each collar line by camera. The second identifies every changed pixel attributable to the collar in the whole frame. I rendered both versions again with only the stand and leaves removed, then intersected the observed before/after changes with pixels affected by either removal. The third file includes the other shirt changes in the frame. [Above-line coordinates](tmp/astra_max9/audit/above_collar_runs.json) · [Collar coordinates](tmp/astra_max9/audit/collar_frame_runs.json) · [Complete head-frame coordinates](tmp/astra_max9/audit/head_frame_runs.json) · [Counts by camera](tmp/astra_max9/audit/collar_pixels.json)

A separate rebuild reproduced both GLBs byte-for-byte. The final blind plates used the delivered bytes and survived a decoded identical-control check before grading. The local GLBs, sheet and rendered plates are excluded from the text-only commit. [Rebuild](tmp/astra_max9/build.sh) · [Verification](tmp/astra_max9/verify_release.sh) · [Release hashes](tmp/astra_max9/audit/release.sha256) · [Independent rebuild hashes](tmp/astra_max9/audit/rebuilt.sha256)
