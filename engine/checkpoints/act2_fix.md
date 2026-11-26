# act2fix v1: checkpoint (duck stays + goes yellow on "functions"; Max's switches light up in colour)

Flag: `--act2fix v1` (render.js: evaluateOnNewDocument sets globalThis.__ACT2FIX; read in scenes/act2/art_hi.js ACT2FIX; needs --art2d pl).
Outputs: out/dev/act2_fix/ (stills, sheets, clips). Source snapshot of my edit: out/dev/act2_fix/src_v1/.

## Findings
- Duck = void dressing placement `rubber_duck` (core/art2d.js VOID_DEFAULT, to: 55.9 hard cut) drawn by chorus.js voidDress.
- "Buttons" at ~1:00 = the three ▶ switches (plan.js LAY.switches), clicked by Max's chord at OHS (59.555 / 59.975 / 60.425).
  They already had coloured on/hit sprites but the colour script greys the props batch (only userData.cs batches keep colour).

## Done
- assets/sprites/act2_fix/rubber_duck_yellow.png (palette remap of the grey duck, orange beak; same size/anchor).
- art_hi.js: ACT2FIX, SW_HUES (green / blue / orange = the functions' sparkle colours), switchColHi (hue face + pencil-rainbow top bevel), atlas swC1..3, wC0..2 (flag only).
- chorus.js (FIX2 = HI && ACT2FIX === 'v1'): exempt batches cProps (Z.PROP) / cWire (Z.BACK); duck: to 67.78, no sweep-hide, hop when the sweep
  passes, yellow Quad (cs=1) wiped L->R over 0.1 s at the flood arrival (P.FUN + dist/800 ~ 57.5), white pop + small hop; lit switches + powered wires in hue.
- Identity: flag-off (--art2d pl) 55.5 56.5 57.6 59.7 60.5 62 maxdiff 0 vs base_off (rendered with the reconstructed pre-edit sources).
- Clips (540p, audio, same tree): out/dev/act2_fix/clips/{a,b}_{before,after}.mp4 (a = 54-59, b = 58.5-63). Strips: strip_duck.png, strip_sw.png, sheet_on1{a,b}.png.
- Page: docs/pages/act2_fix_local/index.html (window buttons, before/after + V keeps playhead; files *_v1.mp4).
- PixelLab gens: 0. fal: $0. Nothing committed.

## Still weak / options
- spring / lift / door the switches power stay grey (colour script); could move them to cProps too if Jade wants.
- Max's 60.4 run-in passes in front of the duck (muzzle flash covers it briefly).
