# Opus interim handoff (Charlie r1, 2026-12-04 23:51 -> 2026-12-05 03:55)

Opus 5.5 covered for Astra while Astra's usage limit reset. FINAL (opus_handoff.done written).
Checkpoint lines (dated, per milestone): engine/checkpoints/charlie_char_r1.md.

## What I did (in order)
1. c3 (Astra's texture-only stage) was already built + scored by Astra (log/c3_score.log).
2. c4: Astra had run lidfit + export; eyepaint died with Astra's exit. Re-ran `./build_fit.sh c4 eye` unchanged (front now passes every cell).
3. Blink (Jade's note): `tools/fit_xkeys.py c4` then `./build_b.sh c5 c4` (closed-eye cards, Jade r18 recipe incl. the transparent
   bounding-box triangle). Blink lm 4.0 -> .8, lpips .119 -> .061 (closure keys), x_blink .065. Blink works in Godot.
4. Eyes: the photo-fitted eyeball texture carried a second iris arc + skin/lash bits (double iris in 3/4, q34_r sclera dE 33).
   c6 = clean eyeball texture (tools/clean_eye.py) + per-view gaze re-solve (tools/gaze_solve.py). The drawn 3/4 irises face the camera,
   the eyeball can't reach that, so c7 makes the 3/4 eye cards opaque over the opening (EYEREACH_Q34=999: the drawn eye, view-gated by
   the lash shader's tent fade, same idea as Jade's profile-eye card). 3/4 iris/sclera cells pass since c7.
5. Region work on the judges' tells (each A/B'd as its own tag, full-face regression every time):
   nose/mouth-corner/jaw/bridge multi-view repaint from the drawings (tools/mvpaint.py), median de-speckle of the full-res fit checker
   (tools/skin_smooth.py), eyepaint speck inpaint (tools/tex_fix.py), eyeball skin band (hides poke-through grey at the 3/4 outer
   corner), 3/4 face repaint minus eye/brow/hair masks (mvpaint face2), eyebag/inner swatches (tools/swatch.py), inner-lip rim colour
   (tools/lipring.py), teeth further back (apply_fit_b TEETHBACK).
   Rejected by A/B: global bilateral smoothing (LPIPS worse), mvpaint 'face' incl. eyes (under-eye lash smears; judges saw them),
   profile-drawing paint (profiles .094/.137 but 3/4 regress even with protect_views), neck paint (no-op: neck triangles sample the flat
   body swatch), c12 re-clean of an already-clean eyeball texture (mis-detects the iris).

6. Lip seam A/Bs: c25 teeth 15 mm back + dark inner swatch (3/4 glint gone, scores ~= c22), c26 + dark lip ring (q34_r lips dE 3.3:
   rejected), c27 tools/lipseal.py (pulls the inner lip rim to the mouth mid-line; slit narrower but the seam went wavy, front lips dE
   1.7 -> 2.9: not adopted as-is; now fits a smooth quartic mid-line). c28 tools/jawsub.py (copied from Jade r19, only W changed;
   build_b.sh env JAWSUB="yaw2=30"): neutral (q34_l LPIPS .061 -> .063): not adopted.
7. Eye-region blind judge on c22 (36 crops, eye + eye2): 36/36. Tells: "blocky brow patch" (the character's right brow is doubled: a
   hair-ghost brow above the real one with a skin rectangle between), torn forehead (photo-fit hair ghosts: the face build is judged
   bald), torn corner fragments, gold sparkle (hair-ghost noise). New tools/browfix.py: the MakeHuman face atlas is mirror-symmetric
   about u=0.5, so the atlas-left brow band is replaced by the mirrored clean right brow, and the forehead above the brows is inpainted
   to smooth skin. build_c.sh env BROW="mirror=1".
   c29 (browfix mirror + forehead inpaint) REJECTED: profile brows dE 2 -> 37 (the inpaint box also wiped the outer brow tails that
   the profiles see), front LPIPS .044 -> .049, q34_r .064 -> .072. c30 (+ smoothed lipseal f=1, teeth 15 mm, dark inner): front lips
   dE 3.2 (fails the bar 3): lipseal rejected. c31 = c22 + brow mirror only (BROW="fore=0") also REJECTED: brows dE front 1.4 -> 3.9, q34_r 2.9 -> 5.0, profile_r 2.3 -> 26.8
   (the atlas is not symmetric enough at the brows / the upper "ghost" is partly real brow seen from the side). browfix.py kept as a
   starting point only.

## New files (none of Astra's scripts were edited)
- build_b.sh T FROM : eye stage with closed-eye blink cards + add_xkeys + full + expression eval. Hooks PREFIT (before export_fit),
  PREPAINT (after export_fit, before eyepaint), POSTPAINT (after sidecard). Env EYEREACH_Q34, TEETHBACK pass through.
- build_c.sh T [FROM=c6] : the best recipe in one command (validated: c24 == c22). Env overrides NECK, INNER, LIPCOL, TEETHBACK.
- tools/eyepaint_b.py : copy of tools/eyepaint.py + Jade r18 closed-card size/offset + transparent bbox triangle (cards[99]) +
  EYEREACH_Q34 + drops matte islands not connected to the eye.
- tools/apply_fit_b.py : copy of tools/apply_fit.py + closed cards ride the MakeHuman closure keys (Jade r18) + TEETHBACK env.
- tools/clean_eye.py, gaze_solve.py, skin_smooth.py, mvpaint.py, tex_fix.py, swatch.py, lipring.py, neck_feather.py (unused).
- Judge records: log/judge/c5_full_judge.md, metric/out/{c5,c11,c16,c22}/judge/result.json.

## Judge method
metric/judge_pairs.py TAG [SEED] (23 pairs front/3qL/3qR); pairs copied to a scratch folder without the key; a fresh Claude Sonnet
subagent (no other context) opens only those files and picks the render side + tell; I scored against _secret/key.json.
c5 23/23, c11 23/23, c16 22/23, c22 23/23 (bar <= 65 %).

## Best build: c22 (= c24, rebuilt by ./build_c.sh c24 c6)
glb: build/c22.glb, copied to build/charlie_r1.glb and docs/pages/jade_char_local/media/3d/charlie_r1.glb (viewer button "Charlie r1"
added to docs/pages/jade_char_local/viewer.html). Review page: docs/pages/charlie_char_r1_local/ (page/publish.py c22
charlie-char-r1-2026-12-05a; page/notes.json written by me). Start-of-round c3 for comparison: front .058, 3/4 .083/.114.
| view | skin IoU | lm | LPIPS | notes |
|---|---|---|---|---|
| front | .976 | .7 % | .044 | every cell passes (iris dE 4.8, sclera 2.8, lips 1.7) |
| 3/4 L | .957 (fail) | 1.3 % | .061 (bar .06) | iris .3, sclera .1 |
| 3/4 R | .964 (fail) | 1.1 % | .064 | iris .4, sclera .3 |
| profiles | .90 | - | .126 / .167 | secondary, not worked |
| blink | .985 | .8 % | .048 | closed-eye cards working |
Expressions: smile ~.063-.07, sing ~.085-.088 (iris dE 12-15 in expressions: gaze not re-solved for them).
Primary cells 35/39. Blind judges: full face 23/23 (c22), eye regions 36/36 (c22). Bar <= 65 %: NOT passed.

## Blink status
WORKING since c5: closed-eye cards cut from the blink drawing ride the MakeHuman eye-closure keys (u_eye-left/right-closure) and the
x_blink key; one transparent triangle (cards[99]) widens the Lash mesh bounding box so Godot doesn't clamp the quantised shape keys.
Blink LPIPS .119 -> .048, lm .8 %. Shape keys in the glb: Body/Lash carry u_eye-*-closure, x_blink, x_smile, x_sing.

## Build recipe (from Astra's c4)
1. `.venv/bin/python tools/fit_xkeys.py c4` (fits x_blink/x_smile/x_sing on c4)
2. `./build_b.sh c5 c4` (closed-eye cards + xkeys)
3. c6: `PREFIT="cp build/c5_tex_final.png build/c6_tex_final.png && .venv/bin/python tools/clean_eye.py c6 > log/c6_clean.log 2>&1 && ./gpu.sh .venv/bin/python -u tools/gaze_solve.py c6 > log/c6_gaze.log 2>&1" ./build_b.sh c6 c5`
   (clean_eye backs up the fitted eyeball texture as build/c6_etex_prefit.png)
   (what matters: build/c6_fit.npz carries the solved per-view gaze and build/c6_etex_prefit.png is the photo-fit eyeball texture)
4. `./build_c.sh TAG c6` -> the best build (c22 == c24). Env options: INNER, LIPCOL, TEETHBACK, NECK, LIPSEAL, BROW (all A/B'd, none
   beat the defaults on the metric); build_b.sh env JAWSUB.
Note: clean_eye must always start from c6_etex_prefit.png (re-cleaning a clean texture mis-detects the iris, c12).

## Changes to Astra's scripts
None edited. Copies with changes: tools/eyepaint_b.py (from eyepaint.py), tools/apply_fit_b.py (from apply_fit.py), tools/jawsub.py
(from work/jade_r15, W only). New: build_b.sh, build_c.sh, tools/{clean_eye,gaze_solve,mvpaint,skin_smooth,tex_fix,swatch,lipring,
lipseal,browfix,neck_feather}.py, page/notes.json. Scratch: work/charlie_r1/tmp/ (TMPDIR, /tmp tmpfs was 98 % full).
Pitfall: never wait with `pgrep -f "<pattern>"` from a shell whose own command line contains the pattern (it matches itself).

## Next steps (biggest tells first)
1. Lip seam: the fitted neutral mouth is open a slit; teeth/inner lip glint through it in front, dark line in 3/4. Teeth further back
   (TEETHBACK=0.015, c25) kills the 3/4 glint at no metric cost; closing the mouth geometrically (lipseal) costs front lips dE. Try
   closing via the lip contour fit (lip contour loss in the diff-render fit) or a dark inner-mouth occluder card behind the lips.
2. Brows/forehead (eye judge 36/36): the character's right brow is doubled (hair-ghost brow above the real one). Fix the brow only
   (mirroring across the atlas looked clean in the atlas but cost brow dE in every view, c29/c31: the brows need a per-view
   brow paint from the drawings, protected like mvpaint, not a mirror) and leave the forehead to the
   hair/cap, or clean the forehead with a mask that stops at the brow tails.
3. Torn corner fragments at the lids/temples and ragged ears: Jade r19 Tutte UV islands (work/jade_r15/tools/fitlib.py tutte_uv,
   quad_expand) and the magenta-UV trick to find stretched triangles; nostril membrane + painted pit (Jade r19).
4. 3/4 skin IoU .957/.964 (bar .97): outline geometry at the cheek/jaw in 3/4; jawsub alone was neutral.
5. Neck: body triangles sample one flat swatch -> seam at the face-island edge (neck_feather made a darker rim; needs a proper neck
   UV island or Jade r18 neck field). Profiles (.126/.167) via front-protected profile paint (Max r2 recipe).
6. Expressions: re-solve gaze for smile/sing (iris dE 12-15). Hair/cap: not touched (Astra's thread).
