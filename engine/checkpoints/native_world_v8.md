# native_world_v8: re-render the native Godot act-3 world clip (81.367-86.385, bakeoff/godot_native/) with preset v8 (gw3-v8). Agent, 2026-12-02.
Brief: coordinator option A from docs/handoff_2026-12-02_round6.md. $0. No commits. Shared GPU (flock), parallel agents: Charlie hair
(may replace bakeoff/common/characters/charlie.glb: don't touch) + native scene behaviour (don't edit scene/behaviour scripts).

## Log
- 10:51 read handoffs r4/r5/r6, godot_world_port.md, feet_pops_v8.md.
- 10:51 WIRING: already v8. render_clip.sh defaults PRESET=v8 (90a0ee8) -> look/presets_v7_snapshot.json v8 gargs = v7 + `--feet blend`;
  scripts/hero.gd == bakeoff/godot/scripts/hero.gd (byte-identical, v8 code); nat2 (gw2) log has no "feet blend" line = rendered v7
  (gw2 dcf3c65 predates v8). No wiring edit needed. (Stale note in presets json "awaiting Jade, not default" left as is.)
  gw2 had NO pose QA (native_main has no pose dumper); gw2 numbers = tools/clip_metrics.py (vs engine / o1 oracle / nat1).
- 10:52 disk 216 GB free; GPU idle-ish (29%, no compute apps). charlie.glb before launch: mtime 2026-11-28 21:53:55, sha256 8ae61c89...b7e8.
- 10:52 LAUNCHED render nat3 = `./render_clip.sh nat3 --native all` (same as gw2/nat2; PRESET default v8). Log confirms
  "[hero jade] feet blend: ankle min 0.0693, planted 0.0993" (v8 active). charlie.glb at load (10:53 recheck): unchanged,
  mtime 2026-11-28 21:53:55, sha256 8ae61c89a69a8eceb17f8c6a37412efb0c859471ca6e79f52649cfc63b7bc7e8 (= hair round 2; NOTE gw2/nat2
  was rendered earlier on 11-28 with the pre-haircolor charlie.glb, so Charlie's hair texture also differs nat2 -> nat3).
- 10:53 pose QA tooling (NEW files only, no scene/behaviour script edited): tools/native_pose_dump.gd (extends look/native_main.gd,
  dumps heroes at the native clip's own 30 Hz output-frame times, hero + physics clocks exactly as in a render), .tscn, tools/pose_dump.sh
  (PRESET like render_clip.sh, --oracle 0 world-less for speed), tools/pose_dumper.gd (verbatim copy of bakeoff/godot/scripts/dumper.gd).
  Queued (flock, after nat3): pd_v8, pd_v7.
- 10:54 queued join still nat3tj (`./stills.sh nat3tj 2 --native all --world ../turn_join/world --oracle_map out/oracle_map_turn_join.json`).
  NEW tools/make_page_v3.py (page gw3: engine | native gw2 (v7 feet) | native gw3 (v8 feet), pop-time 2x crops gw2|gw3, QA table, clip metrics).
  Note: out/nat2/show PNGs were deleted earlier (disk) -> gw3-vs-gw2 via mp4 decodes (identical frames encode identically: gw2 vs gw1 = 0.000).
  Render speed ~10 frames/min -> nat3 ETA ~11:08.
- 10:55 NEW tools/qa_v8.py (check.py on both native dumps, landing lines, joint-diff vs the 120 Hz bakeoff/godot v7/v8 dumps -> out/qa_v8/summary.json).
- 11:09 nat3 DONE 991 s (gw2 1036 s), 150 frames, out/nat3/show.mp4; landing 84.3500 (= gw2).
- 11:11 clip_metrics nat3 (mp4 vs mp4): vs engine world dE 2.220 (p95 3.13) SSIM .922 / full 2.80 .891 (= gw2 2.218/3.13/.922/2.80/.892);
  vs o1 oracle world 1.155 (gw2 1.15); vs nat2 world 0.985 full 1.33. The nat3-vs-nat2 world residual = x264 noise: diff maps show
  zero above the heroes in early frames (macroblock rows untouched), fine grain elsewhere, large only on the heroes (Jade's legs/feet).
  PNG-level check needs nat2 PNGs (deleted) -> queued PNG stills PRESET=v7 s7 vs v8 s8 at k 30,75,120 to confirm world pixel-identity.
  NOTE parallel behaviour agent edited look/native_main.gd from 10:55 (after nat3 loaded its scripts at 10:52; their --bhv path is
  default-off). My pose dumps (launched later) DO load their edited native_main.gd (default path unchanged per their diff).
- 11:58 pose dumps done (pd_v8 1874 s, pd_v7 1976 s: CPU surface skinning every sample; 259 MB each), join still nat3tj done. Landing 84.3500 in both.
- 12:00 QA (tools/qa_v8.py pd_v7 pd_v8 nat2 nat3 -> out/qa_v8/summary.json; reports bakeoff/qa/out/native_pd_v7.md / native_pd_v8.md, 30 Hz):
  Jade pops FAIL 3 -> FAIL 2: 82.333 RightFoot 35.7 cm snap GONE; left in both: 84.800 RightHandMiddle1 26.2 (fast smooth arm, 30-40 cm/frame
  sustained) and the 86.03-86.07 right-knee kink (~23 cm in one 30 Hz frame in v7 AND v8; v7 flagged it as 86.100 RightToe_End, v8 as 86.067
  RightLeg; 120 Hz godot_v8 passes it as two 5.8 cm steps). Jade feet WARN 1.53 cm 6 sinks -> PASS 0.75 cm 0 sinks. Gravity 11.24 -> 11.28 (PASS,
  at limit). Landing 84.3500 (plan 84.352) render+dump, both. Max pops 0/0, feet slide 3.78 -> 2.11 WARN; Charlie pops 1/1 (84.8 hat-throw
  forearm, same), feet 4.26 -> 4.35 WARN. Native vs 120 Hz bakeoff/godot dumps: max joint diff jade 5.4/6.4 cm (toe tips), max 2.4/1.7, charlie 1.0/1.2.
- 11:59 PAGE gw3-v8: tools/make_page_v3.py nat3 nat3tj gw3 gw2 nat2 o1 out/qa_v8/summary.json -> docs/pages/godot_world_port_local/index.html
  (engine | native gw2 v7 feet | native gw3 v8 feet, jump buttons 82.1/83.0/84.4, speed 1/0.5/0.25x; abswitch version 'gw3-v8-2026-12-02'),
  media/native_gw3.mp4 (gitignored, composite like gw2's), crops_gw3.jpg + metrics_gw3.json (not ignored, like stills_gw2.jpg). JS parses, refs exist.
  Page no longer shows oracle/gw1 buttons (files kept in media/).
- 12-03 13:52 PNG stills s7 (PRESET v7) vs s8 (v8), k 30/75/120, --native all: world (hero mask +24 px excluded) 5 / 333 / 25 px differ,
  max 1 / 1 / 21 levels (the 21 = a few px of hero shadow/contact outside the mask) -> world pixel-identical; only the heroes change.
  The nat3-vs-nat2 mp4 world residual (dE 0.98) is encoder noise. DONE. Nothing committed (coordinator commits).
  Disk to free later (scratch, not used by the page): out/pd_v7, out/pd_v8 (259 MB pose json each + show/), out/s7, out/s8, out/nat3/show_mp4.
  Keep out/nat3/show (PNGs: page crops + future PNG-level comparisons), out/nat3tj.
