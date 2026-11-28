# walk_weight: why the trio walk (81.4-86.38) feels uncanny in weight distribution, 2026-11-27
Brief: (A) research downloadable walk / guitar mocap + licences (subagent); (B) measure gait weight metrics on real mocap vs our
engine --gltf v3 dump (guitar_nat/qa/t16 = n3) + Godot n1 dump + the source GVHMR takes; rank causes; fix proposals; LOCAL page
docs/pages/walk_weight_local/. No engine/Godot code changes, no commits, no publish, $0.
Work dir engine/out/dev/walk_weight/ (ref/ = untrusted downloads, python -I; work/ scripts; plots/).
## Log
- start: read guitar_natural, engine_gltf, walk_mocapB, bakeoff_godot. Dumps: engine out/dev/guitar_nat/qa/t16.pose.json.gz,
  Godot bakeoff/godot/out/n1/godot.pose.json, takes out/dev/walk_mix/takes/{jade,max,charlie}.json (24 fps GVHMR).
- research subagent launched (Part A).
- Part A research DONE (subagent; summary kept below in "## Part A"). CMU licence verified by me (http://mocap.cs.cmu.edu/ home text:
  "free for all uses" / "may include this data in commercially-sold products, but you may not resell this data directly").
- ref downloads: CMU ASF/AMC subjects 07 (07_01,07_02), 08 (08_01,08_02), 35 (35_01,35_02) -> out/dev/walk_weight/ref/ (120 Hz).
## Part A (research summary)
- No free licence-clear walking-while-playing-guitar mocap found anywhere. Guitar hand datasets (Perez-Carrillo 2016, Xu&Wang 2024) hands only,
  availability unverified. MOSA = piano/violin, gated 4.5 TB.
- OK for public video: CMU (free all uses, no resale), 100STYLE (CC BY 4.0, credit "The 100STYLE Dataset - Ian Mason", BVH 60 fps, no fingers),
  Quaternius UAL (CC0, free part; locomotion only). Login: Mixamo (Adobe ID; commercial use allowed per community/FAQ - FAQ 403, unverified),
  Rokoko free library (account), ActorCore (account, unverified), Reallusion paid "Rockin' Guitar Walk" (unverified contents/licence).
- NO (non-commercial): Bandai Namco (CC BY-NC 4.0), LaFAN1 (CC BY-NC-ND 4.0), AMASS/HumanML3D (NC, no redistribution), Motorica dance (research).
- Godot ships no mocap; godot-demo-projects MIT.
- COORDINATOR EXTENSION (Part C, after A+B): real downloaded walk (licence-OK) for Max/Charlie, layer-blended with guitar: lower body +
  pelvis + root from real walk; arms from cast_gltf_guitar3.js procedural layer on top of the real walk spine (keep counter-rotation);
  match stride/speed to planned path (timing/stride scale, no root sliding); retarget via bakeoff/common/tools (bake_anims.sh);
  NEW engine flag --gltf v4 (v3 intact; new files preferred; hair agent also edits cast_gltf*.js / hero.gd / page scripts -> minimal
  edits, re-read before editing). Jade: keep current unless a downloaded walk clearly fixes her. Full QA + renders show/trio/hands; add to
  docs/pages/bakeoff_engine_local/ + walk_weight page (real | v3 | v4). Mixamo: list clips only, no account. $0.
- ref also: 100STYLE (CC BY 4.0) via HTTP-range zip extraction (scripts/zipget.py): Neutral, HandsInPockets, LeanBack, Proud, Elated _FW.bvh
  -> ref/100style/; converters scripts/amc2npz.py, bvh2npz.py -> work/{cmu,s100}_*.npz (Mixamo-named world joints).
## Part B measurements (scripts/gait.py; Zeni gait events, body-facing frame; json work/gait_v3.json, gait_v4.json, gait_guitar.json)
Run: YAWMAX=60 .venv/bin/python -I scripts/gait.py OUT.json clip.npz[:t0:t1:label][@guitar_mass_frac] ...
Ours = eng v3 (t16) 82.4/82.6-86.38 (Jade 81.6-83.75); Godot n1 = same numbers within noise (cause is in the clips, not the engine).
Real: CMU 07/35 (1.3-1.4 m/s), 100STYLE Neutral/HandsInPockets (0.8-0.9), Strutting (0.63), Old (0.24). Ours walk 0.35-0.39 m/s (Max/Charlie).
| metric | CMU | 100S neutral | 100S strut 0.6 | 100S old 0.24 | take max/charlie | eng Max | eng Charlie | eng Jade (1.1 m/s) |
| cadence spm | 104-111 | 87 | 91 | 69 | 95/104 | 113 | 118 | 162 |
| step dur CV | .01-.02 | .04-.05 | ~.04 | - | .16/.19 | .21 | .23 | .03 |
| step len CV | .04 | .10 | - | - | .40/.17 | .49 | .22 | .09 |
| knee flex at heel strike deg | 14-16 | 2-4 | 15 | 12 | 49/54 | 46 | 63 | 44 |
| foot pitch at HS (toe up +) | +30..+33 | +23 | +11 | +10 | -7/-11 | -2 | -14 | +4 |
| knee max swing deg | 69-71 | 63-64 | 56 | 36 | 98/98 | 100 | 106 | 115 |
| pelvis bob cm (norm /leg) | 2.6-4.2 | 2.2-2.7 | 1.7 | 0.8 | 5.5/7.6 | 4.9 (.060) | 5.2 (.069) | 5.3 (.063) |
| bob LOW phase (0=HS) | .10-.12 | .15-.16 | .16 | .22 | .46/.47 | .43 | .40 | .14 |
| bob HIGH phase | .51-.57 | .66-.69 | .82 | .82 | .63/.83 | .42 | .84 | .73 |
| double support frac | .29-.30 | .35-.37 | .39 | .43 | .16/.26 | .31 | .38 | .23 |
| head bob cm | 2.6-4.3 | 2.2-2.9 | 1.7 | 0.7 | 5.4/7.4 | 5.3 | 5.1 | 5.3 |
| crab (pelvis facing vs travel) deg | 2.3-2.4 | 4.5-4.8 | - | - | 3.8/13.3 | 4.6 | 16.6 | 7.5 |
| pelvis lateral sway cm | 3.7-3.8 | 7.6-9.1 | 8.7 | 4.1 | 2.9/3.0 | 7.0 | 8.4 | 3.5 |
| pelvis-thorax counter-rot corr | -.62..-.68 | -.18..-.29 | -.35 | -.62 | -.41/-.67 | -.30 | -.68 | -.51 |
| trunk pitch deg (+fwd) | -3..+5 | +2..+8 | -2 | +28 | -2/-1 | -1.1 | -1.9 | +1.6 |
- guitar mass (Strat 6% / acoustic 4% of body) moves COM fwd only +0.7 / +0.4 cm; trunk already ~-1..-2 deg (slightly back) => NOT a cause.
- foot slide 0 (locks) fine; lateral sway / step width / counter-rotation within real ranges for Max/Charlie.
- KEY: engine PLANNED hips path for Max/Charlie moves only 0.16-0.24 m/s (r15 stride factor), the clips travel 0.35-0.39 m/s; root fit is rigid
  -> the seen travel is the clip's. Part C target track = v3 dump's smoothed hips track (keeps formation/framing).
- Part C source choice: 100STYLE Monk_FW = 72.7 spm (= half-time beat 72.9 spm!), 0.536 m/s real -> x leg scale (Max .767, Charlie .70) =
  0.41 / 0.375 m/s (target 0.39 / 0.34), knee at HS 4 deg, heel-first +17 deg, bob 1.7 cm. Its head is bowed (head-top pitch 66 vs Neutral 23,
  neck 46 vs 26, chest 14 vs 6) and hands clasped -> keep lower body + pelvis + lumbar from Monk, correct chest/neck/head pitch to Neutral,
  arms from guitar3. Other slow styles surveyed (gait_v5.json): Heavyset 94 spm, Stiff 104, Balance 54 (no DS), ArmsBySide 92.
- coordinator FYI: real photos inputs/rna_band*.png: guitars worn fairly high (belly/lower chest), short strap, neck up 25-35 deg, relaxed
  forearm; slim adult men 30s -> keep v3 guitar height (v4 reuses guitar3 unchanged). Reference only.
- scripts/make_take.py written: BVH -> SMPL-22 take (song time 60 fps, HS on every 2nd beat via PCHIP warp, arc-length path bend onto the v3
  smoothed hips track, chest/neck/head pitch corrected to Neutral_FW means, --lean) + timemap (tA 81.0, contacts, identity take_t).
- (age note corrected by Jade: Max/Charlie mid-late 20s; irrelevant to motion.)
## Part C log
- clips: scripts/build_v4.sh [render] (make_take -> retarget.py --align none, take + song clips) -> anim/{max,charlie}_walkreal{,_song}.glb,
  timemap_*_walkreal.json; Max = Monk_FW 37.3-44.9 s (HS beats 192,194..), Charlie = Monk_FW 45.8-54.2 s (beats 193,195..: opposite phase).
  warp rate 0.95-1.09 (beat sync nearly free), char speed Max 0.42 / Charlie 0.34 m/s, chest/neck/head pitch corr, head-top abs 8 deg, lean 2.
  scripts/sync_v4.sh copies them to engine/assets/cast_gltf/. Sheets anim/sheets/{max,charlie}_{a,b}.png (head level after --head-abs).
- ENGINE: cast_gltf.js +4 lines (backup out/dev/walk_weight/cast_gltf.js.pre_v4.bak): V4/REAL consts + CLIP/LOOPW override, timemap name,
  v2/v3 flags true for v4. --gltf v4 = v3 + real walk for Max/Charlie (Jade unchanged). guitar3 reused unchanged.
- w1 QA: cadence 73, knee@HS 15-17 (v3 46-63), knee swing 58 (100-106), bob phase right (low .17, high .61-.66) but bob 3.8-4.7 cm:
  cause = retarget flattened the foot over the whole Zeni stance incl. heel rise -> legs short -> hips drop 5.5 cm. FIX: contacts = heel-down
  only (HEEL_TOL 1.5 cm) -> hips drop 1.5-1.8 cm. w2 dump running.
- w2 (heel-down contacts): bob 2.6/3.0 cm, knee@HS 17, phase OK. w3: + TWIST counter-rotation (Spine1..Head gains 0.5,1.2,2.0,1.0,1.0 vs
  pelvis yaw osc), STRIDE 0.93, TRACK_SM 1.5. w4/w5: per-hero STRIDE (Max .88, Charlie .86) so travel matches v3 (end collision Jade/Charlie).
  w6: footprint anchoring (real foot motion kept relative to the footprint when STRIDE != 1; fixed a corr-name clash bug).
  w7: TRACK_DEG=2 (quadratic fit of the v3 track = no heading wobble). Defaults now baked into scripts/build_v4.sh.
- open issues w7: QA c feet Max WARN 3.7 / Charlie FAIL 6.7 cm (my footslide.py: toe phases drift 7-15 cm at toe-off/early swing; heel phases
  2-4 cm); jade-charlie FAIL 5.9 cm @85.8 (Charlie fretting hand vs Jade Spine1; v3 had WARN 1.9). Rendering ww1 (= w7 assets) to look.
- w8-w14 fixes: heel held exactly during heel-down + continuous real roll (footprint pass always on); REACH 0.999 in a COPY of retarget
  (scripts/retarget_ww.py; bakeoff original untouched); Charlie end offset -0.10 m x (84.2-85.7) as body offset (Jade collision);
  engine SPREAD baked into the takes (legs absorb it; engine skips SPREAD for v4 Max/Charlie: it slid planted feet 10 cm at release);
  v4 clips PLACED in world (timemap walk_weight.place = sc*x0), no rigid root fit (fit distorted the track); heading correction psi
  smoothed (2x2 s) so planted feet don't yaw. cast_gltf.js now: V4/REAL consts, timemap name, v2/v3 flags, SPREAD skip, _fitRoot place.
- w14 QA: pairs jade-max PASS, max-charlie PASS (hips 0.68), jade-charlie WARN 0.9 cm (v3 WARN 1.9). Feet QA WARN/FAIL 4.7/6.9 cm BUT
  calibration (scripts/qa_feet.py = check.py feet logic): REAL walks score med 4.6-5.0 cm, worst 5.5-6.6 (heel-strike + toe roll counted
  as slide); v4 med 3.6-3.9, worst 5.0-6.4 = real-like; v3 0-1.7 (flat-footed planting). -> check.py foot_slide thresholds need a
  heel/toe-phase-aware pivot (recommendation), not a v4 defect.
## RESULT (Part B ranked causes, v3 -> measured; v4 = w14 assets, final gait table work/gait_final.txt)
1. Stepping too fast for the travel speed: Max/Charlie 113-118 steps/min while moving 0.35-0.39 m/s (real at that speed: 69-91 spm);
   step length 0.28-0.29 leg (real ~0.4). Beat-warp of a 1.5 s looped AI-video take -> step duration CV 0.21-0.23 (real 0.01-0.08), step
   length CV 0.22-0.49 (real 0.04-0.13) = uneven, limping rhythm.                                           v4: 73 spm, CV .015/.035, len .36-.40 leg
2. Crouched landing: knee 46-63 deg at heel strike (real 2-16), toes-down/flat landing -2..-14 deg (real heel-first +10..+33),
   knee in swing 100-106 deg (real 55-71) = high-knee, bent-leg "sneak" with no straight-leg vault.         v4: knee@HS 18-21, foot +15..+17, swing 53-54
3. Pelvis bob 2-4x too big and in the wrong phase: 4.9-5.2 cm (real slow 0.8-2.2), LOWEST at mid-stance (phase .40-.43; real .10-.22 =
   just after heel strike) -> body dips onto each step instead of vaulting over the stance leg = no weight on the leg. Head bobs the
   same 5 cm (real 0.7-2.6).                                                                                v4: 2.1-2.2 cm, low .15, high .61; head 2.1-2.2
4. Charlie walks crabbed: pelvis faces 16.6 deg off his travel direction (real 2-7).                      v4: 9.4 (Max 6.5)
5. Not causes: guitar mass (moves COM +0.4-0.7 cm; trunk already -1..-2 deg back), lateral sway, step width, counter-rotation (v3
   in range), foot locks (0 slide). Godot n1 = engine (same clips): cause is the clip, not the engine.
v4 counter-rotation: pelvis-thorax corr -0.68/-0.71, relative twist 5 deg (Monk 3.5, Neutral 11, CMU 13-20; guitarists' arms are fixed).
Remaining v4 gaps: knee at heel strike 18-21 vs 2-16 real (retarget flattens the foot during heel-down contact + 1 cm hips drop
at reach); trunk counter-twist small; Jade unchanged (her v3: 162 spm, knee 44 at HS, bob 5.3 cm, knee lift 115 = choreographed
knee-lift walk; a real walk would fix the numbers but not the choreography -> left as is, report).
## DONE (2026-11-27 ~15:10)
- FINAL v4 = w14 assets (scripts/build_v4.sh defaults; scripts/sync_v4.sh). Renders: engine/out/dev/engine_gltf/clips/{show,trio}_ww2.mp4,
  hands out/dev/guitar_nat/hv/{max,charlie}_ww2.mp4 (scripts/handvid_ww.sh -> scripts/closeup_ww.mjs = closeup.mjs copy, camera
  along travel for placed v4 heroes). QA: out/dev/guitar_nat/qa/w14.md (+ copy engine_gltf/qa/ww2.md), compare work/cmp_t16_w3.md style.
- v3 identity: dump idv3 vs t16 max diff 0.0 for all three heroes after the cast_gltf.js edits.
- Pages: docs/pages/walk_weight_local/ (VER ww1: v3|v4 trio/show abswitch, skeleton real|real|v3|v4 videos, cycle curves, ranked table),
  docs/pages/bakeoff_engine_local/ VER 2026-11-27eg6 (new default button "engine + glTF v4 (real-walk mocap, --gltf v4)", v4 QA column,
  v4 notes + hands v4; trim sheets carried via --img). make_page.py additive args --etag4/--qa4/--elabel4/--default4 (backup
  out/dev/walk_weight/make_page.py.pre_v4.bak). Headless check: all videos readyState>=2, images OK, no errors (scripts/pagecheck.mjs).
- Godot port: NOT done (optional). Would be: load *_walkreal_song.glb + timemap, skip root fit (place) and SPREAD for Max/Charlie.
- Credits needed if shipped: "100STYLE dataset - Ian Mason (CC BY 4.0)". CMU used only for analysis.
- Spend $0. Nothing committed/published.
