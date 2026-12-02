# Handoff 2026-12-02 (round 7): Charlie hair round 3 APPROVED; native world v8 clip + native act-3 behaviour built

Read this first. vibesong committed (not pushed: push when Jade says, as usual). playthru: local commit, NOT pushed.
Nothing running at handoff (option-A agent's work is complete on disk; its final report may not have arrived). Spend this round $0.
Older context: docs/handoff_2026-12-02_round6.md (hair round 2, parked list), round5/round4 (v8 feet, native act-3 world).
Machine is SHARED with another Claude session: GPU/Blender/Godot via `flock /tmp/vibesong-gpu.lock <cmd>` after `nvidia-smi`;
`df -h /` (213 GB free at handoff). Python tools in bakeoff/godot_native use `.venv/bin/python` (system python has no numpy).

## Done this round
1. **Charlie hair colour round 3 — Jade: "charlie hair round 3 looks good!"**
   - Her real complaint (clarified): straight on, beige flaps at the temples read as "an extra pair of floppy bunny ears". It was NOT the
     hairline. Cause: the scan's old temple/sideburn hair is a plateau 10-15 mm proud of the face (eyebrow end -> front of ear), painted skin.
   - Fix (texture only; glbcmp: 133 parts same, only hair_hatless_P13_tex differs): `ledge_mask()` + `face_ledge_mask()` in
     bakeoff/common/tools/hair_hatless.py; ledge = `VAR P13 hairzone.ledge` (fit by _work/haircolor/r3/ledge_fit2.py). Above the ledge = hair,
     flat skin below = skin (round 1's painted sideburn tab is now skin). Beige on protruding temple hair 34.4% -> 0.76%; Godot front head 9.3% -> 0.06%.
   - Installed: bakeoff/common/characters/charlie.glb, engine/assets/cast_gltf/charlie_w.glb (+MANIFEST md5 3d9dfef1ef79).
     Backups *.pre_haircolor3.glb. Log engine/checkpoints/charlie_hair_color.md "Round 3". Work dir bakeoff/common/_work/haircolor/r3 (~425 MB).
   - playthru port: cast/hair_variants.py + cast/character.schema.json (port test diff 0.0); vibesong cfg charlie.playthru.json P13.hairzone.ledge.
   - Left as is (moot per Jade): hairline bands under quiff / above ear / nape. Minor: a few pale streaks + jagged edge at Charlie's right
     temple (viewer's left) straight on. Jade didn't flag them.
   - Eyeball page docs/pages/eyeball_check_local 2026-12-02g, groups HC3*. Pages built by playthru review/review.py now OPEN ON THE NEWEST
     GROUP (Jade looked at the old round-1 group at the top); same patch applied by hand to the current eyeball index.html.
2. **Option A: native world clip with v8 feet (gw3-v8).** Log engine/checkpoints/native_world_v8.md.
   - Wiring was already v8 (render_clip.sh PRESET=v8); no code change. Clip out/nat3 (991 s; gw2 1036 s). World identical to gw2 (vs engine
     world dE 2.220 / SSIM .922 = gw2). Landing 84.3500.
   - QA (new tools/qa_v8.py + native pose dumps): Jade pops FAIL 3 -> 2 (82.333 35.7 cm toe snap GONE). Left: 84.800 RightHandMiddle1 (fast
     smooth arm) and the 86.03-86.07 right-knee kink (in v7 AND v8). Jade feet WARN -> PASS (0.75 cm, 0 sinks). Gravity 11.28 (PASS, at limit).
     Max feet slide 3.78 -> 2.11 WARN; Charlie 1 pop (hat throw, same as before), feet 4.35 WARN.
   - Page docs/pages/godot_world_port_local/ version gw3-v8-2026-12-02 (engine | gw2 v7 feet | gw3 v8 feet, jump buttons, speeds). Jade hasn't seen it.
   - Rendered with round-2 Charlie hair (sha 8ae61c89...). Re-render (`./render_clip.sh <tag> --native all`) to show round-3 hair.
3. **Option B: native act-3 behaviour 81.367-86.385, behind `--bhv native` (default OFF).** Log engine/checkpoints/godot_native_behaviour.md.
   - Every per-frame behaviour previously replayed from the oracle now runs in Godot: builders/act3/{act3_bhv,turn_bhv,fx_bhv,look_bhv,
     look_glob,walk_root,heroes_src}.gd, wired in look/native_main.gd (flags --bhv native, --hero_src engine, --bhv_mblur N).
     Reusable layer in playthru godot/addons/playthru/behaviour/ (cue, scene_state, behaviour base, burst, beam, three_cam).
   - State parity exact (objects 1e-4 u, camera 5e-7 u, globals <=5e-7, bursts match; one footfall puff 0.12 u off at 82.294).
   - Pixel parity CONFIRMED by coordinator at handoff: stills bhv1e (behaviour on, engine hero source) vs nat3s (gw2 path) world dE 0.067,
     SSIM .997 -> the clip-level gap (bhv1 vs nat3 world dE 1.57) is from (a) grain time, fixed in native_main but not re-rendered, and
     (b) beams now starting at the Godot cast's guitar/hand (0.3-0.55 m from the engine's cast).
   - NOT done: re-render `./render_clip.sh bhv2 --native all --bhv native` + `.venv/bin/python tools/clip_metrics.py bhv2`; page version on
     godot_world_port_local (use make_page_v3.py style; page has no review.json); HUD-shatter plates still engine (81.40-81.90); nothing
     ported at/after 86.385. Render time bhv1 2028 s vs 991 s unexplained (probably GPU sharing).

## Open for Jade
- gw3-v8 page (v8 feet in the native world clip): look when convenient.
- Option B questions (coordinator recommendations in brackets):
  1. Beams from the Godot cast's guitar/hand, or from the engine cast's positions for pixel parity? [Godot cast]
  2. HUD-shatter plates 81.40-81.90: keep engine plates (pre-turn 2D scope) or port? [keep]
  3. Make `--bhv native` default after the bhv2 re-render matches? [decide after she watches]
- Push vibesong / playthru?

## Next options
- Finish B: bhv2 re-render (with round-3 hair) + page version, then her default call.
- Remaining v8 pops: 86.03-86.07 right-knee kink, 84.80 hand speed.
- Rest of act 3 natively (from 86.385: act3.drop camera/look, 4th click); Phase 2 addon; full playthru rebuild of Charlie.

## How Jade likes to work (unchanged; see memory dir)
Delegate to background agents, relay conclusions; agents $0 unless approved, checkpoint with timestamps, coordinator commits.
Reviews by watching switchable 540p variants; when sending her to a page, name the exact group button (pages open on the newest group now).
Deletes outside scratchpad: give her a `! rm ...` line, and check no page still needs the files (review pages hard-link gitignored clips).
