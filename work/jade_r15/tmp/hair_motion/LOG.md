# hair_motion checkpoint (TEST: back decal vs hair swing, decision J1)
- aj11 has the 28 Spring_Hair bones (7 chains x 4); JadeHair 21,274 / 43,951 verts weighted to them. No fix needed.
- Decal mask: jacket texture (JadeJacket2_tex, 2048) colour-keyed -> mask/decal_mask_uv.png (G = back dot 109,805 px, R = RARE EARTH lettering).
- Motions (playthru retarget.py onto aj11, anim/*.glb):
  run   = loco_compose jade_rec set (100STYLE Strutting_FR, Jade's canonical run), seq takes/seq_run.json (idle 2 beats, run 12)
  spin  = CMU 103_06 (436 deg hip turn in 2 s, head upright), clip 3.33 s + hold
  dance = Mixamo Northern Soul (mx_jade_northern_soul), 16 s
- Godot: godot/motion.gd (extends viewer.gd copy): manual anim + skeleton advance at 60 Hz, 30 fps out, passes beauty / mask / nohair.
- GOTCHA: gpu_yield.sh's pgrep 'Godot_v4.*--glb' matches any shell whose command text contains that string -> it waits forever on itself.
- 12:50 coordinator: aj11 crop top pokes through the jacket back. SWITCHED to aj12 (Astra fix, build/aj12.glb, same decal artwork: mask identical).
  Mask passes hide JadeTop2 (dot as designed); extra pass "masktop" keeps it (aj11-style bug number). aj11 retargets kept in anim/aj11/.
- Bonus: Astra's J1 previews aj12_j1b / aj12_j1c (shorter rear hair, same 28 spring bones) retargeted too (anim/*_j1b, *_j1c): springs-on runs.
- Cameras relative to the character's facing at t0 (run heading 90 = +X travel; spin/dance auto). back = 180, q34 = 135.
- Clips: run t 0.9-5.9, spin 0-4.5, dance (Northern Soul) 0.3-5.8. Render: ./render_all.sh (15-frame chunks via gpu_yield), then measure.py / penetration.py.
- 12-08 coordinator: BUG found. Springs only process on Godot's deferred skeleton update (once per drawn frame), not per skel.advance(); the chunked fast-forward handed them one huge step, so the hair restarted from rest every 15 frames (run_on visibility drops to 0 at f15/30/45..., mean |step| at boundaries 38.7 vs 8.8). All springs-on numbers before this are INVALID (moved to out/_bad_chunked). Fix: _step awaits a process frame per substep + one chunk per clip (rerender_on.sh). Springs-off results unaffected. Bone dump now via capture_mod.gd (last modifier = post-spring poses).
