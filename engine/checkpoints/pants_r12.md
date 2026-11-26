# pants_r12: Jade's wide pants as cloth over legs (--pants v1), walk-dance 81.4-86.4 (2026-11-25)

Brief: Jade sees r10 Jade bowlegged in the walk-dance, worst on the twirl landing (83.6-84.4): the rig cuts the wide pants into
rigid thigh/shin blocks. Flag-gated fix `--pants v1` (default off; defaults and `--cast r10` alone bit-identical). $0, no commits,
LOCAL page docs/pages/pants_r12_local/. Do NOT touch assets/cast_r10/jade.* (r11 cut rendering). Work dir out/dev/pants_r12/.

## Log
- pre-edit copies: out/dev/pants_r12/{cast_r10,render,turn,figure}.pre.js; jade asset md5 in jade_asset.md5.
- probe (no engine edits): out/dev/pants_r12/work/probe.mjs = close-up cameras on Jade (front / show-cam dir / side) + joint dump (legs frame).
- DIAGNOSIS (current, --cast r10, joints in out/dev/pants_r12/pr/cur_tl/joints.json):
  1. landing 84.10-84.45: right foot locks crossed under the body (ankle z -6.5 with hip at +3.2) and far behind (x -25); pelvis drops
     35 -> 22 (IK drop to reach a crossed 33-unit stance) = a crossed deep lunge; the wide shin blocks splay in it.
  2. walk: knees sit ~1.5 units OUTSIDE the hip-ankle line (knee pole = hip X axis, UAL hip external rotation) with ankles in = O-legs.
  3. rigid shin blocks: the whole flared hem rotates with the shin, so any knee bend tilts the fabric out/back.
- FIX (--pants v1), code all gated:
  - assets/cast_r10/jade_pants1.{json,bin} (NEW, out/dev/pants_r12/work/pants.py): pelvis+thigh+shin voxels as one skinned cloth, 2 closed
    groups split down the middle; weights by height: waist->pelvis, hips->thigh (crotch 50/50 across the centre), knee->shin, below the
    knee shin->HEM bone. jade.* untouched (md5 in jade_asset.md5).
  - cast_r10.js: PANTS flag, loads jade_pants1, addPants (HemBone at the ankle, rotation = shin swung 75% toward pelvis-up; F.kneePole =
    knees over toes; F.lockWiden = planted feet >= 0.8 hip half-width out). figure.js: _pole / _lock call those hooks only if set.
  - turn.js: pantsLand(): Jade's contacts starting inside the twirl start at its end (R 83.94 -> 84.12): no crossed lunge (pelvis stays ~35).
  - render.js: --pants passthrough.
- probes: out/dev/pants_r12/pr/{cur,p1w}/ (front/cam close-ups + joints.json). Landing pelvis min 22 -> 30; knees on the hip-ankle line.
- IDENTITY: out/dev/pants_r12/ident.sh runs the pre copies from a MIRROR tree (out/dev/pants_r12/mirror: src copy + pre files, rest
  symlinked) so the live tree is never swapped (the r11 render is reading it). Flag off 11/11 and --cast r10 11/11 stills max diff 0.
- Clips: docs/pages/pants_r12_local/pants_r12_{cur,p1}_v1.mp4 (960x540, 81.4-86.4, audio). Stills: show cam out/dev/pants_r12/st/{cur,p1},
  page images pants_r12_{show,close}_v1.jpg. Page docs/pages/pants_r12_local/index.html (LOCAL, uses docs/pages/_lib/abswitch.js).
- DONE. Verdict: the landing lunge is gone and the pants hang. Left as-is: the in-air tuck still trails the hem a little; the foot
  plugs (rigid foot part carries a ball of shin voxels) still tilt with the shoe; the walk itself stays narrow-ish (feet move out
  only to 0.8 of hip width). Tunables: cast_r10.js PANTS_HANG / PANTS_FOOT; pants.py height bands (args k=v).
