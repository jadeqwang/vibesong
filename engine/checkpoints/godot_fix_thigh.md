STATUS: DONE (2026-11-26 23:10) -- jade.glb rebuilt + anims rebaked; guitar agent may render v3.

# godot_fix_thigh: Jade see-through thigh (handoff item 7, Jade only), 2026-11-26
## Done
- start: read handoff, bakeoff_godot.md, characters/README.txt, qa/README.md, rig.py (bridge faces DELF deleted after skinning).
## Next
- count open boundary loops on jade.glb, close-up render.
- CAUSE CONFIRMED (2 parts): (1) rig.py deletes ~790 arm/body bridge faces per side (rig_log *_bridge_faces 793/780) -> big open
  holes on both outer thighs (hand+forearm fused along the cargo pockets, ~15x25 cm) + ragged holes on the sleeves/hands;
  close-up with backface culling, arms swung: scratchpad old_sheet.png. (2) prep.py decimates the raw Hunyuan mesh WITHOUT welding:
  raw glb is watertight once welded at 1e-5 (0 boundary edges) but prep.blend has 77k boundary edges even welded -> UV-seam cracks
  all over the body (same likely for Max/Charlie, not touched).
- Plan: prep.py weld before decimate; rig.py fill the cut loops (patch + harmonic weights + texture patch in free atlas space).
- prep.py: weld (remove_doubles 2e-5) before decimate -> jade prep.blend watertight (0 boundary edges). Backups: characters/jade.glb.pre_thigh.bak,
  _work/jade/{prep,rig}.pre_thigh.blend, tools/{rig,prep}.py.pre_thigh.bak, anim/_bak_pre_thigh/.
- heat weights flaky on welded mesh: voxel 0.006/0.008 fail (59k unweighted), 0.007 OK (95) -> cfg jade voxel 0.007.
- after weld, rig cut leaves 17 loops >3 cm: thigh L/R (126/127 cm perim, all UpLeg), hand L/R (125/113, all arm), elbow-waist L/R
  (157/137 cm, MIXED arm+Spine runs), bun pencil-delete holes (16/20 cm), small finger/pocket bits.
- Writing tools/fill_cuts.py (called from rig.py): bowtie cleanup, CDT fill per run (+ connector for mixed loops), biharmonic
  positions, harmonic weights, separate 'patch' material + texture (atlas has no free space), colours = nearest same-side surface.
- fill_cuts.py working on _work/jade/try_fill.glb: CDT (outside triangles filtered by centroid: output_type arg ignored), Steiner
  points on pre-existing chords, flap removal passes -> 0 boundary / 0 nonmanifold / 0 flipped edges (old jade.glb: 79,274
  boundary edges, 3,545 loops). Next: visual check (scratchpad new_sheet.png), then make it the real jade.glb.
- fill colours: robust ring-median (skin/cuff paint near the cut ignored). Close-ups OK (scratchpad cu_sheet.png, mag_sheet.png = patch extents).
- NEW characters/jade.glb written by rig.py (cfg jade.json: voxel 0.007, fill_cuts true; patch texture _work/jade/rig_patch.png).
  verify_glb OK (61 joints, no neutral_bone, height 1.5996). Contact sheet characters/check/jade_contact.png (old: *.pre_thigh.png), weights look same.
- Next: bake_anims.sh jade, QA check function, Godot probe render.
- anims rebaked (bake_anims.sh jade, 22:59; old in anim/_bak_pre_thigh/).
- QA: bakeoff/qa/mesh_qa.py (new) + 3 hooks in check.py (run/md/compare, section (h)). Numbers (open holes >=1 cm / boundary edges):
  jade OLD 3291 / 79,274 -> NEW 0 / 0 (0 flipped, 0 non-manifold); max 3038 / 49,773; charlie 3032 / 46,522 (UV-seam cracks from
  unwelded decimation in prep.py -- not touched, out of scope). Skinned strand edges (>3x and >+3 cm) jade 209 @clip 2.87 = pre-existing
  armpit/shoulder web in the spin (old 247), not the thigh.
- Next: Godot probe render of Jade close-ups.
- Godot verify: close-ups (cam close:jade:left|right|front:1.0) at 82.3/82.8/83.3/84.0/84.35/84.5/84.8/85.1 ->
  bakeoff/godot/out/thighfix/*.png, sheets out/thighfix_{A,B,sheet_LR,sheet_F}.png: thighs solid, no see-through.
## Files changed
- bakeoff/common/tools/prep.py (weld before decimate), tools/rig.py (fill_cuts hook), NEW tools/fill_cuts.py, tools/cfg/jade.json
  (voxel 0.007, fill_cuts true); characters/jade.glb (+ check/jade_contact.png); _work/jade/{prep,rig}.blend, rig_patch.png;
  anim/jade_walkjump{,_song}.glb; NEW bakeoff/qa/mesh_qa.py + 3 hooks in qa/check.py (section h).
- Backups: characters/jade.glb.pre_thigh.bak, check/jade_contact.pre_thigh.png, _work/jade/*.pre_thigh.blend, tools/*.pre_thigh.bak, anim/_bak_pre_thigh/.
## Remaining (not in scope)
- Max/Charlie have the same prep.py UV-seam cracks (3038/3032 open loops) + arm cut holes: re-run prep.py (now welds) + rig.py with
  "fill_cuts": true (heat voxel may need a retry value, see above) -- would change max/charlie.glb, so left for the guitar/char agent.
- Shoulder/armpit jacket web stretches in Jade's spin (strand edges 209, pre-existing; old 247). Patch texture is a blurred navy fill
  (slight shading creases at close range); hand palm patch slightly blotchy.
