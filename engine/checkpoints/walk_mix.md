# walk_mix: combined walk-dance (--walk mix), 81.4-86.4, 2026-11-25

Brief (coordinator): Max + Charlie = straight walk + guitar strum from C (Kling trio, GVHMR tracks C t3 striped/electric = Max, C t2 cap/acoustic
= Charlie); Jade = F walk (looped) + D jump-spin at the twirl (~83.6), clean blend, D arms through the jump; story beats kept (keyA arm keys
allowed); spread the trio like ref B (sub-option). Update from Jade: Charlie's acoustic in FRONT under --walk mix only (like Max's Strat),
hands on grip points, strum from the clip rhythm, free a hand for hat tip / throw. Defaults / r10 / r10+pants / keyA / mocapB bit-identical.
$0, no commits/artifacts. Page docs/pages/walk_mix_local/ (LOCAL). Work dir out/dev/walk_mix/.

## Log
- pre-edit copies out/dev/walk_mix/pre/ (turn.js, mocapB_extract.mjs). ident.sh pre|post (off, r10, r10+pants, keyA, mocapB; 11 stills each). GVHMR run on D (takes/D/take_1.json: crouch 0.96, air 1.2-1.68, land R 1.71, 2 spins 1.8-3.3, net yaw ~748).
- Composite takes: out/dev/walk_mix/work/compose.py -> out/dev/walk_mix/takes/{jade,charlie,max}.json + strum.json. Jade = F[20..67]
  (4 steps into F's own crouch) x D[23..82] (same crouch; tuck jump, land R, 2 spins, residual 25 deg spread) x F[8..62]; overlaps 5 frames
  aligned on pelvis ground point + facing. Max = C t3 [0..67] + 4 x [30..67]; Charlie = C t2 [0..66] + 4 x [30..66] (loop windows from
  work/loopsearch.py: pose + speed + contacts; first try from frame 11 stalled: C starts from standing).
- Extract: node tools/motion/mocapB_extract.mjs out/dev/walk_mix/work/mix_config.json -> assets/mocap/mocapMix/mix_rig.json (one-line
  edit in the extractor: CFG.out, default unchanged); assets/mocap/mocapMix/strum.json = copy of takes/strum.json.
- Engine: NEW src/core/motion/walkMix.js (copy of mocapB's track view + spread + strum-driven 'chord' layers + Charlie's guitar front via
  a per-figure userData.slung getter while the turn poses him). turn.js: 3 added lines (import, mixSetup, mixLayers) + `!MO.mix &&` on air.
  Flags: --walk mix (spread) | --walk mix0 (no spread).
- spread v2 (spread {jade [-10,4], charlie [4,-2], max [36,-8]}), D spin time-compressed x1.35 (compose 'fast'), spin arms eased 50% to a keyed lower carriage (mx_spin_arms). Probes pr/{c,d} (view pz = fixed world dir from the +z side). Show-cam stills st/{a,b}.
- clip mix1 (out/dev/walk_mix/clips/mix1.mp4 + grids) DONE; close-up video from pr/d (83.4-85.9, 24 fps, pz view).
- IDENTITY post: off / r10 / r10+pants / keyA / mocapB, 55/55 stills max diff 0 vs pre (ident_post.log).
- Clips: out/dev/walk_mix/clips/{mix1,mix0_1}.mp4 (+ _g1/_g2 grids). Page docs/pages/walk_mix_local/index.html (abswitch: current r10 |
  keyA | mocapB | mix | mix no spread; close-up video + grids). cur/keyA/mocapB clips copied from walk_keyA/clips/{cur,ka2} and mocap_r12/clips/mb_e.
- DONE. Verdict: spread frees Max (all three separate ~83.5-85.6); guitars played throughout; blend walk>crouch>tuck jump>land (84.35 bar)>double
  spin>walk is smooth. Weak: spin arms still wide-ish, twirl+spin long (~83.7-85.3), bunched ~83.0 and slight C/M overlap in the final wide,
  C strut is a plain walk. Tunables: walkMix.js MX (spread, spinTau/spinArms, rate), compose.py CFG (segments, fast, spin).
  Note: under --walk mix Charlie's guitar stays front for any later pose of the same figure once the turn ran (getter uses last turn t <= 86.7).
