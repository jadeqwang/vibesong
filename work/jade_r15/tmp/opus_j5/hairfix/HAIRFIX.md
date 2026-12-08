# Hair-tip "white fringe" (J1b/J1c) — diagnosis

**Result: the fringe isn't in the hair asset, so I made no hair fix.** The white is the jacket's upper back, which is lit almost to white. It shows through the comb gaps at the tips of the trimmed hair, and no shadow is cast onto it. The hair never renders lighter than the jacket behind it. I stopped here as the brief asked. No fix_hair.py and no oj_hf*.glb were made, and no head gate was run, because no hair change is warranted.

## Evidence (renders from the stock WB viewer and aj_look.json, the same viewer, shaders and look file as hair_motion)
- Repro: hairfix/shots_back.json = the hair_motion back camera (yaw 180, pitch 4, dist 6, fov 20, ty 0.85, 960x540), a zoomed version of it, and the body4 back shot. I compared aj12_j1b with a copy whose hair is collapsed ("bare": tmp/hairfix_w/aj12_j1b_nohair.glb).
- **The hair adds no light to the jacket.** Of the pixels where the bare render shows light jacket (min channel > 170), the hair render is never brighter by more than 3 levels (body4 back) or 0 levels (motion camera). Every near-white pixel (> 200 in all channels) in the hair render is also near-white in the bare render: 2,713,506 of 2,713,507 in body4 back, 477,430 of 477,430 with the motion camera, and the same on the side-lit and close-up shots. Where the hair does add light, it is over the dark collar or neck, and the hair pixel stays at or below about 74.
- **The jacket itself is near-white just under the hem.** In the bare render the upper back (yoke, which faces up toward the key light at 42°) is 240–248 sRGB. It falls to about 202 some 5 cm lower. The motion frames show the same thing: 235–248 in the gaps between tips, then 202 below (hairfix/evidence_motion_stretch.png, contrast-stretched 185–250). The cut puts the hem exactly on this brightest band. The original long hair covered it.
- **Nothing casts a visible shadow on the jacket in this rig.** Hair-only shadow pixels outside the hair coverage: 0 with the motion camera, 4 with the key light swung 50° to the side, 60 on a closer camera. Neither experiment changed any number:
  - a viewer copy (tmp/hairfix_godot, environment variable HF_HAIRSHADOW=1) that adds a shadow-only alpha-scissor twin of the hair;
  - shadow bias lowered 10× (0.003 / normal bias 0.3).
  With a side key (hairfix/evidence_no_cast_shadows.png) neither the long hair nor the arms visibly shadow the jacket. So the missing darkening at the tips comes from the viewer's lighting and shadows, not from the asset. The hair hem sits about 6 cm (median) off the jacket, so real hair would leave a soft shadow band right where the white shows.
- The hair's colour can't be the source. film_hair3 takes its colour from base_color (dark) and reads only the alpha channel of hair3_alpha, at (UV.x, COLOR.a). The texture's RGB channels are never used, so texture colour bleeding into the alpha edge plays no part. In the trimmed hair, the cut-end vertices have COLOR.a = 0 and fade out over the last 3.2 cm (j1_trim.py), so the comb thins into sparse 1–3 px teeth. That is the intended fade. It just reveals the white band.

## Fringe number (before only; nothing changed). hairfix/fringe.py, 6 px band around the lower hair boundary, over the jacket
| view | band px | near-white px in hair render | near-white px in bare jacket |
|---|---|---|---|
| body4 back (j1b) | 21033 | 7768 | 14008 |
| close back (j1b) | 1384 | 78 | 279 |
All near-white pixels in the band are jacket pixels. The hair covers about half of them and turns none white.

## Options for the lead (not done; each changes something outside the hair)
1. Asset, jacket only: bake a soft hair-contact darkening (AO) into the JadeJacket2 texture under the hem band, roughly 10–20 % over 4–6 cm. This leaves the hair untouched and the head renders unchanged (unless the collar is in frame). It doesn't follow the hair as it swings, but the hair covers most of it.
2. Viewer: find out why cast shadows don't show up on the jacket even with a side key (8° key_size soft shadows plus shadow_blur? the shadow path in film_soft?). This changes every render, including the head scorer, so it needs your sign-off.
3. Hair: a longer or softer fade at the cut (j1_trim's smooth(dist/.032)). This changes the alpha silhouette, which is part of the J1 decision waiting on Jade.

## Files
- hairfix/evidence_hair_vs_bare.png: motion camera and body4 back, hair (left) vs bare jacket (right).
- hairfix/evidence_motion_stretch.png: hair_motion run_j1b_on frames, contrast-stretched.
- hairfix/evidence_no_cast_shadows.png: side-key and high-key tests. Top row has shadows on, bottom row is the comparison. Note that the "bare" GLB still shows a scalp cap from another mesh.
- hairfix/fringe.py (metric), hairfix/shots_*.json, hairfix/exp_viewer_patch.py (applied only to the copy at tmp/hairfix_godot).
- Renders: tmp/hairfix_r/*
