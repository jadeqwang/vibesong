# Charlie · eye continuity through the three-quarter turn

**aE19 is ready for Opus to judge against p18x03.** In the native Godot turn, one pupil and one catchlight travel from the three-quarter eye to the narrower profile eye. The forward pale socket and its dark lower crease clear the opening. The closed lid follows the same path. Across all 18 camera and expression combinations, the largest half-degree eye-center step fell from **73.91 to 2.59 px**. The largest visible iris-area step fell from **926.04 to 37.15 px²**. All 39 primary cells pass.

[Candidate GLB](tmp/astra_eye/aE19.glb) · [Required look](tmp/astra_eye/aE19_look.json) · [Look and four required shaders together](tmp/astra_eye/aE19_runtime.zip) · [Rebuild script](tmp/astra_eye/rebuild_eye.sh) · [Blind pack](tmp/astra_eye/aE19_judge/README.md)

## Visual review

- [Play the 0.5° sweep](tmp/astra_eye/aE19_review/sweep.html) or open a [static 121-frame sweep strip](tmp/astra_eye/aE19_review/sweeps/L+00_neutral_linear.jpg). The [sheet index](tmp/astra_eye/aE19_review/README.md) covers every pitch, side and expression. Arrow keys step the player by exactly half a degree.
- [Neutral](tmp/astra_eye/aE19_review/handover_neutral.jpg), [blink](tmp/astra_eye/aE19_review/handover_blink.jpg) and [smile](tmp/astra_eye/aE19_review/handover_smile.jpg) compare the pin and candidate at 50°, 58°, 62°, 65°, 66°, 68°, 72° and 80°. The 36 sheets in the index keep the source 512 px resolution per eye for the full 2× check.
- [Whole-head turntable](tmp/astra_eye/aE19_review/turntable/neutral.jpg) shows the eye in the face every 5° on both sides. The same turntable is available for [blink](tmp/astra_eye/aE19_review/turntable/blink.jpg) and [smile](tmp/astra_eye/aE19_review/turntable/smile.jpg). [Drawing and scored eye anchors](tmp/astra_eye/aE19_review/drawing_anchors.jpg) show the eyelid, iris and catchlight at each end of the turn.
- The [blind review pack](tmp/astra_eye/aE19_judge/README.md) contains 36 shuffled still trials and 36 separately shuffled motion trials. Every condition appears in each A/B ordering. The key is separate. Voting and publication belong to Opus.

## Measurement

Each take has 2,178 rendered eye views and 2,160 consecutive half-degree pairs. The camera orbits a fixed head-space target over a 65 mm orthographic field at 192 × 192. L means positive camera yaw. Both sides cover yaw magnitudes 40–100° at pitches −15°, 0° and +15°. Open and smiling frames track the coverage-weighted center of the visible eye aperture. Closed frames track the closed lash ridge. Iris area integrates the visible iris matte in linear light. These are projected image measurements after testing real depth, including occlusion by the fringe. The diagnostic pass preserves geometry, rendering order, camera and expression. It substitutes separate color channels for the three features. Every condition yielded a measurable eye in all 121 frames.

| Condition | Pin max center, px | aE19 max center, px | Pin max iris change, px² | aE19 max iris change, px² |
|---|---:|---:|---:|---:|
| Full turn | 73.91 (R -15°, smile, 66–66.5°) | 2.59 (R +0°, blink, 72.5–73°) | 926.04 (R +15°, smile, 66–66.5°) | 37.15 (L -15°, neutral, 71.5–72°) |
| 64–68° only | 73.91 (R -15°, smile, 66–66.5°) | 1.13 (R +0°, blink, 67–67.5°) | 926.04 (R +15°, smile, 66–66.5°) | 26.63 (R +15°, neutral, 64–64.5°) |
| Neutral | 73.10 (R -15°, neutral, 66–66.5°) | 1.80 (R -15°, neutral, 71–71.5°) | 913.78 (R -15°, neutral, 66–66.5°) | 37.15 (L -15°, neutral, 71.5–72°) |
| Closed blink | 60.20 (L -15°, blink, 65.5–66°) | 2.59 (R +0°, blink, 72.5–73°) | 0.00 (L -15°, blink, 40–40.5°) | 0.28 (L +0°, blink, 74–74.5°) |
| Smile | 73.91 (R -15°, smile, 66–66.5°) | 1.81 (R -15°, smile, 71–71.5°) | 926.04 (R +15°, smile, 66–66.5°) | 36.75 (L -15°, smile, 71.5–72°) |

The 99th-percentile center step over all pairs is 1.83 px. The maximum residual iris matte in a fully closed candidate frame is 0.28 px². [Plot](tmp/astra_eye/aE19_review/step_comparison.png) · [Every measured step](tmp/astra_eye/aE19_review/steps.csv) · [Candidate tracks](tmp/astra_eye/aE19Mask_continuity.json) · [Pin tracks](tmp/astra_eye/aErefMask_continuity.json)

## What changed

Opus cover 15 identified the exposed Body socket and the overlap between the globe and side card. Cover 17 supplied the closed profile lid, yaw-driven far-lid correction and dense orbit cameras. Cover 18 supplied p18x03 with the accepted aM34 mouth and cap look. The eye work starts directly from that pin.

Each side has a registered eye surface attached to the Head bone. The grid matches the upper margin, lower margin, canthi and iris boundaries between the authored three-quarter and profile artwork. The endpoints carry their own physical depth estimate from pitched views. The renderer interpolates the positions and blends pigment with premultiplied-alpha weighting. The catchlight follows the iris. The new surface uses the same named blink and smile controls as the body. During the middle turn, the old near globe retracts and its painted lash gives way to this surface. The original side lid is visible before the transition surface fades out. A second, depth-tested skin surface covers the rim of the old socket. Its color and microdetail come from adjacent skin. Hair continues to render from its own original materials.

A first pass holding the pin's fringe timing exposed another discontinuity. At right +15°, a curl uncovered more than 500 px² of iris in one half-degree step. Only the fringe mesh carries the existing profile-lift shapes. aE19 changes their two timing intervals from 26.5–26.6° to 18.5–34.6° distance from the existing profile anchors. The same two endpoint poses, original curl geometry, materials and cap are used. The original Body, mouth, lashes, profile lid, far-lid shapes, skeleton, 26 source images and original animation samplers are retained. The original binary is an exact 139,253,900-byte prefix of the candidate. [Asset checks](tmp/astra_eye/aE19_asset_check.json) · [Playback checks](tmp/astra_eye/aE19_playback.log)

At 2× the skin immediately below a closed lid looks smoother than the surrounding face. In the raised views, most clearly on the right, the moving fringe briefly shows broken curl tips near the upper lid at 62–68°. The same tips can be seen with just the existing fringe lift eased on the original pin. This remains visible in the motion pack. [All left poses](tmp/astra_eye/aE19_review/all_L_poses.jpg) · [All right poses](tmp/astra_eye/aE19_review/all_R_poses.jpg) · [Raised right eye](tmp/astra_eye/aE19_review/right_high_detail.jpg) · [Original geometry with eased fringe above aE19](tmp/astra_eye/fringe_compare.jpg)

## Scored views and playback

All 14 score exposures, including the two existing front-blink camera definitions, are pixel-identical to p18x03. The largest LPIPS increase is **0.000000** against the 0.002 allowance. Front, three-quarter left and three-quarter right each retain 13/13 primary cells. Godot played the original Blink and BlinkBare clips from the exported GLB. Both the Body and new eye reached closure weight 1.0 at 0.12 seconds. SingOpen evaluated its original weights at all five checked phases. [Complete scored metrics](tmp/astra_eye/aE19_metrics.json)

| View | LPIPS for both takes | Max absolute pixel difference (0–255) |
|---|---:|---:|
| front | 0.041200 | 0 |
| q34_l | 0.057296 | 0 |
| q34_r | 0.049028 | 0 |
| profile_l | 0.063676 | 0 |
| profile_r | 0.077316 | 0 |
| q34_high | 0.052950 | 0 |
| q34_low | 0.044290 | 0 |
| high_front | 0.049751 | 0 |
| front_blink_base | 0.041384 | 0 |
| front_blink | 0.041868 | 0 |
| front_smile | 0.052790 | 0 |
| front_sing | 0.064241 | 0 |
| q34_smile | 0.084650 | 0 |
| q34_sing | 0.101499 | 0 |

## Opus integration and reproduction

The transition needs the candidate GLB, its look and the four Godot 4.7 shaders. The supplied [clean scratch project](tmp/astra_eye/runtime/) contains the production viewer and its original shaders plus **astra_orbital**, **astra_envelope**, **astra_lash** and **astra_globe**. The existing viewer reads the material-specific shader names from the look. A generic GLB viewer cannot evaluate this view-dependent eye hand-over. A Godot port should pass the same expression weights to OrbitalTransition and evaluate the supplied view-shape curves while orbiting.

Run from `work/charlie_r1`. The first command rebuilds a scratch tag. The second makes a short native preview under the shared GPU lock. The capture helper uses the no-focus project and window position 7680,2160.

```sh
bash tmp/astra_eye/rebuild_eye.sh aE19verify
EYE_PROJECT=tmp/astra_eye/runtime bash tmp/astra_eye/run.sh aE19 still_R+15_neutral
```

The rebuild starts with `build/p18x03.glb` and its look, uses the stored per-eye chart and skin-envelope atlases, attaches both head surfaces, configures the original ocular materials and eases the two fringe-lift curves. The checked rebuild reproduces the GLB and look byte for byte. A fresh export was also rendered in 20 clean-runtime test shots with a different batch composition. Sixteen matched pixel for pixel. Four eye close-ups showed sparse differences, with a worst frame-average absolute difference of 0.0022 on the 0–255 scale and a largest individual sample difference of 15. [Rebuild render comparison](tmp/astra_eye/aE19_runtime_check.json) For atlas provenance see [art extraction](tmp/astra_eye/authored.py), [registration](tmp/astra_eye/register_flow.py) and [socket fitting](tmp/astra_eye/underlay.py). The [asset and shader hashes](tmp/astra_eye/aE19_inputs_runtime.sha256) identify the exact source and runtime.

- GLB SHA-256 `9a2c7e8ef6d55565f7313fe28358520227667ed2253dd6c7c592d447f8db4b10`
- Look SHA-256 `0905a6c79e012d3078a0bef52567aed5ad7b1cd8e57699e0e7ecd7c2a7bacf5b`

All review renders and the candidate are in the scratch workspace. The delivered pin remains p18x03 at handoff.
