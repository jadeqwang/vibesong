# guitar_natural_godot: port engine ?gltf=v3 natural guitar layer (cast_gltf_guitar3.js) to Godot bake-off, 2026-11-27
Flag: `--guitar natural` (Godot user arg; default = current v4 behaviour). No commits/publish/paid APIs.
## Log
- hair agent DONE (03:50). hero.gd backed up hero.gd.pre_natural.bak.
- plan: new scripts/guitar_natural.gd (RefCounted, takes the hero) + 3 hook lines in hero.gd; render.sh/qa.sh pass ${GARGS}.
- engine refs (t14): Max flex 27.5 abd 35 elev 51.1 elbow 96, guitar -> -0.100,0.186,0.105 tilt 20, strum x .085 y -.025;
  Charlie flex 27.5 abd 30 elev 43.1 elbow 93, guitar -> -0.090,0.200,0.068 tilt 12, strum .105 0; bump 3.8 / 15.7 cm.
- 04:xx code: bakeoff/godot/scripts/guitar_natural.gd (new, full port incl. final hingeMix 0.5 / amp .09/.085), hero.gd +3 hooks
  (flag parsed from OS user args `--guitar natural`; main.gd untouched: its parser just ignores it), render.sh/qa.sh/shots.sh pass ${GARGS:-}
  (backups *.pre_natural.bak for hero.gd/render.sh/qa.sh). Setup log matches engine: Max flex 27.5 abd 35 elev 51.1 elbow 96, guitar
  -> -0.100,0.183,0.105 tilt 20 (engine .186), strum .090 -.015 (engine .085 -.025), bump 3.9 (3.8); Charlie flex 27.5 abd 30 elev 43.1
  elbow 93 -> -0.090,0.199,0.066 tilt 12 (engine .200 .068), strum .105 0 (same), bump 14.8 (15.7). Setup ~3 s.
- QA: default run (tag v4def) dump byte-identical to out/v4/godot.pose.json. Flag tag n1 (bakeoff/qa/out/godot_n1.md, arm out/n1/arm.txt):
  strumming R elbow Max 126.6->97.0 / Charlie 130.8->96.3 (engine t16 98.5/96.5), wrist ext -39.5->0.1 / -31.7->-0.5, flex 54.2->32.4 / 39.7->33.1;
  fretting elbow 133.9->120.8 / 124.1->99.1 (t16 120.4/100.0), fret wrist -49/-48 -> -19/-19. guitar_max/charlie FAIL -> WARN (rows = t16's).
  Pops: Max 4->3 (84.75 RightForeArm pop gone), others same; no new pops. Render n1 next.
- render n1 (bakeoff/godot/out/n1/{show,trio}.mp4 + dump), close-ups out/n1cu/close:*.mp4, stills out/n1/stills + sheets out/n1/sheet_835.png, sheet_times.png.
- page: make_page.py --godot5 (backup make_page.py.pre_natural.bak; no-arg output identical to bk3) -> docs/pages/bakeoff_local VER 2026-11-27bk4,
  v5 button (default), v5 section (close-up abswitch hands_*_v5.mp4, sheets natural_v5_*.png, arm table v4/v5/engine t16, guitar QA v4 vs v5).
- DONE.
