# Max against the approved turnaround · 8 December 2026

**Current delivery is am31 standing and am49 playing.** The Round 2 eye measurements and blind results are below. [Newest comparison sheet](tmp/astra_max2/am_jade_sheet.jpg) · [Standing GLB](tmp/astra_max2/build/am31.glb) · [Guitar GLB](tmp/astra_max2/build/am49.glb)

**Round 1 baseline was am31 standing and am32 playing.** Both dark irises are visible in the guitar three-quarter view, and Max looks toward his fretting hand. The same body and shirt cap serve both poses. The guitar sits higher, its neck follows the angle in the drawing, and the picking cuff covers more of the forearm. The standing shoulder match varies by view. [Jade’s comparison sheet](tmp/astra_max2/am_jade_sheet.jpg) · [Standing GLB](tmp/astra_max2/build/am31.glb) · [Guitar GLB](tmp/astra_max2/build/am32.glb)

## Eyes and head

In ag14 the eye joints already pointed at the middle finger on the guitar neck. At the drawing’s three-quarter camera, a ray through the outer part of the pale socket misses the physical eye hemisphere. The pale area extends onto the painted socket behind it. The original 36.89° downward rotation takes the iris under the lower rim. A gaze sweep in the production lighting recovered only a displaced sliver. Moving the entire hemisphere brought the pigment back but exposed part of the eye through the temple in another view. [Gaze sweep](tmp/astra_max2/audit/am_probe.jpg) · [Isolated eye, lid and face surfaces](tmp/astra_max2/audit/bodylayers/) · [Socket ray test](tmp/astra_max2/am_surface.py)

The **Max Guitar Hold** clip activates two curved, eye-joint-bound iris surfaces carrying Max’s existing pigment, a sclera layer and two upper lids. The face and existing painted layers provide depth occlusion. The neutral shape weight is zero. The new aim is 34.96° down and 21.71° toward the fretting side, at the middle phalanx 0.499 m from the eye midpoint. Both lids partially cover the irises in the requested view. The exposed upper-lid edge is heavier than drawn, and in front the inherited painted eyes still read rounder and more open. Through the wider orbit, the older face cards also retain visible artifacts, especially at −35° and +48°. [Eye construction](tmp/astra_max2/am_cornea.py) · [Nine native eye views](tmp/astra_max2/audit/am32/eyes/)

A line through the middle of each three-quarter eye measures the dark iris. Width and center are percentages of the canthus-to-canthus distance. Center increases to the right in the image. The drawing supplies only 13–19 native pixels across these eyes, so differences near one percentage point carry little significance. [Sampling positions and threshold](tmp/astra_max2/am_eye_measure.py) · [Native measurements](tmp/astra_max2/audit/am_eyes.json)

| Three-quarter eye | Drawing | ag14 | am32 |
|---|---:|---:|---:|
| Near iris width | 31.5% | 0% | 34.6% |
| Far iris width | 39.3% | 0% | 40.1% |
| Near iris center | 74.8% | No dark crossing | 73.6% |
| Far iris center | 49.8% | No dark crossing | 51.0% |

The standing head reference uses the hair round’s archived ah02c score renders. That round rebuilt the same GLB bytes as ah10c, and its four ah10c body renders also match the archived standing comparisons byte for byte. [Hair round verification](ASTRA_HAIR_REPORT.md)

The new arm pose exposed a subtle coupling in the old rig. Some vertices at the edge of the neck carry small upper-arm weights. Two child joints now carry the extra playing rotation for the arms and sleeves. The head and upper neck still receive their original ag14 arm transforms, including those small weights. Both child joints rest at identity. I checked the exported glTF clip independently of the renderer’s shot settings. [Joint routing](tmp/astra_max2/am_arm_tracks.py) · [Exported animation and shared-shoulder verification](tmp/astra_max2/audit/am32_clip.json)

## Shoulders and sleeves

I raised the sewn sleeve cap slightly on the dressed ah10c body and shirt, kept its fabric pattern, and fitted a smooth displacement against the four registered standing views. The fit includes the two measured shoulder slopes and widths below the cap. The shirt has extra ease at the underarm and rounded cap edges. The dressed skin retracts just under the sleeve at the point where it previously showed through. The exported standing and playing garments use exactly the same rest positions throughout the shoulder. [Four-view comparison, drawing / ah10c / am31](tmp/astra_max2/audit/am31_shoulders.jpg) · [Shape fit](tmp/astra_max2/am_refit.py) · [Final deformation](tmp/astra_max2/am_selected.py)

The first cut produced a bump below the three-quarter shoulder. A later trial narrowed the appearance of the profile stripes but made the seam read lower, and reviewers usually preferred the original standing figure. Those trials informed the final higher cap and the decision to retain ah10c’s sleeve grain. [First comparison](tmp/astra_max2/audit/am11_blind/verdicts.json) · [Sleeve-grain comparison](tmp/astra_max2/audit/am23_blind/verdicts.json)

Each table entry below gives **drawing / ah10c / am31**. Spans are outside-to-outside in the registered body drawing, at rows 282 and 300. Slope uses the two fixed lateral stations on each side of the drawing. In profile, the forward station reaches the top of the measurement window. Sleeve-cap width is the distance from the outside of the shirt to the visible armhole at row 290. I traced that seam on the illustration and projected the garment panels for both models. [Measurements](tmp/astra_max2/audit/am_measurements.json) · [Cap-width method](tmp/astra_max2/am_caps.py)

| Standing view | Span at 282, px | Span at 300, px | Left slope, ° | Right slope, ° | Visible cap widths, px |
|---|---|---|---|---|---|
| Front | 228 / 229 / 227 | 236 / 233 / 237 | 28.3 / 24.8 / 28.3 | 28.3 / 23.6 / 26.0 | 26,26 / 47,48 / 46,47 |
| Three-quarter | 207 / 211 / 207 | 215 / 214 / 216 | 37.9 / 30.3 / 35.8 | 29.1 / 34.8 / 26.6 | 13,48 / 26,62 / 18,68 |
| Profile | 112 / 115 / 111 | 117 / 124 / 118 | 70.9 / 69.6 / 70.3 | 64.6 / 64.6 / 65.1 | 74 / 89 / 95 |
| Back | 225 / 229 / 225 | 235 / 235 / 236 | 28.3 / 22.3 / 27.1 | 28.3 / 22.3 / 27.1 | 31,32 / 38,39 / 35,38 |

All eight standing spans are within 1 px of the drawing. Both rear slopes come within 1.2°. The armhole remains the main mismatch. The near three-quarter sleeve panel is 20 px too wide, and profile shows 21 px too much sleeve. This is visible even though the overall depth in profile is within 1 px.

## Playing pose and contact

I exported ag14’s bone-relative pose, applied it to the new body, and retained the D-major fingering and pick pinch. I raised the guitar origin 19 mm and increased neck elevation 1.5°. The forearms and hands followed the instrument, with the picking elbow solved against the lower bout. Both rolled cuffs now span 61 mm along the forearm, up from 52 mm. Their end planes are perpendicular to the forearm. The upper strap follows ag14’s seated route over the new shirt and blends into the newly settled lower ribbon. A ray check across the width keeps the ribbon clear of the cloth. [Pose reapplication](tmp/astra_max2/am_play.sh) · [Strap fit](tmp/astra_max2/am_route.py) · [Hand and forearm close-ups](tmp/astra_max2/audit/am32/hands/)

Each entry gives **drawing / ag14 / am32**. The two guitar illustrations have independent crops. Shoulder widths are read 27 and 5 px above the V of the shirt in each crop. The picking sleeve width is measured at the lower station. Guitar height is the top of the larger wooden horn. The drawn elbow and cuff endpoints are hand estimates, with roughly 2–4 px uncertainty. [Guitar measurements](tmp/astra_max2/audit/am_measurements.json) · [Shoulder stations and cap widths](tmp/astra_max2/audit/am_posed_shoulders.json)

| Playing measure | Front | Three-quarter |
|---|---|---|
| Shoulder span 27 px above V, px | 222 / 238 / 223 | 210 / 234 / 214 |
| Shoulder span 5 px above V, px | 241 / 256 / 243 | 229 / 253 / 237 |
| Picking-side shoulder slope, ° | 25.9 / 21.5 / 21.5 | 25.9 / 33.7 / 32.5 |
| Picking-side sleeve-cap width, px | 34 / 68 / 63 | 41 / 78 / 75 |
| Picking cuff along the forearm, px | 30 / 16.5 / 21.8 | 32 / 21.4 / 29.0 |
| Upper horn height, image y | 197 / 223 / 210 | 200 / 222 / 211 |
| Fretboard rise, ° | 27.82 / 27.17 / 28.71 | 27.55 / 26.06 / 27.56 |
| Picking elbow, image (x, y) | (44,211) / (46.3,236.5) / (37.4,232.9) | (33,218) / (35.5,236.5) / (27.2,232.9) |

The picking elbow moved 16.1 mm outward and 6.5 mm upward. It remains 15 px below the drawn elbow in three-quarter and lands about 6 px too far outward. The front cuff still looks thin, and the front fretboard is 0.89° steeper than drawn. The stance and finger curl also differ visibly from the drawing.

| Physical check | ag14 | am32 |
|---|---:|---:|
| Index / middle / ring distance to assigned D-major strings | 0.26 / 0.04 / 0.16 mm | 0.26 / 0.04 / 0.16 mm |
| Fretting vertices inside board | 0 | 0 |
| Thumb / index minimum gap to pick face | 0.005 / 0.005 mm | 0.005 / 0.005 mm |
| Pick tip above strings | 1.09 mm | 1.09 mm |
| Pick drift, 2 s unpinned | 0.245 mm | 0.322 mm |
| Forearm gap to lower bout | 0.56 mm | 0.278 mm |
| Closest sampled strap clearance at left collar | 6.24 mm | 10.62 mm |
| Strap crossings against collar / whole shirt | 0 / 0 | 0 / 0 |
| Median strap gap over chest | 5.56 mm | 10.14 mm |
| Guitar origin / headstock displacement, 6 s unpinned | 1.02 / 0.88 mm | 1.46 / 1.04 mm |

Both pads retained the pick throughout the release. On the static blade, 253 thumb and 448 index samples fell within 0.5 mm of their respective faces. All 17,568 picking-hand surface samples cleared the instrument face. The string-aware Rapier release used a 3.6 kg guitar with zero grip springs. Final linear and angular velocities both reached zero. The revised ribbon clears the folded collar, with more daylight over the chest than ag14. The physics release uses the coarse strap chain. The separate collision test checks the actual exported webbing and clothing triangles. [Hand measurements](tmp/astra_max2/audit/am32_quality.json) · [Pick proximity](tmp/astra_max2/audit/am32_pick_surfaces.json) · [Pick release](tmp/astra_max2/phys/am32_pick_hold.json) · [Guitar release](tmp/astra_max2/phys/am32_string_release.json) · [Garment intersections](tmp/astra_max2/audit/am32_garments.json)

## Head gates and blind review

Both GLBs scored **39/39 unmasked and 39/39 masked**. Across all 13 canonical views, **zero pixels changed above either collar line** against the approved standing head. On the playing pose, returning am32 to ag14’s gaze and disabling the optical shapes reproduces every pixel above the collar across nine close-ups and seven playing cameras. Turning the correction on changes the eye regions. In the primary three-quarter close-up this accounts for 3,031 pixels. The full-body three-quarter render changes 137 pixels above the collar. [Standing gates](tmp/astra_max2/audit/am31_gates.log) · [Guitar gates](tmp/astra_max2/audit/am32_gates.log) · [Playing image differences by camera](tmp/astra_max2/audit/am32_playing_pixels.json)

I checked the active hold at ±5° of eye pitch and ±6° of eye yaw, in the drawing’s three-quarter, front and opposite three-quarter cameras. Both irises remain visible in the target view. Deliberately keeping the hold correction on during a sweep back to neutral takes the irises out of that aperture. The delivered animation enables it only for the fretting gaze. The standing model retains the original eyes throughout its turnaround and expression views. [Local gaze range](tmp/astra_max2/audit/am32_gaze_hold.jpg) · [Wider diagnostic sweep](tmp/astra_max2/audit/am32_gaze_sweep.jpg)

Two fresh readers received the same six comparisons with A and B swapped, plus one identical standing plate and one identical playing plate apiece. A third fresh reader saw only identical pairs. Each reader judged the drawing between the candidates at figure and detail scale. The two comparison readers tied all four embedded controls. The separate control reader tied all eight plates. [Blind packs](tmp/astra_max2/blind/) · [Votes, confidence and reasons](tmp/astra_max2/audit/am_blind_verdicts.json) · [Side assignments](tmp/astra_max2/audit/am_key.json)

| View | Flint | Willow |
|---|---|---|
| Standing front | am31, 3/5 | ah10c, 4/5 |
| Standing three-quarter | ah10c, 3/5 | ah10c, 4/5 |
| Standing profile | am31, 3/5 | ah10c, 3/5 |
| Standing back | ah10c, 2/5 | am31, 3/5 |
| Guitar front | am32, 4/5 | am32, 4/5 |
| Guitar three-quarter | am32, 5/5 | am32, 5/5 |

Both readers preferred the raised guitar in front and the readable gaze in three-quarter. The standing votes favored ah10c five to three. Both readers saw a straighter line from the near shoulder to the cuff on ah10c in three-quarter. I kept am31 for its four-view span and slope fit and the improvement it carries into the playing body. The near three-quarter sleeve still needs the most work.

A fresh replay from ah10c reproduced both published GLBs byte for byte. The model recipe uses the original hair renderer, the shared GPU yield wrapper and the existing no-focus Godot project. The blind plates contain only the approved concept drawings and local model renders. The binaries and review images are local. The recipe, measurements and report are the text deliverables in Git. [Rebuild script](tmp/astra_max2/am_rebuild.sh) · [Verification script](tmp/astra_max2/am_proof.sh) · [Final file hashes](tmp/astra_max2/audit/am_release.sha256)

## Round 2

**am49 clears the beige wedge in the near eye and the broken rim on the far eye in the guitar three-quarter view.** The front retains its continuous upper lash and dark irises. The sheet shows both views at 2× and 4×, with am32 and am49 at the same scale. Each crop comes from a full-frame Godot render at two or four times the original pixel dimensions. Camera target, yaw, orthographic size, lighting and pose match between builds. [Comparison sheet](tmp/astra_max2/am_jade_sheet.jpg) · [Native am32 frames](tmp/astra_max2/audit/am32/detail/) · [Native am49 frames](tmp/astra_max2/audit/am49/detail/)

### Diagnosis and repair

With gaze, lights and camera fixed, hiding am32’s fretting-lid strips removed the hard beige upper band. Hiding its corneal shell exposed the flat, skin-coloured socket backing behind part of the same opening. On the far eye, removing `Lower1` eliminated the outer crescent. Removing `Upper1` and the far fretting-lid tip eliminated the remaining spikes. The front uses a separate painted eye layer, which explains why the same pose had a much cleaner front view. These layer removals reproduced the defects independently of texture filtering or a change to gaze. [Layer isolation](tmp/astra_max2/audit/am40_ablation.jpg) · [Individual far-lid removals](tmp/astra_max2/audit/am46_probe.jpg)

Each eye now has a fitted quarter-view surface carrying the sclera, iris pigment and a tapered lash across the opening. Its depth follows the posed face and eye layers. The three overhanging surfaces at the far corner retract inside the head silhouette during the guitar hold. The original eye-bone aim toward the fretting hand stays in the clip. A trial gave the iris too much joint influence and pulled the lash into a V at ±5° of pitch. The final weighting pins the lid margin and canthi to the head while the iris interior follows the eye. Both irises remain visible through the tested ±5° pitch and ±6° yaw offsets. [Final gaze sweep](tmp/astra_max2/audit/am49_gaze.jpg) · [Surface construction](tmp/astra_max2/am42_eye.py) · [Far-corner adjustment](tmp/astra_max2/am47_canthus.py)

### Measurements

| Three-quarter measurement | Approved drawing | am32 | am49 |
|---|---:|---:|---:|
| Near sclera, mean sRGB | 233 / 217 / 206 | 226 / 202 / 185 | 236 / 225 / 216 |
| Near sclera, median red minus blue, 8-bit levels | 23 | 41 | 19 |
| Far rim, pixels beyond the one-pixel head-silhouette tolerance | No separate outer rim | 228 | 0 |
| Near iris, center along the Round 1 transect | 74.8% | 73.6% | 68.0% |
| Far iris, center along the Round 1 transect | 49.8% | 51.0% | 50.2% |

The model sclera sample covers the same 23 × 9 pixels directly under the near upper lid. All 207 pixels had the same flat beige value in am32. The approved drawing sample covers 5 × 2 pixels at the corresponding location. The far-rim count uses the body-only silhouette with a one-pixel dilation, measured inside the far temporal corner. Iris centers use the original canthus-to-canthus transects. The near iris sits about seven percentage points farther left along that transect than in the drawing. The front opening also remains rounder than drawn. [Sclera, silhouette and image differences](tmp/astra_max2/audit/am49_round2_measurements.json) · [Iris transects](tmp/astra_max2/audit/am49_iris.json)

### Gates and blind review

The standing GLB is the original am31. All four newly rendered standing turnarounds match Round 1 across the entire frame. Standing and guitar each passed **39/39 unmasked and 39/39 masked**, with **0 pixels changed above either collar line** in all 13 canonical views. In the active guitar hold, the front and three-quarter close-ups have zero changed pixels outside the two eye regions. Their full-figure frames differ from am32 by 45 and 391 pixels, respectively, all at the eyes. The original joints, guitar-pose tracks, body, shirt, hands, strap and instrument payloads match am32. I checked the seven playing cameras and nine diagnostic eye views. The inherited side-view limitations at −35° and +48° remain visible. [Fresh standing gates](tmp/astra_max2/audit/am40_standing_gates.log) · [Guitar gates](tmp/astra_max2/audit/am49_gates.log) · [Nine eye views](tmp/astra_max2/audit/am49/eyes/) · [Asset verification](tmp/astra_max2/am49_verify.py)

| Blind eye row | Linden | Mica |
|---|---|---|
| Three-quarter | am49, 5/5 | am49, 5/5 |
| Front | am49, 4/5 | am49, 3/5 |
| Identical pair | Tie, 5/5 | Tie, 5/5 |

The fresh readers saw opposite A/B assignments. Both cited the clean scleral wedge in three-quarter and the continuous far upper lid in front. The independent control reader tied all three identical pairs. A rebuild from am32 reproduced the published am49 GLB byte for byte. [Blind packs](tmp/astra_max2/blind/am49/) · [Verdicts](tmp/astra_max2/audit/am49_blind_verdicts.json) · [Side assignments](tmp/astra_max2/audit/am49_blind_key.json) · [Round 2 rebuild](tmp/astra_max2/am49_rebuild.sh) · [Current release hashes](tmp/astra_max2/audit/am49_release.sha256)
