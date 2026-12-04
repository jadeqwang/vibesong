# Concepts build r12 (half-2 approved concepts): room test rules, stationery bugs, Eraser, crowd + desk edges
Agent: concepts-build r12 (Opus), 2026-12-03 night. Brief docs/briefs/concepts_build_r12.md. No commits. $0.

## Log
- 2026-12-03 23:xx start. Read brief, handoff r11, decisions (concepts-r2 all YES), world doc 9-11, drawn_look checkpoint, bug RIG interface
  (native_battle_rig.md), build_bugs.py, db_bugs.py, render_db.sh, playthru drawn README + runner.
- PLAN: (1) Room A v2 (--look drawn, native): events regenerated so each rule reads on its own (puzzles RAISE = pop-up waves, music
  CLEANS = chord rings, dance COLOURS = on-beat footprints), + shader tuning of the known issues. (2)+(3) Blender subagents: stationery
  bugs (same skeleton as the proxies -> existing retargeted dance anims drive them unchanged) and Eraser + desk props (tape-roll stage,
  two books). (4) Standalone lookdev set (playthru runner project bakeoff/concepts_r12/godot): drawn amphitheatre + tape-roll stage +
  books at the edges + string-light crowd + five stationery bugs dancing the db1 battle anims (drawer -> befriended as each locks) + band.
- 23:30 spawned 2 Blender subagents (Opus): stationery bugs (checkpoint concepts_build_r12_bugs.md, out bakeoff/common/bugs/stationery/) + Eraser/tape stage/books (concepts_build_r12_eraser.md, out bakeoff/common/desk/).
- 23:50 Room A v2: playthru drawn/footsteps.gd (stateless on-beat prints from contacts + song_hips), completion MAX 128->256; drawn_look.gd (r12) 'steps' + 'raise' (BLANK ring lies flat until the solve wave); make_events_rooma.py --v2 -> events_rooma_v2.json. Lookdev set: bakeoff/concepts_r12/{godot (runner project, set/stage_set.gd), tools/make_run.py, render_set.sh}; playthru prop/string_lights.gd. Headless smoke test OK (21 chars, 125 prints, 766 bulbs).
- 00:20 set stills s1: works (21 chars, 766 bulbs, desk glbs); problems: white blowout from ~113.7 (suspect glow), sun behind cavea, rows read as pleats. Fixes: glow off by default (--glow 1), sun from camera side, spill 0.6. Room A r12b: raise ring 19-70 m not visible in shot -> ring 19-160 m, wave 45 m/s. Stationery + desk glbs landing (subagents still working).
- 00:50 desk agent DONE: bakeoff/common/desk/{eraser,tape_stage,book_syntax,book_manual}.glb, sheet out/desk_contact_sheet.jpg, log concepts_build_r12_eraser.md. Set: Eraser grimy/clean via --eraser 1 [--eraser_clean 1]; glTF LampLight tamed (was 217 cd -> whiteout suspect).
- 01:00 Room A v2 full render queued: render_room.sh r12 (4 parts, separate lock holds), log out/drawn/r12_run.log
- 01:10 bugs agent DONE: stationery glbs (both states, link_seg_1..4 + drawer), skeleton identical; set mutes Neck/Head on bugs; lamp tamed. Log concepts_build_r12_bugs.md, sheet stationery/out/stationery_sheet.jpg.
- 01:25 set s4 OK (whiteout was the glTF LampLight). Added hue discs (deck + orchestra) so prints/wave show colour; prints g 0.75. Full set render queued render_set.sh r12 + Eraser stills er/er2.
- 00:53 set clip r12 rendered (267 f, 0 errors) but hue discs invisible (reversed winding: saw tape core). Fixed winding; test still s5 117.9 queued; re-render set after.
- 01:05 hue disc pastel (sat .34, banded); re-render set as r12b. Room A r12 done, eraser stills er/er2 done.
- 01:11 set r12b final (pastel prints + unison wave read). Page docs/pages/concepts_half2_local version concepts-r3-build-2026-12-04 built (tools/page.py); r2 kept as index_r2.html.
