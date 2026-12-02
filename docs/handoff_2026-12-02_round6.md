# Handoff 2026-12-02 (round 6): Charlie front-view hair done; next = Jade's pick from parked list

Read this first. Both repos committed and pushed. Nothing running. Spend this round $0.
Older context: docs/handoff_2026-11-28_round5.md (v8 feet default, hair round 1), round4 (playthru wiring, native act-3 world).
Machine is SHARED with another Claude session: GPU/Blender renders via `flock /tmp/vibesong-gpu.lock <cmd>` after `nvidia-smi`;
check `df -h /` (63 GB free at start of this round).

## Done this round
- **Charlie hair colour round 2** (vibesong a92548a): the front-view beige was all on the scalp shell (copy of hidden body faces under
  the hair). Round 1 gave it only a side hairline; at the front, the soft ray-cast cover mask left a beige band under the fringe,
  skin-painted shell slivers poking out at the forehead corners (the "orange locks"), plus ~300 pale texels on fringe-lock edges.
  Fix in bakeoff/common/tools/hair_hatless.py: `front_mask()` (front hairline from charlie_youtube_interview.png, z~1.52 = existing
  fringe edge, forehead not lowered), `graft_fix` (pale lock-edge texels -> hair median), side edge `strand` (strokes instead of sawtooth).
  Only the P13 hair texture changed (glbcmp: 133 parts same, 1 image differs). Shape/face/UVs untouched.
  Skin-in-hair: Blender front 4.40% -> 0.24% (2x face crop 8.64% -> 0.38%), turntable 0.88% -> 0.07%, Godot trio cap-off 0.68% -> 0.09%,
  Godot front close-up 8.5% -> 0.22%. Residual = anti-aliased edge px.
  Installed: bakeoff/common/characters/charlie.glb, engine/assets/cast_gltf/charlie_w.glb (+MANIFEST). Backup charlie.pre_haircolor2.glb.
- Eyeball page docs/pages/eyeball_check_local **2026-11-28z**: groups HC2 (Blender front sweep, default), HC2trio, HC2head + section
  "Charlie hair colour round 2". Media = gitignored hard links to bakeoff/common/_work/haircolor/r2/media.
- **playthru**: hairzone pass ported to cast/hair_variants.py (+ schema key `hairzone`); vibesong cfg tools/cfg/charlie.playthru.json
  P13.hairzone filled. Port test identical to vibesong output; a full playthru rebuild of Charlie was NOT run.
- Log: engine/checkpoints/charlie_hair_color.md ("Round 2"). Work dir bakeoff/common/_work/haircolor/r2 (110 MB).

## Open for Jade
- Review page 2026-11-28z (HC2 groups). Jade has not yet seen round 2.
- Temple skin strip (eye -> side hairline) keeps faint streaks at ~45 deg: scan sideburn relief in the geometry; photo says skin, left skin.
- Side hairline edge style changed (sawtooth -> hair strokes); check she likes it.

## Next options (unchanged from round 4/5; ask Jade which)
- Re-render the native world clip with v8 feet (not done since v8 became default).
- Native scene behaviour for 81.367-86.385; native render cost/culling; addon tidy-up; rest of act 3; Phase 2 addon.
- v8 open: Jade's placement path vs her clip root motion (v8 hides the 40 cm drift); playthru-runner jump gravity 11.30 vs WARN 11.28.
- Optional: full playthru rebuild of Charlie to confirm the port end-to-end.

## How Jade likes to work (unchanged; see memory dir)
Delegate to background agents, relay conclusions; agents $0 unless approved, checkpoint with timestamps, coordinator commits.
Reviews by watching switchable 540p variants. Deletes outside scratchpad: give her a `! rm ...` line, and check no page still needs
the files (review pages hard-link gitignored clips).
