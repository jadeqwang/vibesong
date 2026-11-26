# walk_keyA: hand-keyed walk-dance from the video refs (--walk keyA, layered on --pants v1), 2026-11-25

Brief (coordinator): hand-key a better walk-dance for the r10 heroes over 81.4-86.4 from refs B (ours, Veo), F (Jade side), D (Jade tuck
jump + spins). Flag `--walk keyA` (default off), render with `--cast r10 --pants v1 --walk keyA`. Agent (b) does `--walk mocapB` in
parallel: don't touch its files. Defaults / --cast r10 / --cast r10 --pants v1 bit-identical. $0, no commits, LOCAL page
docs/pages/walk_keyA_local/. Work dir out/dev/walk_keyA/.

## Log
- pre-edit copies out/dev/walk_keyA/pre/{turn,render,cast_r10,figure}.js. Identity: out/dev/walk_keyA/ident.sh pre|post (stills from the
  live tree before/after my edits: off, r10, r10+pants; 11 times each). Baseline (pre) rendered OK.
- ref grids (12 fps) out/dev/walk_keyA/work/ref/{B,F,D,P1}_g*.jpg. Beat grid 81.47 81.882 82.294 82.706(bar) 83.117 83.529 83.94
  84.352(bar) 84.763 85.174 85.585 85.997(bar) 86.408.
- Ref study: F = walk-walk-KNEE LIFT (passe) groove walk, bent elbows swinging opposite at waist height, chest twist; jump = tuck, arms
  pulled in, lands feet together under hips, soft knees, walks on. D = tuck jump with arms crossed at the chest, landing opens one arm
  out to the side; spins with arms out. B = bouncy step-touch with knee pops, Jade high kick (3.5-4.2 s) then heel-toe, Charlie lifts
  his cap, Max flings his strumming arm up overhead after a chord (3.9-4.6 s), end on a cute wrist-flick pose.
- Code: NEW src/core/heromodels/walk_keyA.js (WALK_KEYA, KA tunables, keyAClips, keyAWrap, keyALayers). Hooks (additive, gated):
  figure.js poseAt one line `if (track.post) track.post(P, t, this, st)` (only keyA track views set .post); turn.js: import, `const KAI`,
  keyAWrap in wrap(n) after pantsLand, keyAClips next to the v48 clips, keyALayers after the v48 twirl layers. render.js unchanged
  (--walk passthrough existed). keyA drops the UAL 'dance' groove layers.
- Moves: F knee-lift groove walk (R swing passe 38/62 deg, L small) + bent-elbow arm groove (2-beat keyed, phase from R strikes) + chest
  twist; B/E shoulder pop (alternating chest roll on the beat, head counter-roll), beat nod, pelvis drop on the swing side + root
  weight shift over the planted foot, sharper beat dip; D twirl arms (wind-up open -> crossed at chest), F soft landing dip, D left
  arm opens on landing; B kick (R swing 84.45-84.77, hip 82 knee straight) then heel-down step; B Max arm fling after chords 2 + 3;
  Charlie bow on the hat tip; B wrist-flick end pose 85.95.
- Clips: out/dev/walk_keyA/clips/{cur,p1v,ka2}.mp4 (clip.sh), probes out/dev/walk_keyA/pr/ (work/probe.mjs = pants_r12 probe copy, mont.py).
- IDENTITY post: off / r10 / r10+pants 33/33 stills max diff 0 vs pre (ident.sh).
- Page docs/pages/walk_keyA_local/index.html (current r10 | pants v1 | keyA | ref B, abswitch.js, side-view strips + grids). DONE.
- Verdict: groove, knee lifts and kick read clearly in side/close views; at the show camera the trio overlaps a lot (paths unchanged),
  so the upper-body groove and Max's fling are often half hidden, and the end wink + 2nd fling fall in/near the far wide after ~85.75.
  Twirl arm tuck is hard to see (fast, camera orbiting). Knee lift on every 2nd step may read busy at 1x. Next: spread lanes, tune KA.
