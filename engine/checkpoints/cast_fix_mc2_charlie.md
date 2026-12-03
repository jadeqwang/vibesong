# cast_fix_mc2 CHARLIE sub-unit: upright posture + real hands-in-pockets. $0, no commits.
Scratch: bakeoff/motion_canon/out/cf_mc2/charlie/ (gitignored).

## Log
- 20:49 started; reading context.
- 20:56 DIAGNOSIS (tools/cast_fix/charlie_posture.py, posture_table.py, side_render.py, sheet.py; out/cf_mc2/charlie/):
  * NOT the rest mesh: rest side view is upright (mild natural forward neck, same as Max/Jade): rest_side3.png.
  * SKELETON PLACEMENT + RETARGET: charlie.glb Hips joint sits 10 cm IN FRONT of the hip joints (z +0.100 vs UpLeg z -0.009; at the
    jeans fly; rig.py slice_centre at y=0.80). playthru retarget's torso frame maps Hips->Neck onto SMPL Pelvis->Neck: Charlie's
    Hips->Neck leans BACK 9.8 deg in rest (Max +4.0, Jade +1.7), so every take tips his whole upper body ~10 deg forward.
    Walk trunk lean (hipmid->Neck, mean): Charlie 10.9 vs actor 1.7 (+9.2); idle 8.6 vs -0.6; run 24.1 vs 14.9; Max = actor (1.9/1.7).
    Head 15 cm in front of the hips in the walk (actor 5 cm, Max -0.7).
  * Plus the source neutral has ~20-28 deg neck flexion (SMPL Neck->Head) vs the SMPL rest (0.6): every hero gets ~+20 deg extra
    head-down vs their own rest (Max hides it: his rest head is tilted back 13 deg). Charlie looks at the floor.
- 20:56 FIX (calibration, no geometry change): playthru motion/retarget.py gets per-character calibration read from the character
  glb root extras 'playthru_retarget' (or --calib JSON): torso_base root|hipmid, rest_pitch_deg {bone: deg}. Default = old behaviour
  (byte-identical anim verified). charlie.glb: root extras {torso_base hipmid, rest_pitch_deg Neck 8 Head 12}; BIN chunk and all other
  JSON identical. Backup charlie.glb.pre_upright.bak. Trial sheets: sheet_hipmid.png, sheet_head.png (n8h12 chosen; n6h18 = chin up).

## SHARED CHANGE (2026-12-02 20:56)
- bakeoff/common/characters/charlie.glb: ONLY new root-level glTF `extras.playthru_retarget` = {"torso_base": "hipmid",
  "rest_pitch_deg": {"Neck": 8, "Head": 12}}. Mesh, skin, skeleton, hair_hatless nodes, textures: byte-identical (BIN chunk equal).
  Existing Charlie anims stay valid and unchanged (they play exactly as before). Old file: charlie.glb.pre_upright.bak.
- ~/Documents/playthru/motion/retarget.py: reads that calibration (new --calib JSON overrides). Characters without the extras: identical.
- Effect: any Charlie take retargeted from now on (motion/retarget.py) stands upright (trunk = mocap actor's lean, head level).
  To get it in an existing Charlie clip: just re-run the same retarget command (e.g. bench tools/build_cand.sh, drop/build_drop.py,
  act3 bakes). To reproduce the old hunched result: --calib '{"torso_base":"root","rest_pitch_deg":{}}'.
- 21:15 POCKETS (playthru, generic): reach.gd target space "skin" (rest-space point + skin weights {bone: w}: rides the skinned
  surface like a vertex, LBS of the bones' skin transforms); reach layer dump_series() -> runner make_dumper adds series
  reach_<Hand> = [target palm, achieved palm, (w, wrist deg)]. Backups out/cf_mc2/charlie/{reach.gd,runner.gd,retarget.py}.pre_*.bak.
  vibesong: tools/cast_fix/charlie_cfg.py (pocket spot on charlie.glb front jeans, inset 2 cm, weights LeftUpLeg .89/Hips .11,
  fingers down+toward fly, palm to thigh, pole out/back, out for the run with blend, press back in), charlie_pockets.sh, pocket_qa.py.
  New set sets/charlie_proud.json. Building charlie_up_neutral / charlie_up_proud (build_cand.sh ... render).
- 21:20 built + rendered charlie_up_neutral, charlie_up_proud (out/r_charlie_up_{neutral,proud}/bench.mp4). Posture (posture_table.py):
  up_neutral trunk idle/walk/run -0.2/2.1/15.3 deg (actor -0.6/1.7/14.9; old 8.6/10.9/24.1), head fwd of hips 1.1/3.4/18 cm (old
  12.8/15.1/29.4), neck-head lean 6.9/7.1/21 (old 29.4/29.6/43.6). QA: feet 7.62 FAIL same as old (crossfades), pops 0, angles PASS;
  b self WARN 0.037 (right hand swings 3.7 cm into Spine1 capsule during the Neutral RUN: torso now upright; old 0.005).
  bench_compare.png = old neutral / up neutral / old rec / up proud.
- 21:25 pockets v1 (spot y .742, inset 2 cm): arm 5 cm short (palm-target median 5 cm), fingers on the thigh surface. v2 spot y .78:
  reach OK (0.9 cm) but fingertips poke through the denim. v3 spot x .13 y .78, inset 2.5 cm, fingers dive 0.3 into the thigh,
  curl 35: palm-target median 0.6/1.4 cm, fingers outside 0.8 % / 5 %, wrist max 27/24 deg.
- 21:40 pockets v3 accepted: close stills out/cf_mc2/charlie/st_v3_r.png (his right side) / st_v3_f.png (front 3/4): hands enter the
  pocket mouths under the tee hem, fingers hidden, knuckles at the opening; slight jagged hand/denim edge at 3-4x (no cloth
  deformation at the pocket mouth: a game-style intersection). Hands leave the pockets 98.76-99.11 (blend) for the Neutral run and
  slide back in along the finger direction 102.36-102.71 (press 5 cm). Rendering charlie_up_pockets (render_cand.sh).
  Final posture (posture_table.py, walk mean): up_neutral trunk 2.1 (actor 1.7), up_proud 0.1 (actor -0.4), up_pockets 9.5 (= the
  HandsInPockets actor's own walk lean 9.5; old rec 18.1). Neck-head lean walk 7.1 / 0.7 / 4.0 (old 26-30).
- 21:50 DONE. Clips: bakeoff/motion_canon/out/r_charlie_up_{neutral,proud,pockets}/bench.mp4 (old r_charlie_* untouched).
  Stills: out/cf_mc2/charlie/posture_before_after.png, bench_compare.png, bench_pockets.png, st_v3_r.png, st_v3_f.png.
  Pocket QA (pocket_qa.py, frames fully in): palm-target median 0.6 L / 1.4 R cm (p95 2.4/2.0), wrist max 27/24 deg, finger samples
  outside the denim 0.8 % / 5.0 % (worst 1.2 cm). QA run.py: pops 0, angles PASS, feet FAIL 7.62/5.69/7.07 cm = same as the old
  candidates (walk<->run crossfades), self WARN 0.037 (neutral run arm swing into Spine1) on up_neutral/up_pockets, PASS on proud.
  Rebuild pockets: tools/cast_fix/charlie_pockets.sh charlie_up_pockets sets/charlie_rec.json 224-236,244-253 render.
