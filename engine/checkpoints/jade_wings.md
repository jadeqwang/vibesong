STATUS: DONE (2026-11-27 ~15:50)
# jade_wings: "bat wings" on Jade's jacket (armpit/shoulder webbing stretch), 2026-11-27
Brief: confirm with close-ups, fix in bakeoff pipeline (rig.py/new step, re-exportable), backup jade.glb (*.pre_wings.bak), rebake
jade anims, pull into engine as a NEW selectable version (v4 kept), QA strands ~0, check.py no regressions, page bakeoff_engine_local.
Don't touch cast_gltf_guitar*.js / max / charlie. No commit/publish, $0.
## Log
- start: read godot_fix_thigh, characters/README, engine_gltf, walk_weight, rig.py, mesh_qa.py. sync.sh copies ALL heroes -> copy jade only.
- CONFIRMED (engine v4 close-ups, scratch cu1/sheet1_{L,R,B}): dark triangular membranes armpit->waist at 83.0/83.3 (R), 84.2-84.8 (back).
  Cause: rest mesh has NO inner-sleeve wall from the old cut (z~1.13) up to the armpit (~1.20): arm+torso fused, joined only at a front
  and a back crease; plus (a) zero-weight arm verts fell back to Spine 1.0 (elbow junctions), (b) a stray arm-classed vertex on the back
  + orphan hard 1.0 weights (shoulder-blade strands), (c) fill_cuts connectors bridging those junctions.
- Fix (scratch copy, work files mirrored in engine/out/dev/jade_wings/: rig_w.py, strands.py, run.sh ...): cfg "wings"
  {apex_dz, smooth_extra}: split along the crease plane up to armpit_z+apex_dz (band verts classed by plane x>|arm x|-arm_r_up),
  majority filter for stray verts, unweighted verts copy nearest same-class weights, 30 extra smoothing passes on z .95-1.30 not
  across the slit. Strands (my strands.py, 120 samples; old jade.glb 250 edges ever / 228 worst sample):
  t1 slit only 42/23; t3 apex .05 36/21; t5 +smooth30 22/20; t7 +copy fallback 9/8; t8 +majority 4/3 (all ~5.5 cm, front crease top).
  t8 holes 0 / flipped 0 / nonmanifold 0. Next: visual check t8 (engine v5 via assets/cast_gltf/jade_w.glb temp), patch colours.
- ENGINE: cast_gltf.js +5 lines: ?gltf=v5 = v4 + jade_w.glb + jade_walkjump_w{,_song}.glb (backup out/dev/cast_gltf.js.pre_wings.bak).
- PORTED: bakeoff/common/tools/rig.py = rig_w.py (cfg-gated "wings", off for others; backup rig.py.pre_wings.bak), cfg/jade.json
  "wings": {"apex_dz":0.05,"smooth_extra":30} (backup .pre_wings.bak). jade.glb rebuilt (= t8 result: strands 4 ever / 3 worst, holes 0,
  verify_glb OK, head weights identical, 18 leg verts changed = old core-fallback verts). Backups: characters/jade.glb.pre_wings.bak,
  check/jade_contact.pre_wings.png, _work/jade/*.pre_wings.*, anim/_bak_pre_wings/. bake_anims.sh jade done; contact sheet redone
  (singles moved to check/_parts). README note added. Engine: assets/cast_gltf/jade_w.glb, jade_walkjump_w{,_song}.glb (v4 files untouched).
- Next: QA dump v5 vs v4 (check.py), renders show/trio v5, stills before/after, page.
- QA: GV=v5 qa.sh wg1 + GV=v4 qa.sh wg0 (same checker): only diffs = jade-charlie WARN 0.02 -> PASS 0.01, guitar_charlie jade.body
  0.033 -> 0.035 (WARN both); (h) jade strands 209 @41.4 cm growth (FAIL) -> 2 @5.0 cm (PASS), holes 0. compare: out/dev/engine_gltf/qa/cmp_wg0_wg1.md.
  (strap_* FAIL rows are the strap agent's new checks, same in v4.)
- Stills: out/dev/jade_wings/stills/{v4,v5}/{L,R,B}_jade_Spine1_<t>.png (83.0-85.4), pairs ba_{L,R,B}.png, ba_R843.png, ba_B844.png:
  wings gone at 84.2-84.8 back and 83.0/84.3 side.
- Rendering GV=v5 render.sh wg1 (bg) -> out/dev/engine_gltf/clips/{show,trio}_wg1.mp4. Next: page patch (new VER, egltf5 button, stills section).
- Renders DONE: out/dev/engine_gltf/clips/{show,trio}_wg1.mp4 (GV=v5; no --strap flag, same flags as v4 ww2).
- PAGE: docs/pages/bakeoff_engine_local/ VER 2026-11-27eg7 via out/dev/jade_wings/page_patch.py (additive patch of the live page: eg6
  files copied to eg7 names, new default button egltf5 "engine + glTF v5 (Jade jacket wings fixed, --gltf v5)", section "v5: Jade's
  jacket bat wings fixed" with before|after still pairs wings_ba_*). Backup index.html.pre_2026-11-27eg7.bak. pagecheck: all videos
  ready, no broken imgs, no errors. NOTE make_page.py does not know egltf5: a full make_page.py rebuild would drop it (re-run page_patch.py).
## Remaining
- Max/Charlie skinned strands WARN 117/104 (same mechanism likely; their cfgs could try "wings" -- not touched, other agent's files).
- Side wall under Jade's arm is faceted at close range when the arm is up (fill patch, flat white); 4 edges still >3x at the front
  crease top (~5 cm growth). Idle leaked render.js --serve processes from parallel closeup runs (~15:35) left running (could be other agents').
