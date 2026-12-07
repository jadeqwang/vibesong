# Jade’s profile eyes · aJ21

6 December 2026 · Candidate for Opus to judge against r33x6. The 39-cell metric passes **39/39** on both builds. The largest full-face Alex LPIPS increase is **+0.000312** on the left profile, within the +0.002 allowance. The right profile improves by 0.000270. At eye scale, both profiles improve. The blind verdict is pending.

[Worst angles and identified surfaces](tmp/astra_lid/metric/aJ21/worst_angles.jpg) · [Handover and blink sequence](tmp/astra_lid/metric/aJ21/handover_blink.jpg) · [Left, open](tmp/astra_lid/metric/aJ21/dense/L_open.jpg) · [Right, open](tmp/astra_lid/metric/aJ21/dense/R_open.jpg) · [Left, blink](tmp/astra_lid/metric/aJ21/dense/L_blink.jpg) · [Right, blink](tmp/astra_lid/metric/aJ21/dense/R_blink.jpg)

Each dense sheet pairs r33x6 on the left with aJ21 on the right at pitch −15°, 0°, and +15°. Each tile is a native Godot close-up at twice the linear pixel density of the 1024 head framing. There are 21 yaw samples from 74° through 100°, with at most 2° between samples, on both orbits and in both poses. The [lossless baseline](tmp/astra_lid/aJ0/) and [candidate frames](tmp/astra_lid/aJ21/) include fractional yaw and intermediate closure tests.

## What changed

| Symptom | Identifying evidence on r33x6 | Correction |
|---|---|---|
| Stepped temporal lid at 77–83° | At R80°, pitch 0°, close-up pixel (195,98) lands on Body triangle 1610, UV (0.40321,0.31000). Cards-off retains the tooth. The globe lies behind it. | Offset a small neighborhood of near-side Body vertices in head space, along the width and depth of the opening. Ease with yaw and closure so the correction follows the open rim. |
| Fine horizontal line at the nasal boundary | At R80° the green channel at (267,102) falls to 109. Hiding the cards restores it to 177. The adjacent rays cross three-quarter-card pigment over lining triangle 1637 and cheek-side Body triangle 1598. | Trim pigment on the three-quarter card where it passes across the nasal corner. Leave the adjacent upper lash intact. |
| Pale profile flap and dark iris bracket | At R98°, (232,110) resolves to lining triangle 1682, UV (0.09843,0.94954). At (228,122), the ray meets four folded profile-card triangles, 20884, 20885, 20886 and 20888. | Limit depth slope in the authored plane of each side card. That draws the iris once in profile and keeps the socket wall behind it. A bounded socket tone softens the remaining skin crease. |
| Yellow or warm fleck | Two distinct sources. In a controlled replay the old r32 gain produces yellow dots on Body 1604, including R83° (266,59), UV (0.45028,0.35889). That gain is off on the pin. At R98° a separate warm dot on the pin resolves to side-card triangle 21228, UV (1.99126,0.58132), with 78 connected atlas texels above half opacity. | Keep the old gain disabled. Remove the disconnected pigment island and its soft fringe from the side atlas. The original report supplied no pixel coordinate, so these are the two localized observations. |
| Glossy sphere and blink | The upper sclera lacked a lid-contact shadow on the profile card. Partway through a blink the pin loses its drawn iris. At full blink its front-facing lash card projects off the lid, identifiable in cyan in the surface probe. | Shade the drawn sclera under the upper lid, preserving iris and catchlight. Hold iris UVs still during closure and animate the aperture and a single lash brush toward a meeting line fit to the posed Body. Match the two brush endpoints and its centerline across yaw at full closure. |
| Extra iris at 84° | At the original card switch the native and drawn irises can both be visible. Broadening the fade revealed a second native iris on the left at 85°. | Register the profile eye to the native eye using center and parallax measured at three pitches. Fit a second small 3D displacement field to the lid, wing and iris using optical flow between forced-side and forced-native Godot renders. Back the exposed near globe with lid tone and transition across the eye. |

[Posed rays and UVs](tmp/astra_lid/picks.log) · [Speck on/off picks](tmp/astra_lid/speck.log) · [Gain control](tmp/astra_lid/speck_control.jpg) · [Surface-ID renders](tmp/astra_lid/id/) · [Cards-off renders](tmp/astra_lid/off/)

At 80°, forcing either eye representation on gives a direct transfer check. Across both sides and all three pitches, the full-blink lash centerline mismatch fell from 5.67–9.97 pixels to 0.58–1.45 pixels RMS in the 2× crop. The open-eye crop mismatch fell at all six cameras. At pitch 0°, mean absolute channel difference fell from 23.61 to 12.66 on the left and 28.92 to 16.29 on the right. These measurements isolate registration. They compare the pre-fit and final side card to the same native rendering. [Transfer measurements](tmp/astra_lid/metric/aJ21/transfer_fit.json)

## Regression

The baseline and candidate used the same shot list, settings and viewport, rendered seconds apart for each group. The unmodified r33x6 project reproduced the baseline in the patched project pixel-for-pixel in all **321** checked stills. The two blink entries below use distinct repository shot recipes. LPIPS is Alex and lower is better.

| Full face and expression | r33x6 | aJ21 | Change |
|---|---:|---:|---:|
| neutral · front | 0.029226 | 0.029226 | +0.000000 |
| neutral · q34 l | 0.037072 | 0.037072 | +0.000000 |
| neutral · q34 r | 0.038970 | 0.038970 | +0.000000 |
| neutral · profile l | 0.045605 | 0.045918 | +0.000312 |
| neutral · profile r | 0.069213 | 0.068943 | -0.000270 |
| neutral · q34 high | 0.057119 | 0.057119 | +0.000000 |
| neutral · q34 low | 0.056629 | 0.056629 | +0.000000 |
| neutral · high front | 0.041875 | 0.041875 | +0.000000 |
| neutral · front blink | 0.032249 | 0.032249 | +0.000000 |
| expr · front blink | 0.023639 | 0.023639 | +0.000000 |
| expr · front smile | 0.056926 | 0.056926 | +0.000000 |
| expr · front sing | 0.058546 | 0.058546 | +0.000000 |
| expr · front surprised | 0.057972 | 0.057972 | +0.000000 |
| expr · q34 smile | 0.074718 | 0.074718 | +0.000000 |
| expr · q34 sing | 0.071733 | 0.071733 | +0.000000 |

| Eye region | r33x6 | aJ21 | Change |
|---|---:|---:|---:|
| eye front | 0.080214 | 0.080214 | +0.000000 |
| eye q34 l | 0.111598 | 0.111598 | +0.000000 |
| eye q34 r | 0.164475 | 0.164475 | +0.000000 |
| eye2 front | 0.081305 | 0.081305 | +0.000000 |
| eye2 q34 l | 0.160776 | 0.160776 | +0.000000 |
| eye2 q34 r | 0.134686 | 0.134686 | +0.000000 |
| peye profile l | 0.379515 | 0.377254 | -0.002261 |
| peye profile r | 0.368120 | 0.364721 | -0.003399 |

Eye scores use the repository’s solved region cameras and cached drawn-reference crops. Both builds use the same 256-pixel resampling and local registration. There is no drawn reference at each intermediate orbit angle.

The expression sweep covers blink, smile, sing and surprise at all eight head cameras. All 24 non-profile frames are pixel-identical. The eight profile expression frames differ around the eyes. The six expression shots with scored drawings are pixel-identical. The 60–66° far-eye sweep was also checked in one-degree steps on both sides. Its largest change is 15 pixels above two channel levels at R66°. The existing far-eye handover remains a separate visual issue.

[39-cell scorer output](tmp/astra_lid/metric/aJ21/neutral.log) · [Neutral cells](tmp/astra_lid/metric/aJ21/neutral.json) · [Expression cells](tmp/astra_lid/metric/aJ21/expr.json) · [Eye scores](tmp/astra_lid/metric/aJ21/eyes.json) · [Per-shot changed-pixel counts and bounds](tmp/astra_lid/metric/aJ21/pixel_regression.json)

## Recipe and review

Use [aJ21.glb](tmp/astra_lid/aJ21.glb), [its look](tmp/astra_lid/aJ21_look.json), the four eye data textures beside it, and the [isolated runtime](tmp/astra_lid/godot/). The GLB contains the re-draped eye-card mesh, atlas correction and four relative lash keys. Both GLBs contain 147,872 triangles. A buffer-by-buffer comparison found changes only to the existing Lash position buffer and its atlas, plus four new Lash morph buffers. Ear and hair geometry retain their pinned bytes, and the candidate introduces no pore texture. [GLB audit](tmp/astra_lid/metric/aJ21/glb_audit.json)

The viewer and three shader changes are available as a [single patch](tmp/astra_lid/runtime.patch). The base is the delivered r33x6, whose upstream recipe is [r33 lead](tmp/r33_lead/recipe.sh).

From the repository root, run `bash work/jade_r15/tmp/astra_lid/recipe.sh aJreview` to build a new private directory. Choose a fresh aJ-prefixed leaf on subsequent runs. Two 512 × 192 data textures store bounded vertex displacements in metres. The open field fits the iris and lid features. The closed field fits the centerline and endpoints of the existing lash at three pitches. Both were fit from local renders with [flowfit.py](tmp/astra_lid/flowfit.py). The recipe installs these two frozen displacement fields, validates its base, creates its own Godot copy, regenerates the GLB and eye textures, and writes the matching look. Select the resulting GLB/look/runtime together. Select the pinned r33x6 tuple to return to baseline. The verified [rebuild](tmp/astra_lid/aJreplay21/) reproduced the candidate GLB and texture hashes, and all three replay stills matched with identical shot order. Production delivery is left to the coordinator after judging.

Assign the two [blind packets](tmp/astra_lid/metric/aJ21/blind_s641209/) to independent judges, one packet each. Each contains 24 states, with 12 candidate-A and 12 candidate-B positions. Every state appears in the opposite position in the other packet. Panel pixels were checked after reversal. The mix includes R83° at all three pitches, full and partial closure, both drawn profiles, two three-quarter drawing controls and two six-frame handovers. Use the [coordinator key](tmp/astra_lid/metric/aJ21/blind_s641209_KEY.json) only after collecting picks. Score wins in both orders per state, allow ties, and discard a judge who chooses one position more than 70% of the time or reports picks from memory.

## Remaining visual judgment

The two drawings still have different lash thickness and iris shapes. The final three-pitch fit substantially reduces the vertical cut that aJ16 showed at R80°. The residual change in lash texture and iris width at 79–81° is most legible in the fractional-angle stills. At intermediate blink weights near 0.45 the pre-profile lash can still change character. The profile highlight remains visible. The shadow change reduces the sphere impression but both its strength and the new side-blink silhouette need independent judgment.

A flat socket repaint could not remove a stroke drawn by an overlapping card. The triangle underneath a pixel, the color-contributing transparent layer, and a folded-back second face of that same card are three separate things to check. Register the **iris and the outer lash** across pitch before choosing the fade. For blink, track the iris, meeting line and brush tip separately at partial closure. A score at either endpoint misses the failures between them.
