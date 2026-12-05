# Charlie character R1

The starting point for the final profile pass was **o510**, delivered by the fifth Opus 5.5 cover. Its archived full-face LPIPS was .042/.049/.043 in front and three-quarter views and .251/.278 in the two profiles. The archived front blink, smile and sing were .056/.057/.082. The fifth cover’s blind observer picked the render in 23 of 23 pairs at mean confidence 79%.

## Team contributions

Opus compared generated blockouts and selected Hunyuan hy31_mv6. Astra registered a male MakeHuman head, solved the cameras, froze the eyes, fit the expression rig and Godot shading, and built feature atlases and a separate curl-and-cap asset. Opus covers 1 and 2 fitted the closed lids, provided a working blink, sealed the neutral lip slit and corrected folds and brows. Cover 3 integrated the hair and cap, repaired atlas gutters and worked on the eye corners. Cover 4 moved the sideburn geometry, pulled exposed eyeball edges behind the lids and added the retained .015 skin grain. Cover 5 corrected the nose and lip atlas colours using a two-resolution UV probe, unfolded the neck pleats and softened the chin crease across the expression keys.

## Calibration

One face height measures 374.406 px. A shared orthographic projection fit to the six drawn views yields RMS landmark residuals of .52% front, .56% left three-quarter, .86% right three-quarter, .35% three-quarter high, .49% three-quarter low and .67% high front. The two drawn three-quarter yaws solve to +29.9° and −33.9°. The fitted model uses its own frozen per-view cameras. The reference floor and pairwise calibration are in metric/ref/floor.json and metric/ref/calib.json. Original thresholds are in BAR.md.

## Profile investigation

The closed mouth and forward chin were already closer to the profile drawings than the throat was. The approved underside rises towards the neck. The two leading outlines and sections through the centre and side of the actual body mesh reveal why colour alone cannot reproduce it. The inherited scoring NPZ also predates the integrated hair and the final mesh edits. Re-exporting the actual geometry is necessary for a fair baseline and candidate comparison.
