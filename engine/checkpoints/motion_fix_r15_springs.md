# motion_fix_r15 — secondary motion (springs) sub-task
Flag: `--phys r15` (URL `phys=r15`). Files touched: src/core/motion/springs.js, src/core/heromodels/cast_r10.js
(pre-edit copies: out/dev/motion_r15/springs/{springs,cast_r10}.pre.js). Scratch: out/dev/motion_r15/springs/
(dec.py voxel decoder; views.py / slice.py / cslice.py head views; labs.mjs dumps the JS labels -> v_<hero>_head_lab.png;
probe2.mjs = hero close-ups (head/legs/gtr x side/back/front/pz/nz/nx) + spring-angle dump (globalThis.__r15dbg -> springs.json)
+ `--force x,y,z,ang` (forces every r15 part/hem/guitar rotation: worst-case seam test) + `--idx 1`; plot.py angle plots).

## Split (cast_r10.js R15_SPLIT, head-grid voxel indices, x fwd / y up), built in castR10Model under r15 only
- jade `bun`: behind the plane through the bun notches (27,82)-(10,50), y>44, inside ball r26 @ (12,68,35); + both pencils (capsules fit
  to pencil-coloured voxels, r 3.9/4.0) -> the pencils ride the bun. Pivot idx (19,66,35). Wisps: too thin / fused to the face: skipped.
- charlie `cap`: y > 54 (back) .. 57 (front) incl. brim, pivot (35,58,35); `hairBack`: curls below it, x<28 & y>=33, pivot (15,54,35).
- max `hairTop`: y>64, pivot (32,64,31). charlie_nohat `hairTop`: y>62, pivot (35,62,35).
- Plug: head keeps the piece's voxels within 3 voxels of the head that were NOT surface voxels (recessed plug: no coincident faces at rest);
  interior voxels take the nearest surface colour (BFS), so a cut face is never black. Joints = identity-rest Groups under J.head (F.J.<name>),
  userData.r15.dir = piece centroid - pivot; meshes 'r10_head_<name>' (hidden by --skin like the other r10_ meshes).
- Pants v1: HemBone.sq (only allocated under r15) = knee-local spring rotation, applied about the knee's world position (pendulum hem).
- Jacket hems: not rigged (jacket is baked into the chest part, no hem region/bone) -> skipped.

## Springs (springs.js, r15 only; stock defaultSprings untouched otherwise)
soft = apply-time tanh ceiling (angle -> soft*tanh(a/soft)); max = sim hard stop; LIM_IN input clamps amax 1500 u/s^2 (~3.4 g), almax 150
rad/s^2 (r15 specs only: kills cut / teleport kicks in the 1 s look-back — Max's guitar hit 0.28 rad at the 81.7 paper transition before).
| part | freq | zeta | gain | inertia | soft | max | other |
| bun | 3.4 | 0.30 | 0.05 | 0.35 | 0.12 | 0.30 | lim z [-0.08, 0.3] (-z tucks the bun into the dome) |
| cap | 5.5 | 0.32 | 0.03 | 0.25 | 0.035 | 0.10 | smooth 0.25 |
| hairBack | 3.6 | 0.30 | 0.05 | 0.40 | 0.06 | 0.18 | |
| hairTop | 4.8 | 0.30 | 0.035 | 0.25 | 0.035 | 0.10 | smooth 0.25 |
| hem R/L | 2.4 | 0.34 | 0.012 | 0.10 | 0.06 | 0.18 | anchor knee, pivot knee, dir knee->ankle |
| guitar | 2.3 | 0.34 | 0.07 | 0.45 | 0.12 | 0.30 | stock lim; `playing` dropped; scaled by 1-(1-0.45)*animW |
Guitar hands: while a layer plays it (fig._animW), each upper arm swings (shoulder stays put) so its hand goes where the guitar rotation
takes it (rotation about the strap pivot in chest space) -> hands stay on; forced 0.25 (-> 0.11 applied) test: gfc_crop.png.

## Results
- Seams: forced 0.09 / 0.14 rad on the bun in 4 axes (frc_j.png, fb.png): no gaps; at -z 0.14 a faint lip -> lim. Charlie cap/hairBack
  forced 0.05 (cf_charlie.png), Max / nohat hairTop forced 0.06 (hf_max.png, hf_charlie.png): no gaps.
- Typical walk-dance angles (ser2_plot.png, fin_on_plot.png): bun 0.02-0.08 walking, up to the 0.12 ceiling in the double spin; hems ~0.01
  walking, 0.04-0.05 flare in tuck jump / spin; Max hairTop <= 0.035; cap <= 0.015; hairBack <= 0.045; guitars 0.01-0.05 while played.
- Determinism: same t rendered first / after other times: 0 px diff (det_d).
- Clips: cmp/head_pz_off_vs_on.mp4, cmp/legs_pz_off_vs_on.mp4 (left = r15 with springs forced to 0, right = r15 springs; 83.6-85.6, 24 fps).
- Verdict: clean, no jitter or seams; the motion is SUBTLE (bun/pencils lag a few degrees, hem flare in the spin, guitars sway a little).
- IDENT (ident.sh post, run by springs agent after all edits): 77/77 stills max diff 0 (off, p1, mix, mix0, mb, ka, r14). Log springs/ident_post_springs.log.
