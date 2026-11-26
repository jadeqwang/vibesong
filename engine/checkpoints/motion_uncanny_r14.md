# motion_uncanny_r14: why every walk-dance variant reads uncanny / non-physical (measurement pass), 2026-11-26

Brief: measure (not guess) the 6 hypotheses of docs/handoff_2026-11-26_r13.md "NEXT SESSION" on the shared pipeline
(GVHMR take -> compose.py -> mocapB_extract.mjs -> walkMix.js/mocapB.js track view -> figure.js foot lock/IK -> render).
Work dir out/dev/motion_r14/ (work/ scripts, plots). $0, no commits, no artifacts. Page (if fix) docs/pages/motion_r14_local/.

## Log
- start: read handoff, walk_mix/mocapB/keyA/r11 checkpoints, walkMix.js, mocapB_extract.mjs, compose.py, figure.js.
  Early code facts: track view returns y = 0 always (vertical only from clip root dy); horizontal root = v44 path on a slowed
  clock (pace) + the take's surge around its smoothed track (NOT the take's own travel); beat warp = monotone cubic through
  strike->beat knots, rate clamp 0.6-1.9, no exemption for airborne frames; clip.sh renders at 30 fps.
- SOURCE g (work/src_fit.py -> out/dev/motion_r14/src_fit.json; raw GVHMR transl via mocap_r12 venv): ref D tuck jump air 1.21-1.67 s
  (12 frames, 0.50 s hang): pelvis g 5.4 m/s2 (raw GVHMR transl 5.3-5.7, i.e. NOT a smoothing artefact), COM (de Leva) 6.4-7.9;
  ref F's jump (2.83-3.29 s) pelvis 5.5, COM 7.4. Stub skeleton 1.75 m tall -> body-height units 3.1-4.5 BH/s2 vs real 6.1 BH/s2
  for a 1.6 m person: the AI REFS ARE ALREADY ~0.55-0.75 g. Independent 2D check (GVHMR kp2d, hip pixel y / standing pixel height):
  5.2-7.2 m/s2 at 1.6 m, and the hip trace has a FLAT 5-frame hang at the apex (321-325 px, f31-35): AI-video float, not ballistic.
  0.50 s hang would need a 0.31 m COM rise at 9.81; the take rises only ~0.12 m pelvis / ~0.2 m COM after takeoff.
- Smoothing: post_smpl gauss sigma 1.2 f + extractor root gauss 1.0 f: landing peak vertical accel raw 9.5 -> take 6.2 m/s2 (-35%),
  takeoff 27 -> 17 m/s2 (-37%). Impacts softened; g of the flight itself unchanged (5.3 raw vs 5.4 take).
- composite jade.json air 2.04-2.50 s: g 5.40 (same D frames, before the x1.35 'fast', which starts at D f42 = after landing ->
  the x1.35 only hits the spins, not the flight). mix_rig mx_jade air: 261.5 du/s2 = 5.16 m/s2 at K 50.68 du/m.
- UAL control (Quaternius UAL, game anim at 30 fps, extracted dy): Sprint flight 13-15 m/s2, Jog 12-12.4 m/s2: game anims sit at or
  ABOVE 1 g (snappy). Jump_Start/Loop/Land are a hang-loop (no single ballistic arc), so no UAL jump control.
- SCALE chain: K = 50.68 design/m (SMPL leg length -> RIG.hip 45.5), unit 0.766 world/design -> 38.8 world u per mocap metre.
  Jade measured in-engine: crown 70.6 u, pelvis 34.4 u. Stub 1.75 m -> 67.7 u, i.e. body-height ratio 0.95: scale is consistent to
  ~5% (Jade "is" 1.83 leg-metres tall; at 1.6 m, 44.4 u/m). Not a major cause.
- Frame timing: render.js t = f / FPS exactly, pose a pure function of t (springs on a fixed GDT grid): no held / duplicated frames.
  Source videos all 24 fps, takes 24 fps, no resample. All variant clips (clip.sh etc.) rendered at 30 fps with NO --mblur
  (look.md recommends --mblur 8 --shutter 0.5 for masters): fast spins strobe as sharp poses.
- ENGINE g (work/dump.mjs: puppeteer, ENGINE.render(t) at 120 Hz with the GPU draw stubbed, Jade's world joints + foot-mesh soles +
  crown; work/eng_ana.py; Jade crown 70.6 u -> 44.4 u/m at 1.6 m). Tight flight = both soles > 3.2 u (~7 cm, same rule as source):
    mix   83.84-84.29 (0.45 s): COM 4.34, pelvis 3.48 m/s2      (source D tight, Jade-equivalent: COM 7.24, pelvis 5.46)
    mocapB 84.59-85.10 (0.51 s): COM 4.76, pelvis 3.29          (source F, Jade-eq: COM 6.74, pelvis 5.06)
    cur (procedural v48 tuck) 83.72-84.07 (0.35 s): COM 7.46, pelvis 7.21  <- the most physical one
  In body heights/s2 (real g = 6.13 BH/s2 at 1.6 m): source D pelvis 3.41 (0.56 g), COM 4.53 (0.74 g); mix pelvis 2.18 (0.36 g),
  COM 2.71 (0.44 g). Engine/source = 0.60-0.64.
  Decomposition for mix: beat warp x0.78 (work/warp.py replica of walkMix beatWarp from the logged knots: the landing strike R2.54
  is snapped to the BAR 84.352, the monotone cubic then runs the flight tau 2.04-2.50 at rate 0.85-0.98 (mean 0.88) while the
  spins after it run at 0.98-1.51 (mean 1.26 -> spins x1.6 "g", on top of compose's x1.35)); extractor root re-solve + gauss x0.955
  (rig dy 5.16 vs take 5.40); leg-length scale (38.8 u per mocap m vs 44.4 u/m for a 1.6 m Jade) x0.87 -> 0.78*0.955*0.87 = 0.65.
- mix also shows a 2nd "hop" 84.60-84.75 (both soles 1.4-3.1 u up, COM +2.4 u) right after the landing, and after landing the L foot
  hovers 3.1 u (7 cm) for 0.25 s while the R "planted" sole sits 1.5 u above the ground plane used by the other locks.
- PELVIS POPS (biggest visible violation): 1-sample (8 ms) vertical teleports of the whole body, |dy| > 1.5 u at 120 Hz:
    mix Max: +6.3, +6.8, +6.7, +6.7 u (14-15 cm) at 83.18 / 83.60 / 84.42 / 85.65, +3.5 at 82.82; mix Jade +7.7 u (17 cm) at 86.06;
    mocapB Jade +4.4 at 83.18; cur / keyA Jade +8.1 at 82.80 and -5.0/+3.8 at 82.35.
  Mechanism (figure.js _apply): the stance lock is out of reach, the pelvis "drop" goes to the soft cap (maxDrop 0.22 hip), the foot
  still hangs ~3 u over its lock (Max soleL 2.8-3.0 u before 83.18), and when the contact interval ends drop -> 0 in one frame.
  Max spends 29% of the walk sunk below 0.85 leg (pelvis 23.5 vs 30.3 u), stance reach up to 0.75 leg.
- ROOT vs FEET: walkMix/mocapB drive the root along the v44 path on a slowed clock shared by the trio (pace 0.41 = Jade's take
  travel / path) + spread ramps (Max +36 u along the path in 1.4 s), NOT along each take's own travel. Max's take walks 61 u in 5.19 s
  (1.57 mocap m -> 0.30 m/s); his engine root moves 135 u in 3.55 s = 0.86 m/s (2.8x). Charlie 53 u take vs the same group pace.
  Foot locks hold the planted feet (median ankle slip 0.06-0.14 m/s, toe 0.02-0.06) so the excess goes into over-stretched legs,
  pelvis sink and the pops above, i.e. the pelvis is moved without a matching push from the feet.
- Other variants (same dump): keyA tuck = the procedural v48 tuck: COM 7.81 m/s2 (0.8 g); hymo Jade's hop 83.72-83.93 COM 17.6 (1.8 g,
  too heavy) + pops +7.0/-5.7 (82.35), +8.1 (82.80), -4.8 (84.09), +8.1 (84.46). So gravity differs per variant (0.44 g mocap
  jumps, 0.8 g procedural, 1.8 g hymo); the pelvis pops are the one thing ALL variants share.
- Max under mix is a sawtooth (plot max_pelvis_pops.png): sinks ~15 cm through every stance, pops back in 8 ms.
- SECONDARY MOTION inventory (springs.js defaultSprings only adds springs for parts that exist as separate joints): r10 cast has NO
  bun / hairBack / strap / cap joints (hair, bun, pencils, Charlie's cap all baked into the head mesh -> rigid); jacket rigid on the
  chest; pants v1 = skinned with a HemBone that hangs a fixed fraction (PANTS_HANG), kinematic, no lag; guitars have a spring
  (2.3 Hz) but it is 'playing' -> weight 1 - animW, and under mix both guitarists play a chord layer all walk -> guitars rigid.
  So during the walk-dance nothing on any hero has follow-through.
- Plots: out/dev/motion_r14/{jump_g_parabola,max_pelvis_pops,foot_slip_contact}.png (work/plots.py).
- PROOF OF FIX (--phys r14, only with --walk mix; render.js passes 'phys'): walkMix.js physWarp() after beatWarp: each airborne run
  of the take (no contact, >= 8 frames) plays at constant rate PH.rAir, anchored at the original apex time; crouch / landing absorb
  re-warped by the monotone cubic. Pre-edit copies out/dev/motion_r14/pre/{walkMix,render}.js; ident.sh pre done (off, p1, mix, mb).
  Tuning (?physr=, dumps work/fix*_jade.json): rAir 1.25 -> COM 8.15 m/s2; 1.37 -> COM 9.92, pelvis 8.30 (default 1.37).
  Flight was 83.743-84.352 (0.61 s, landing on the bar), now 83.859-84.255 (0.40 s): lands ~0.1 s BEFORE the 84.35 bar (apex kept).
  Apex rise unchanged (9 cm COM in the tight window). No pelvis pops 83.3-85.2 in either.
- Squash lost: from jump_g_parabola.png, the source D pelvis is 28 cm below its apex at the bottom of the crouch (COM 32 cm), the
  engine only 17 cm (COM 20-21 cm): ~40% of the anticipation crouch / landing absorption is clipped (root dy re-solved on our shorter
  rig legs + the IK pelvis drop soft cap maxDrop 0.22 hip). Less wind-up -> the same rise reads as weightless.
- IDENTITY post (ident.sh: off, r10+pants, mix, mocapB without --phys; 11 stills each): 44/44 max diff 0 (run_post.log).
- Clips: out/dev/motion_r14/clips/{src,cur,fix}.mp4 (probe pz close-up 83.50-85.50, 24 fps; src = ref D 0.875 s + 49 frames, crop).
  Page docs/pages/motion_r14_local/index.html (LOCAL, abswitch: sbs 1x | sbs 0.25x | current | phys r14 + the 3 plots).

## RANKED CAUSES (shared pipeline)
1. Pelvis pops from the IK pelvis drop (figure.js _apply): out-of-reach stance locks -> sink up to the maxDrop cap -> released in ONE
   frame at contact end: Max +14-15 cm/8 ms x4 (sawtooth), Jade mix +17 cm, mocapB +10 cm, cur/keyA +18 cm, hymo x4. ALL variants.
   Pipeline bug: drop must be continuous in t (e.g. blend the drop across the swing like the swing offsets, or solve root height
   from both feet over a window). A physics engine is not needed.
2. Root moved without foot push: the root rides the v44 path on a shared slowed clock + spread ramps; Max root 0.86 m/s vs his take
   0.30 m/s (2.8x), stance reach to 0.75 leg -> feeds cause 1. Pipeline bug: per-hero pace from the hero's own take travel (or pick
   takes / loop windows whose speed matches the formation), spread changes only through extra steps.
3. Airborne g = 0.44 g (mix) / 0.49 g (mocapB): AI refs ~0.6-0.74 g + beat warp x0.78 + extractor/scale x0.83. Pipeline bug for the
   warp (never time-warp flight; --phys r14 proves it: 9.9 m/s2); the refs' own float needs an explicit retime or ballistic arc.
   A physics engine (Rapier / MuJoCo tracking) would also enforce it, but here a 20-line retime suffices.
4. Squash clipped to ~60% of the source crouch / landing depth (pelvis 17 vs 28 cm below apex): extractor root re-solve on our
   rig + maxDrop. Pipeline (scale the crouch on our legs, raise the cap for jumps).
5. No secondary motion during the walk-dance (r10 has no hair / cap / strap joints; guitars' springs off while playing; pants hem
   kinematic). This is where physics (spring bones / cloth: Jolt soft bodies or our springs.js) genuinely helps.
6. Presentation: no --mblur on variant clips; impact accel peaks -35% by the two gauss passes. Minor.
Not causes: frame timing (t = f/FPS, pure in t, no held frames), source fps (24 everywhere), scale chain (body-height ratio 0.95).
Physics-engine answer: the fall rate can be matched exactly without one (constant-rate flight, or a ballistic root arc from takeoff
velocity at 9.81 x 44.4 u/m); a PD-tracked ragdoll (Rapier in JS) would fix 1-3 together but is a big pipeline change; recommend
fixing 1-3 in our code first, springs for 5.
