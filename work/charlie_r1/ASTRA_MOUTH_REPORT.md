# Charlie · singing mouth corners

**Candidate [aM34](tmp/astra_mouth/aM34.glb) is built directly on p18x02.** In the full singing pose, the upper and lower lip meet at a rounded corner that turns into the cheek lining. The exposed skin triangles and diagonal bands in both pinned views have cleared. Opus retains judging and delivery. Use the pin's [look](build/p18x02_look.json). The tooth shapes and the silhouette of the tongue remain visible differences from the drawings.

[Front and three-quarter sing, drawing / pin / candidate at 2×](tmp/astra_mouth/aM34_SING_2X.png) · [Neutral, smile and blink at 2×](tmp/astra_mouth/aM34_CONTROLS_2X.png) · [Opening in five increments](tmp/astra_mouth/aM34_OPENING.png) · [Wider singing angles, pin above candidate](tmp/astra_mouth/aM34_ORBIT.png) · [Blind A/B pack for the lead](tmp/astra_mouth/aM34_judge/README.md)

## Driving the mouth

The embedded **SingOpen** clip drives the complete movement. Its normalized time runs from closed (0) to fully open (1). For a procedural rig, set the two Body weights below at the same time. Continue passing the original singing weight to the other meshes. The second weight is dormant at neutral, smile, blink, full front sing and the 1.22 three-quarter overdrive.

```gdscript
x_sing = jaw_weight
x_sing_fold = smoothstep(0.0, 0.035, jaw_weight) * maxf(0.0, 1.0 - jaw_weight)
```

The in-between shape moves the existing lip and inner-cheek vertices together while the space between the two lips opens. Driving only the raw `x_sing` target can expose narrow slivers between the frozen expression poses. Godot playback of the clip evaluates both weights automatically. In the drawing comparison, both full-open Godot renders use the pin's original shot parameters.

## Geometry and provenance

Opus cover 12 tested corner cards. Cover 13 supplied the vermilion ring, its parameterization and its full-open silhouette. Cover 16 supplied the starting pin, p16g19. Cover 17 delivered p17x01 during the mouth round. Astra tested the fold on that pin as aM32. After cover 18 delivered p18x02, Astra applied the same sculpt directly to the new pin and repeated the frozen, oblique and playback checks with its look. The final candidate carries cover 18's cap, cheek shading and neck morphs.

Triangle and depth probes identified two sources of the defects. Native painted skin crossed the oral opening, producing the pale fangs. The anterior mouth bag passed through the rolled lip, producing a separate dark diagonal. A depth-only push also collapsed the cheek seen from the side.

The new geometry starts at the old vermilion and turns posteriorly into a continuous oral vestibule. Its folded edge follows the closed lip seam and moves with the singing morph. Twenty courses join a single rear pole. The UV seam duplicates the first column. The new lining contains 4,440 triangles. A 120 × 96 albedo covers only the newly modeled lining, using the existing lip colour at the attachment and warmer reflected colour on the floor. The anterior bag facets are replaced by this lining. Original textures, including the freckles, and all non-Body meshes are retained.

The skin, lip and decal triangles that cross the opening are split in their original surfaces. The outer fragments retain their native UVs and weights. Recessed tissue follows the lateral cheek around the corner in three dimensions. A second geometric section retains the posterior cheek at the smallest displacement that clears the oral cavity. Both sides of the head are checked at 45° and 75°. In the motion sweep, the lip roll is continuous at quarter, half and three-quarter opening. At 2×, a brief overlap of the old lip edge is still visible in the first 1–2% of jaw travel. [First 10% of the opening](tmp/astra_mouth/aM34_EARLY.png)

## Frozen checks

All **39/39** primary cells pass. The largest neutral LPIPS increase is **0.000010**, against a tolerance of about 0.002. Matched NVIDIA Godot renders at the frozen cameras supply the images. The Charlie project scorer uses its established CPU mask raster, the pinned evaluation mesh and the same reference preprocessing for both versions. At 1024², at most 29 pixels per control render differ by more than 2/255 in any channel. The visual sheets use the original, freckled drawings.

| View | p18x02 LPIPS | aM34 LPIPS | Change |
|---|---:|---:|---:|
| front | 0.041190 | 0.041200 | +0.000010 |
| q34_l | 0.057286 | 0.057296 | +0.000010 |
| q34_r | 0.049033 | 0.049028 | -0.000005 |
| front_sing | 0.075979 | 0.064240 | -0.011739 |
| q34_sing | 0.105518 | 0.101342 | -0.004176 |
| front_smile | 0.052779 | 0.052790 | +0.000011 |
| q34_smile | 0.084656 | 0.084655 | -0.000001 |
| front_blink | 0.041882 | 0.041868 | -0.000013 |

A material-ID raster counted visible original cheek/lip skin in the outer portions of the opening, one pixel inside the wet edge. It fell from **205 to 0** in front and **125 to 0** at three-quarter. Both versions were evaluated against the same aperture and cameras. [Material counts](tmp/astra_mouth/aM34_coverage.json) · [All cells and pixel differences](tmp/astra_mouth/aM34_metrics.json) · [Mesh, material and animation checks](tmp/astra_mouth/aM34_asset_check.json)

## Rebuild and judge

Run from `work/charlie_r1`. The recipe reads the source GLB, the Opus parametrization `tmp/p13m/w/x4.npz`, and the stored closed-pose calibration `tmp/astra_mouth/p16g19/front_sing_0.png`. The tag and source are explicit. Generated files stay in `tmp/astra_mouth`.

```bash
export CHARLIE_MOUTH_BASE=p18x02
OPENBLAS_NUM_THREADS=1 .venv/bin/python tmp/astra_mouth/sculpt.py p18x02 aM34
bash tmp/astra_mouth/fifo.sh p18x02 zoom0 normal0 zoom1 normal1 orbit
bash tmp/astra_mouth/fifo.sh aM34 zoom0 normal0 zoom1 normal1 aM34_open_front aM34_open_threeq orbit aM32_early_front aM32_early_threeq
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=2 .venv/bin/python tmp/astra_mouth/validate.py aM34
.venv/bin/python tmp/astra_mouth/verify_asset.py p18x02 aM34
.venv/bin/python tmp/astra_mouth/review.py aM34
.venv/bin/python tmp/astra_mouth/orbit_review.py aM34
.venv/bin/python tmp/astra_mouth/early_review.py aM34
.venv/bin/python tmp/astra_mouth/coverage.py aM34
.venv/bin/python tmp/astra_mouth/judge.py aM34
```

A second build from p18x02 matched the candidate byte for byte. Its SHA-256 is `c0a03151d06d15a9b69c581c7e7c199aefee7a6e08f76e2975f7f38d56f85e14`. [Rebuild hashes](tmp/astra_mouth/aM34_repro.sha256) The judge pack has six distinct crops in both left/right orders. Independent verdicts belong to the Opus lead.

## Playback note

Cover 17 appended two far-eye targets to Body. Cover 18 appended two neck targets. The inherited Blink, BlinkBare and HatOff samplers still supplied 41 of the 45 Body weights per key. The candidate appends neutral values for both far-eye targets, both neck targets and the new mouth corrective, preserving every original weight and timestamp. Godot imports the repaired clips and both embedded blink clips evaluate to 1.0 on the Body eyelids at 0.09 seconds. The same playback check seeks SingOpen at quarter intervals. [Headless playback check](tmp/astra_mouth/aM34_blink_playback.log) 
