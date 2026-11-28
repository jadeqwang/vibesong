# turn_join: engine -> Godot hand-off frame during THE TURN (approved by Jade 2026-11-28). Started 2026-11-28 (agent).
Brief: find + test the best join frame (engine render up to the join, Godot after) around 81.30-81.75 s; joined clips in context
79.8-83.0; local page docs/pages/turn_join_local/. Rules: $0, sequential GPU (shared 3090), no edits in bakeoff/godot_look/look/ or
~/Documents/playthru, no engine default changes, no commits.
Own dirs: bakeoff/turn_join/ (Godot project = snapshot COPY of bakeoff/godot_look/{project.godot,look/,scripts/} md5-identical,
tools/ = copies of godot_look tools with FROM/TO env params on dump_ui/dump_maps/dump_bursts), docs/pages/turn_join_local/.
## Log
- 08:45 setup: bakeoff/turn_join created (run_chain.sh = export 81.30-83.00 -> maps -> bursts -> ui -> prep -> Godot j1 (show cam, 51 frames) -> engine render 79.8-83.0 v7 mblur 8 + PNGs). Trio cam skipped: trio.mjs override needs all 3 heroes visible, they appear only at 81.625/81.8, so before that trio == show.
- 08:49 engine-side export DONE (export 58 s, maps 23 s, bursts 109 s, ui 28 s: 19 UI plates, prep): world/ 1.1 GB, 244 objs 13.4M verts, 52 frames 81.300-83.000. Re-run: ./run_chain.sh export maps bursts ui prep
- 08:56 renders DONE: Godot j1 show 81.30-82.967 (51 frames x 8 sub) 349 s; engine 79.8-83.0 (96 frames, mblur 8, PNGs out/eng/fr + out/eng/show_798_830.mp4) 49 s. Re-run: ./run_chain.sh godot engine
- 09:00 j1 metrics (tools/join_metrics.py j1, PNG vs PNG): per-frame dE2000 min 1.99 at 81.400 (SSIM .947), 2.45 at 81.30, rising 81.5 -> 3.19 at 81.633, 2.3 by 81.9.
  FOUND: the yellow/white ruler dashes on the front causeway edge (turnProps MeshBasic, transparent + alphaTest 0.5) are MISSING in Godot (also in the
  look test l3 = pre-existing look-port bug): post3d.gdshader is a transparent full-screen quad reading hint_screen_texture (= opaque pass only), so every
  transparent object (10 alpha-tested + 7 blended in this export) is overwritten. FIX in my COPY only (bakeoff/turn_join/look, flag --transpfix 1, default off):
  alpha-tested MeshBasic -> opaque pass + ALPHA_SCISSOR (world.gdshaderinc #ifdef SCISSOR), post_mat.render_priority = -128 so blended ones draw after
  the post quad. Verified one frame (81.40): dashes back. NOT applied to bakeoff/godot_look/look (another agent's) -> tell Phase 1 / Look addon.
- 09:00 RUNNING Godot j2 = j1 + --transpfix 1:  ./render_join.sh j2 --transpfix 1
- 09:07 j2 rendered (Godot 81.30-82.967 + --transpfix 1, ~6 min). j2 metrics: min dE 1.78 at 81.400 (SSIM .955, pop10 0.9%); the 81.53-81.73 rise (to 3.12) = sea glitter + right-side rails/sky entering the frame as the camera whips (right half of the frame). Heroes: Jade+Max appear 81.633 in both, Charlie (chute = engine world mesh in both) -> cast at 81.8 in both; poses match closely (crops). Engine-only oddity: one dark-green cypress behind the heroes at 81.833 (pale in Godot).
- 09:10 DONE. CHOSEN: Godot from 81.3667 with a 4-frame crossfade (81.3667/81.40/81.4333/81.4667 = 20/40/60/80% Godot, pure Godot from 81.500).
  Window mean dE2000 1.92 (worst p95 5.9, min SSIM .948) vs the 81.40 + 5-frame idea 2.15 (7.4, .929); hard cut 81.40 = 1.78 in one frame.
  Why: dE minimum 1.78 at 81.40 (j2); from 81.53 the right half (sea glitter, rails, sky glow) comes into view and the difference climbs to 3.1 by 81.63.
  Clips: python tools/make_clips.py j2 tj1 eng x:81.3667:4 x:81.4:5 x:81.4:0 ; python tools/make_clips.py j1 tj1nofix x:81.3667:4  (56 s)
  Page docs/pages/turn_join_local/index.html (version tj1; abswitch; normal + 1/4 speed + strips + table); headless check OK (10 videos readyState 4, no errors).
## HOW TO RE-RUN (from bakeoff/turn_join/)
  ./run_chain.sh export maps bursts ui prep   (engine-side world 81.30-83.00, ~4 min)
  ./run_chain.sh godot engine                 (Godot j1 = plain look copy, 350 s; engine 79.8-83.0 PNG+mp4, 49 s)
  ./render_join.sh j2 --transpfix 1           (Godot with the transparency fix, ~6 min)
  /home/jade/Documents/vibesong/.venv/bin/python tools/join_metrics.py j2   (-> out/j2/join_metrics.{csv,json}, join_candidates.md, dmaps/)
  then make_clips.py as above. Debug: node tools/pick.mjs <t> x,y ...  (engine raycast: which object is under a pixel)
