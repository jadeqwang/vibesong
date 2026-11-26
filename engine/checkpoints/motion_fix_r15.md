# motion_fix_r15: fix the uncanny walk-dance (--phys r15), 81.4-86.4, 2026-11-26

Brief: behind NEW flag --phys r15 (implies r14) with --cast r10 --fig native --figres 2.5 --pants v1 --walk mix: (1) no pelvis pops
(drop blended, critically damped, <~1 cm/frame; foot-lock release blended), (2) per-hero root travel from own mocap root velocity
(no foot slide), (3) ballistic flight 9.81 at 1.6 m, Jade's landing ON the 84.35 bar by moving takeoff later, (4) crouch depth ~28 cm,
landing absorb, (5) springs: hair/bun/pencils, Max/Charlie hair, Charlie cap, pant/jacket hems, guitar springs under chord.
Defaults + every existing flag bit-identical. Work dir out/dev/motion_r15/ (pre/ = pre-edit copies, ident.sh pre|post, work/, clips/).
Page docs/pages/motion_r15_local/ (LOCAL). $0, no commits, no artifacts.

## Log
- start: read r14 checkpoints, walkMix/figure/springs. pre-edit copies in out/dev/motion_r15/pre/. ident.sh (off p1 mix mix0 mb ka r14).
- ident pre DONE (7 variants x 11 stills, out/dev/motion_r15/ident/*_pre). Item 5 (springs) delegated to a subagent: owns springs.js +
  cast_r10.js, checkpoint checkpoints/motion_fix_r15_springs.md. I own walkMix.js / figure.js / turn.js for items 1-4.
- Plan 1-4: PH15 in walkMix: (2) root = P0 + R(th') [S*(smoothed take track) + surge], S/th' per hero from end marks (clamped);
  (3) flight: constant pose rate, LANDING anchored on the bar, root y = exact parabola at g = 9.81*44.4 u/m minus clip dy;
  (4) crouch/landing dy deepened (contact phases around the flight) + landing absorb; (1) figure.js (fig.phys15): pelvis drop =
  smooth max-envelope of the raw drop over +-W (pure in t, cached on the 60 Hz grid), liftOff/strikeOff offsets in the dropped frame.
- IMPLEMENTED (walkMix.js PH15 / physWarp15 / root15 / comTable; figure.js phys15 drop envelope + _liftOff/_strikeOff in dropped frame
  + q.K stride scaling in evalSources). Flight T 0.40 s landing ON the bar 84.352 (takeoff 83.952), COM (not pelvis) on the 9.81
  parabola (comTable = FK COM-pelvis per take frame), hop 84.61-84.76 also ballistic; end marks jade [282,18] charlie [292,-3]
  max [308,-26] -> S jade 0.96, charlie 1.72, max 2.0 (clamped) + LEG SWING scaled by S (scaleGaitPose) for Max/Charlie (without
  it Max still sank 11 cm in long stances). Dumps: out/dev/motion_r15/dump.sh, metrics work/metrics.py -> out/dev/motion_r15/metrics.json.
- metrics v1: Jade COM g 9.79 (pel 8.3), hop COM 10.1; landing -0.01 s vs bar; crouch 28.1 cm (mix 17.6); absorb 9.8 cm;
  pelvis step max/30fps-frame: Jade walk 2.4 cm (jump incl 5.9 = ballistic speed), Max 1.17, Charlie 1.39 (mix: 18 / 15 / 14 pops);
  no 8 ms pops. foot speed in contact (min of ankle/toe joint speed, proxy) med 2-4.7 cm/s.
- FORMATION: own-take travel bunched the trio (Jade's take front-loads travel; Max lands on the +z side of Charlie, so a -z end mark
  crossed lanes: 2.9 u min distance). Final end marks jade [250,26] charlie [340,-12] max [300,8] (screen order Jade | Max | Charlie),
  S jade 0.62 / charlie 2.67 / max 1.97 (range [0.5, 2.8]); min root distance 10.3 u (J-M at 83.95). Stills out/dev/motion_r15/st/r15c_grid.png.
- metrics v2 (metrics.json, work/metrics_v2.log): Jade COM g 9.91 (pel 8.34; mix 4.34, r14 9.92), landing -0.01 s vs bar (r14 -0.11),
  crouch 28.1 cm (17.6), absorb 9.8 cm (1.4); pelvis step/30fps frame walk: Jade 2.6, Max 1.18, Charlie 1.86 cm (mix 18 / 15.4 / 13.9);
  8 ms pops 0 (mix 1 / 5 / 3). foot contact speed proxy med/p90: J 2.1/14.9, M 4.6/9.6, C 6.2/11.2 cm/s (max = strike arrivals).
- Jade lane end z 26 -> 34 (J-M 16 u apart at the jump; min root distance 11.2 u = as they land at 82.4). Plots work/plots.py ->
  out/dev/motion_r15/plots/{jade_jump,pelvis_pops,numbers}.png. Trio close-up renderer out/dev/motion_r15/trio.mjs (fixed-dir camera on the
  smoothed centroid, mblur). Springs subagent DONE (checkpoints/motion_fix_r15_springs.md): bun+pencils, Charlie cap/back hair, Max & hatless
  Charlie hair top, pants hems, guitar under chord at 45%; subtle (few deg); ident 77/77 at its end.
- final.sh running (ident post, final dumps/metrics/plots, clips/show_{cur,r14,r15}.mp4, trio_{..}.mp4 + _q (0.25x)). Then page.
- ident post (final code incl springs): 77/77 stills max diff 0 (off p1 mix mix0 mb ka r14), out/dev/motion_r15/ident_post.log.
- final metrics (metrics.json): Jade COM g 9.89, landing on bar (-0.01), crouch 28.1, absorb 9.8; pelvis step/frame J 2.6 (walk) M 1.18
  C 1.86 cm; pops 0/0/0. Foot speed proxy NOT better for Max/Charlie (med 4.6/6.2 vs 1.7/2.6 cm/s; locks are exact, proxy counts heel/toe
  roll of the bigger r15 steps). Page docs/pages/motion_r15_local/index.html written (abswitch, view x version, numbers table, 3 plots);
  clips copied in when final.sh finishes (show_/trio_/trio_q_{cur,r14,r15}_v1.mp4).
- DONE. Clips out/dev/motion_r15/clips/{show,trio}_{cur,r14,r15}.mp4 + trio_*_q.mp4 (0.25x), 540p, --mblur 8 --shutter 0.33; copied to
  docs/pages/motion_r15_local/ as *_v1.mp4 (page version 2026-11-26r15a). Weak: Jade still passes close in front of Max around the jump
  (16 u apart, reads as overlap from the show camera ~83.8-84.1); Jade S 0.62 (shorter steps than her FK legs swing, no leg scaling for
  her: the jump/spin poses would distort); springs subtle (raise `soft` in springs.js R15_SPEC); jacket hems not rigged; foot-speed proxy.

## r15b formation
- Problem (coordinator): r15a bunched 82.4-84.4; Jade walked in front of Max, tuck jump hidden. Tools: out/dev/motion_r15/form/ (sep.mjs = per-frame
  joints projected by the show cam + the trio cam -> screen gaps, sep.py summary; plan.py/opt2.py/prof2.py = end-mark optimiser: each hero's
  r15a path as a complex ratio of its end vector (curvature exact, validated to ~2 u) + the real show-camera matrices (PJ=r15a_b6cam.json);
  stills.mjs = show+trio still sheets; pre-edit copies *.r15a.js; final_b.sh = dumps/metrics/v2 clips/ident).
- Findings: (1) Max starts behind/left, Charlie's take starts late (tA 82.456) and is slow early, Jade's take front-loads ~70% of its travel by
  83.4 -> Jade|Charlie|Max and Max|Jade|Charlie are infeasible on own-take travel; Max | Charlie | Jade (Jade simply walks out ahead from
  level with Charlie, no lane crossing) is the only clean order. (2) The causeway is only z +-24 (turn_props SEGS strip): r15a's Jade z 34 /
  a Max z 36 trial put feet over the edge (springs/zchk_max.png) -> all lanes now |z| <= ~21. (3) The v44 show camera sits ahead of the party,
  so the front hero is nearest it: Jade's landing (84.25-84.35) got her head cropped.
- Final PH15.end: jade [292,-21] (S 1.09), charlie [239,-5] (S 0.68), max [206,17] (S 0.42, leg swing scaled with it). No drift term.
- turn.js, r15 only (WALK_MIX && PH.r15): cam44 orbit distance x(1 + 0.15 smooth(83.0, 83.85)) (Jade fully in frame through the landing);
  Charlie's boomerang hat: release chest-front (x+2, y40, z+14), arc mids lifted 210/190 (was 46/36) -> it leaves/returns steeply over Jade
  instead of through her (form/hat5.png).
- Separation (pelvis centres, the projected screen spacing in world u, 83.4-86.2, planner validated by sep.mjs): Max-Charlie >= ~23 (show) /
  25 (trio); Charlie-Jade >= ~19 (show, 84.67 spin) / 27 (trio), >= 30 in the jump 83.9-84.4 (trio 43-46). Torso gaps in the jump window
  (sep.py b6.json): trio J-C 33, C-M 10, J-M 57; show J-C 10.5, C-M 4.7 (Max's guitar neck still crosses Charlie's hip in the show cam).
  Before 83.0 all three still overlap: shared base positions at tA (same as current --walk mix). Min pelvis distance 10.7 u at 82.4 (J-C).
  ~1 shoulder width body gap is NOT reachable for Max-Charlie with own-take travel on a 48 u road (optimum ~25 u centre spacing).
- Springs: R15_SPEC soft bun 0.12->0.18, cap 0.035->0.055, hairBack 0.06->0.085, hairTop 0.035->0.055, hem 0.06->0.1; gains x1.3-1.5.
  Jade bun 0.10-0.17 rad in the spin (raw up to 0.3), hems 0.08, Max hairTop 0.04. No seams at peak (springs/b_jade_peak.png).
- (resume agent, 15:45) Source consistent (walkMix/springs/turn diffs vs form/*.r15a.js = the edits above only; figure/cast_r10 untouched since
  14:19; all src mtimes < 15:13, final_b.sh ran 15:14-15:23 on them). final_b: dumps, metrics (work/metrics_r15b.log: Jade COM g 9.75, hop 9.97,
  landing -0.01 s vs bar, crouch 28.1 cm, absorb 9.8; pelvis step/frame J 2.3 walk, M 1.21, C 1.40 cm; 8 ms pops 0/0/0), ident 77/77 max 0.
  v2 clips copied to docs/pages/motion_r15_local/{show,trio,trio_q}_r15_v2.mp4 (page already VER 2026-11-26r15b, r15 -> _v2).
  Contact sheets checked: Max | Charlie | Jade from ~82.8; jump 83.97-84.34 fully clear in both cameras, head in frame at landing (tight
  at the top). Weak: 82.2-82.6 all three still overlap (shared tA base); Max/Charlie guitars overlap in the show cam. DONE r15b.
