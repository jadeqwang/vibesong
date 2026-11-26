# jade_trans — pixel Jade sing <-> stand transition (2026-11-25)
Brief: RESUME line 5. Flag plan: --jadetrans v1 (default off). Page: docs/pages/jade_trans_local/index.html.
Don't touch: walk_r11 / cast_r10 / mocap_extract.mjs.

## Log
- started: locating switches.
- Switches found (probe of Actor._setPL, art2d pl, r10 tree; scratch probe script, Jade strip per frame):
  * chorus.js 75.30 (t>=LAUNCH.lights.reds[0]): jade_sing f0 -> jade_drum f0 ("standing, pencils ready"), held to 77.76. MAIN POP.
  * chorus.js 71.667 run -> drum f0 (stand at line); 72.133 drum0 -> sing (1 frame, flash) -> jump; 72.467 land -> sing (held).
  * chorus.js 50.67 sing -> drum (typing, drum f0/f1 on syllables) ; 53.03 drum -> sing.  59.7-61.3 spring bounce sing/drum1 per beat (intentional).
  * press_start.js 11.03-12.47 sing <-> draw_graphite taps (already softened in v4 with jab).
  Sprites: sing f0 = HairDown/sing2 frame 2 (head tilted back, pencil mic at lips, back arm flung out, hair hanging down);
  drum f0 = HairDown/drum frame 3 (upright, pencil in each hand at waist, hair streaming back horizontally). Same 124 canvas,
  same anchor [62,104], same feet row (105) -> no anchor/scale shift; the pop is pose + hair silhouette + notes FX vanishing in 1 frame.
- PixelLab uploads: sing0 upload:1aa329c5-..., drum0 upload:0e9ed5f8-...
- Try b1: animate_character v3 HairDown 270ffe66 start sing0 end drum0 6f: job c23f2cfa, group 0b09dbfd (2 gens)
- Try b2: animate_image first sing0 last drum0 6f: job 7e3e8766 (2 gens)
- Both tries GOOD and on-model (hair down, pencil mic -> pencils at waist; feet row unchanged). Palette snapped to sing0+drum0 colours.
  Build: tools/sprites/pl_anims/jade_trans.py -> jade_v4/strips/jade_sing_to_stand_{v1 (=b2 animate_image), v1b (=b1 animate_character v3)}/east (5 f).
  Manifest (flag-only): assets/sprites/pixellab/jade_trans_manifest.json. Spend: 4 PixelLab gens, $0 fal.
- Wiring (flag --jadetrans v1|v1b, needs --art2d pl): core/art2d.js JADETRANS + layer; sprites.js HAIR_DOWN += new strips;
  chorus.js: 75.27 reds[0] sing -> 5 in-betweens @12 fps -> drum f0; typing end (ENTER+0.4 ~53.03) drum -> reversed in-betweens -> sing.
  render.js passes &jadetrans=. press_start (sing<->draw_graphite tap) and 59.7-61.3 spring bounce left alone (beat hits, not settles).
- Renders running: engine/out/review/jade_trans/run.sh -> {w53 52.0-54.6, w75 73.8-77.4} x {off, v1, v1b} _r1.mp4 (540p, audio, --cast r10).
- Page written: docs/pages/jade_trans_local/index.html (copy mp4s + frames_r1.png there).
- DONE. Renders OK (6). Decoded-frame diff off vs v1: ONLY the transition frames change (w53 frames 31-43 = 53.03-53.43; w75 45-56 = 75.30-75.67).
  Flag-off identity: per-frame Jade strip/frame probe over 0-86.4 identical before vs after the edits (cmp); flag-off code path adds no loads.
- Page: docs/pages/jade_trans_local/index.html (videos w{53,75}_{off,v1,v1b}_r1.mp4, frames_r1.png; window + version buttons, V keeps playhead, 0.25x).
- Spend: PixelLab 4 gens, fal $0. Nothing committed.
- Verdict: both versions read as a real settle instead of a pop; v1 (gradual hair) is my pick. Open: notes FX cut off at mic-down; 72.13 one-frame sing at the shout untouched.
