## 2026-12-04 ROUND 12 HANDOFF: READ docs/handoff_2026-12-04_round12.md FIRST

**2026-12-04 r15:** Jade said keep working on Jade 3D. Fable owns the face-match round r15 (brief docs/briefs/jade_character_r15_facematch_fable.md, checkpoint engine/checkpoints/jade_char_r15.md, work/jade_r15). New props viewer: docs/pages/props_local/index.html.
Also running: Max r1 face match (Opus experiment), checkpoint engine/checkpoints/max_char_r1.md.
Jade 3D: turnarounds approved; best model r13d; plan docs/jade_3d_production_plan.md; Jade to choose own pipeline / hire artist / both. Astra paused. Nothing running but the page server.

## NIGHT 2026-12-03 -> 12-04 (coordinator)
Running: (1) Fable r12 Jade character from scratch, TOP PRIORITY (docs/briefs/jade_character_r12_fable.md, engine/checkpoints/jade_char_r12.md);
(2) Opus mocap fm3 (yields GPU; engine/checkpoints/free_mocap.md). Queued: concepts build r12 (docs/briefs/concepts_build_r12.md) starts
when mocap finishes. Decisions logged at the bottom of docs/decisions.md. Then commit + push both repos.
- MOCAP fm3 DONE + committed: page docs/pages/mocap_free_local fm3-2026-12-03b (6 cards). Foot QA in playthru qa/tools/foot_orient.py
  (old tripod A fails: source splay 56deg + retarget flat-snap; retarget.py fixed w/ flat gate). Recs: tripod C, Max power chord V2
  (plugs in beside amp; lean-back WAS the plug), Mixamo vault, Jade M3 Running Man + Charlie CM4 Moonwalk wired into db_dance.py
  (battle NOT re-rendered yet).
- CONCEPTS r12 DONE + committed: page docs/pages/concepts_half2_local concepts-r3-build-2026-12-04 (battle set lookdev w/ 5 stationery
  bugs, string-light crowd, tape-roll stage, books, Eraser; Room A rules). Open problems: engine/checkpoints/concepts_build_r12.md.
- FACE r12 round 1: page docs/pages/jade_char_local jade-char-2026-12-04a (VRoid-made base hinzka reshaped, drawn face textures, Godot
  toon, 125 shapes, retarget works). Body/outfit good; coordinator judged the face too wide/childlike, small plain eyes, stiff hair, forehead
  not raised -> round 2 DONE: jade-char-2026-12-04b (heart face, bigger eyes, raised hairline, wavier hair; still younger/simpler than drawings, hair ribbons tidy). Waiting on Jade. Build binaries (work/jade_r12, 709 MB) are local only; tools committed.
- DANCE BATTLE db2 DONE + committed: page docs/pages/godot_drop_local dance-2026-12-04; clip bakeoff/godot_native/out/db2/review/.
  Open: dusk not blue hour (needs blue-hour sky preset in look_k8.gd), Charlie hidden behind Jade in C1, bug proxies read black.
NIGHT DONE. All 4 pages await Jade: jade_char_local 04b (face first!), mocap_free_local fm3b, concepts_half2_local r3, godot_drop_local dance.

# Resume runbook (V4 2026-10-18 is current; ROUND 10 handoff is current; older blocks below are history)

## 2026-12-03 ROUND 11 HANDOFF: READ docs/handoff_2026-12-03_round11.md FIRST
Art direction reset (Fable briefs), dance battle RENDERED but not assembled (command in the handoff), drawn look on Room A, free mocap + Mixamo/Rokoko, anime face r4. Five review pages open for Jade. Nothing running; both repos pushed.

## 2026-12-03 ROUND 10 HANDOFF: READ docs/handoff_2026-12-03_round10.md FIRST
UPDATE ~late 12-03: concepts-r1 answered (stationery bugs, kept-everything Eraser, drawn look, one night). Running: battle (dance + menu bookends; native_battle.md), face MakeHuman wrap (face_mh_wrap.md), free mocap (free_mocap.md), Fable round 2 (vibecoded-completion system + stationery bug cast, page concepts_half2_local), drawn-look room test (drawn_look.md, page drawn_look_local). Queued after: the turn as one shot, handwriting bridge, voxel removal near cast, CC BY credits.
UPDATE ~14:30: Jade answered all 6 cards (docs/decisions.md). Scratch deleted. Agents running: remesh (engine/checkpoints/remesh_qw.md, page face_quality_local), stage re-render + battle to 119.02 (engine/checkpoints/native_battle.md, page godot_drop_local), free mocap + AI-OK dance packs (engine/checkpoints/free_mocap.md, page mocap_free_local), Fable art direction for half 2 (docs/art_direction_half2_fable.md). If interrupted, relaunch each with "resume from your checkpoint". ~15:00: Fable brief done (docs/art_direction_half2_brief.md; battle style dance-vs-menu awaits Jade, battle agent told to hold after the stage re-render). Remesh done (face-r2); Jade chose MakeHuman head shaped to Jade -> face agent running (engine/checkpoints/face_mh_wrap.md).
UPDATE ~14:00 (bottom of the handoff): card 5 done, QuadWild outputs in bakeoff/remesh_spike/qw (Jade's has 1 pinch vertex); subagent brief ready to start.
Act 3 in Godot through 112.43 (stage + first battle turn awaiting Jade). ALL open questions on docs/pages/godot_drop_local (open-2026-12-03). Face route B (Jade first) queued with Faceit proven headless. Nothing running; both repos pushed.

## 2026-12-03 ROUND 9 HANDOFF: READ docs/handoff_2026-12-03_round9.md FIRST
Drop + verse 2 (81.4-107.15) approved natively in Godot with the smooth band and fixed cast. Motion swap (canonical sets) and stage units were in flight; face route page open for Jade. The handoff says how to take in Jade's pasted decisions.

## 2026-12-02 ROUND 8 HANDOFF: READ docs/handoff_2026-12-02_round8.md FIRST
Godot is now the DEFAULT over the engine (Jade). 81.367-86.385 fully native by default (bhv + HUD plates). Act 3 drop A1/A1F (86.385-88.033) native + k8 look (act3a clip, world dE 2.61). Band after the drop = smooth glTF cast (first stretch behind --drop_heroes smooth). Page docs/pages/godot_drop_local drop2 has 6 open cards for Jade. Both repos pushed. Nothing running.

## 2026-12-02 ROUND 7 HANDOFF: READ docs/handoff_2026-12-02_round7.md FIRST
Charlie hair round 3 APPROVED by Jade (temple "bunny ears" fixed). Native world clip with v8 feet (gw3-v8 page) and native act-3 behaviour (--bhv native, off by default, parity confirmed on stills) built. Nothing running. Next: bhv2 re-render + page, Jade's 3 behaviour questions.

## 2026-12-02 ROUND 6 HANDOFF: READ docs/handoff_2026-12-02_round6.md FIRST
Charlie front-view beige hair fixed (round 2; page 2026-11-28z awaits Jade). Both repos pushed. Nothing running. Next: Jade picks from parked list.

## 2026-11-28 ROUND 5 HANDOFF: READ docs/handoff_2026-11-28_round5.md FIRST
NEXT SESSION = ONLY Charlie's remaining beige hair (visible straight-on: forehead band under the fringe). v8 is now the Godot default. playthru pushed. Nothing running.

## 2026-11-28 ROUND 6 DONE: Godot preset v8 (feet blend; Jade's snap + 7 pops fixed), Charlie hair colour fixed (charlie.glb)
Eyeball page docs/pages/eyeball_check_local/ 2026-11-28v (F8* groups v7|v8, hair colour before|after). Logs engine/checkpoints/feet_pops_v8.md, charlie_hair_color.md. Awaiting Jade: make v8 default? hair sideburn/temple OK? Page clips are gitignored hard links from bakeoff/godot/out/v8 + bakeoff/common/_work/{feet_v8,haircolor} (review.py now keeps page copies if those go). playthru local commits not pushed: review.py fix, feet_ik.blend.

## 2026-11-28 ROUND 4 HANDOFF: READ docs/handoff_2026-11-28_round4.md FIRST
playthru wired (QA parity), act-3 world 81.367-86.385 fully native in Godot (gw2), playthru world/ pushed, eyeball page awaiting Jade (toe snap fix? cheekfix? walk clips?). Nothing running.

## 2026-11-28 ROUND 5 DONE: gw2 (all 256 world objects native, chute figures ported), playthru world/ pushed, eyeball page
Pages: docs/pages/godot_world_port_local/ (gw2), docs/pages/eyeball_check_local/ (2026-11-28i). Awaiting Jade: fix Jade toe pop at 82.31 (hero.gd _feet() unblended lock release; likely one of her 7 Godot-only pops)? cheekfix into schema? add walkreal/carriage vB2 to motion_bakes? Disk ~2 GB free (shared): scratch bakeoff/common/_work/eyeball (465 MB) deletable.

## 2026-11-28 ROUND 4: items 1+2 of round-3 handoff DONE
(1) playthru wiring committed 48a7dee (QA parity 0 diffs; log engine/checkpoints/playthru_wire.md). (2) Native Godot act-3 world 81.367-86.385 at oracle parity (world dE 2.218 vs 2.224 oracle), project bakeoff/godot_native/, page docs/pages/godot_world_port_local/ (gw1), log engine/checkpoints/godot_world_port.md. playthru world/ helpers UNCOMMITTED in ~/Documents/playthru (needs Jade review + scan before push). Open questions for Jade in both checkpoints. Machine shared with another Claude: GPU via `flock /tmp/vibesong-gpu.lock` + nvidia-smi check.

## 2026-11-28 ROUND 3: READ docs/handoff_2026-11-28_round3.md FIRST
Godot move under way: playthru Phase 1 pushed (public), turn join decided (81.367 + 4-frame fade), pre-turn 2D stays engine. Nothing running; next-session options in the handoff.

## 2026-11-28 ROUND 2: READ docs/handoff_2026-11-28_round2.md FIRST (bottom: answers taken in; Phase 1 running)
v7 default (engine + Godot) and Phase 0 look test (outcome b) done and committed. Waiting for Jade's round-2 answers from media/decisions.html; the handoff says how to take them in and what each answer leads to.

## 2026-11-28 HANDOFF: READ docs/handoff_2026-11-28.md FIRST
v6 done in engine (eg10) + Godot (bk7); carriage vB2 (c2) awaiting Jade; fret-hold agent in flight (engine/checkpoints/fret_hold.md, uncommitted). Open decisions listed in the handoff.

## 2026-11-27 HANDOFF: READ docs/handoff_2026-11-27_engine_v6.md FIRST
Engine glTF v5 + strap v2 is the current best (page docs/pages/bakeoff_engine_local/). DECIDED: move to Godot + reusable toolkit, plan docs/plan_godot_toolkit.md (start with Phase 0 look test). v6 agent in flight (STOPPED for restart: fixes done, renders/QA/page left; see handoff 'STATUS') (P13 default, Max/Charlie wings, strap flapping) -> checkpoint engine/checkpoints/mc_wings_p13.md. Nothing committed.

## 2026-11-26 (night) JADE: "fix it in Godot first" -> fix agents running
GODOT v3 DONE (thigh + guitar agents finished): page docs/pages/bakeoff_local/ (ver 2026-11-26bk2, Godot v3 + hands close-up), QA bakeoff/qa/out/godot_v3.md. All 3 glbs rebuilt (weld + fill_cuts, holes 0). Weak: Charlie hair dome under thrown cap, fused finger block, formation clash (Max neck into Charlie 8.5 cm), Jade armpit web in spin. Awaiting Jade.
11-27 JADE: arms 'a lot better'. Charlie hair too poofy -> trim to just longer than Ricky's: agent makes T1/T2/T3 lengths + fixes brow band/sideburn/neck seam, checkpoint engine/checkpoints/charlie_hair_trim.md. Still uncanny: weight distribution while walking? + asked about downloadable walking/guitar mocap -> research+diagnosis agent, checkpoint engine/checkpoints/walk_weight.md, page docs/pages/walk_weight_local/ ($0; video-model mocap idea awaits her OK).
Hair trims DONE (T1 photo-match / T2 / T3; Godot --hair, engine --hairlen; pages bk5 / eg5; default still curls). Weak: heavy blocky brows, seam line at back, ear marks. Jade APPROVED P13. Agent: P13 default + cleanup, then Max/Charlie wings fix -> --gltf v6, checkpoint engine/checkpoints/mc_wings_p13.md.
WALK v4 DONE: --gltf v4 = 100STYLE Monk walk (CC BY 4.0, credit Ian Mason) lower body/pelvis/spine + v3 guitar layer; causes = 113 steps/min vs real 69-91, crouched toe-first landing, pelvis bob 5 cm wrong phase. Pages walk_weight_local + bakeoff_engine_local eg6. Awaiting Jade.
11-27 JADE: 'huge improvements', v4 (she said v5) = direction. Jade wings DONE = engine --gltf v5 (eg7; rig.py 'wings' option, strands 209->2). Strap DONE = --gltf v5 --strap v2 (eg9; cast_gltf_strap.js surface-draped, tan strap; page patches engine/out/dev/{jade_wings,strap_fix}/page_patch.py must be re-run after make_page.py). Was running: + floating guitar straps (checkpoint engine/checkpoints/strap_fix.md); both add versions to bakeoff_engine_local. Hair: Jade gave inputs/charlie_youtube_interview.png (2013, era-correct) -> P13 DONE (--hair/--hairlen P13; nano-banana pro + Hunyuan 4-view; brows repainted; fal $1.50, ledger $26.68; pages bk6/eg8). Weak: ragged hair edge at ears, ear tops poke through, quiff spikes. Awaiting pick.
JADE: do (1) first + blend downloaded walk mocap with guitar playing -> same agent Part C: engine --gltf v4 (walk mocap lower body/pelvis + guitar layer upper), pages bakeoff_engine_local + walk_weight_local.
ENGINE+glTF DONE: flag --gltf v2 (with --cast r10 --pants v1 --walk mix --phys r15); sync engine/tools/gltf_cast/sync.sh; LOCAL page docs/pages/bakeoff_engine_local/ (ver 2026-11-26eg2: cur|r15_v2|Godot v2|Godot v3|engine v1|engine v2). QA: pops 0/0/1 (Charlie elbow at hat throw, same in Godot), pairs PASS (trio spread), landing 84.353. Weak: hat starts from r10 hand, mitten fingers, hair dome. Awaiting Jade's engine pick.
11-27 Jade: fix Charlie's hatless hair (no-cap version). Web search for real photos found nothing; agent uses inputs/charlie_anime.png curls; fixes charlie.glb + wires Godot and engine; checkpoint engine/checkpoints/charlie_hair.md; new versions on both local pages. DONE: hair_hatless.py (nano-banana + Hunyuan graft), pages bk3 (Godot v4) / eg3 (engine v3), fal $0.91. Weak close-up: dark band over brows (headband look), flat sideburn block, jagged neck seam. Offered cleanup.
GUITAR NATURAL DONE: cause = strumming arm posed to fit guitar (elbow 125-131 vs real 80-100, upper arm 40-53 fwd, wrist -35); fix = guitar hung to suit relaxed arm + 8th-note forearm strum. Engine --gltf v3 (eg4), Godot --guitar natural v5 (bk4). New QA arm_posture.py / ergo_* mech_* rows. Weak: Max Strat high at belly, tilt 20, chest gap. ref/raw 867 MB deletable. Awaiting Jade.
11-27 Jade: guitar motion directionally correct but weird/unnatural -> agent diagnoses vs real guitarists (mocap/hand pose), fixes in engine --gltf v3, then ports to Godot after hair agent; checkpoint engine/checkpoints/guitar_natural.md.
Items 0-7 + 9 of docs/handoff_2026-11-26_bakeoff.md, IN GODOT (bakeoff/). Item 8 (faces) deferred, not asked yet.
Agent GUITAR: items 0-6 + 9 (check.py guitar checks, strap, palm IK + rotation, elbow poles, fingers, strum, hat throw, Max/Charlie mesh seams), checkpoint engine/checkpoints/godot_fix_guitar.md.
Agent THIGH: item 7 Jade only (close pocket-cut holes in jade.glb, open-boundary QA check), checkpoint engine/checkpoints/godot_fix_thigh.md.
Render v3 -> new column on docs/pages/bakeoff_local/ (LOCAL).
Agent ENGINE (parallel, Jade asked): glTF cast into our three.js engine behind a new flag (--cast gltf), same QA, ports the Godot guitar fixes once those agents are DONE; bakeoff/ read-only for it; checkpoint engine/checkpoints/engine_gltf.md; LOCAL page docs/pages/bakeoff_engine_local/ (cur | Godot v2 | engine+glTF). If interrupted, relaunch each with "resume from your checkpoint". ~15:00: Fable brief done (docs/art_direction_half2_brief.md; battle style dance-vs-menu awaits Jade, battle agent told to hold after the stage re-render). Remesh done (face-r2); Jade chose MakeHuman head shaped to Jade -> face agent running (engine/checkpoints/face_mh_wrap.md).

## 2026-11-26 (night) HANDOFF: READ docs/handoff_2026-11-26_bakeoff.md FIRST
Jade on the Godot test: walking + gravity a lot better; Jade thigh see-through; Max arms clip through guitar; Charlie hands stick out straight. Fix list (items 0-9) in the handoff; NOT started (she said don't build yet). Engine choice (Godot port vs keep engine + glTF cast) undecided.

## 2026-11-26 GAME-ENGINE BAKE-OFF (Jade: tired of hand-spotting uncanny glitches)
GODOT TEST DONE: LOCAL page docs/pages/bakeoff_local/index.html (cur|r15_v2|Godot|Godot+pixel), log engine/checkpoints/bakeoff_godot.md. Gains mostly from rebuilt skinned glTF cast + Blender retarget (portable to our three.js engine); Godot look != voxel world. Full port ~30-55 agent-days. Coordinator rec: HYBRID = keep engine, import glTF cast + retarget + bakeoff/qa checks. Weak: Max/Charlie faces changed, Jade trouser holes (hands were fused to pockets), mitten fingers, no straps, cap stays on during throw. Awaiting Jade's pick. fal $1.24.
Arms agent cut to diagnosis only (engine/checkpoints/arms_r16.md). Godot test running: shared rigged glTF cast in bakeoff/common/, Godot project bakeoff/godot/, auto uncanny-motion QA bakeoff/qa/, LOCAL page docs/pages/bakeoff_local/; checkpoint engine/checkpoints/bakeoff_godot.md. Jade 11-26: GODOT ONLY for now. Unity/Unreal deferred (logins; Unreal disk). Jade has a new hard drive to install later (not today, Thanksgiving); revisit Unreal after. Arms diagnosis DONE: stray arms = r10 asset segmentation leftovers, not anim code -> Godot agent rebuilding Max/Charlie unposed w/o guitar.

## 2026-11-26 r16 ARMS (superseded by bake-off above)
Jade: fix Max/Charlie duplicated/weird arms + move like normal video-game characters. Agent building `--arms v1`; checkpoint engine/checkpoints/arms_r16.md, LOCAL page docs/pages/arms_r16_local/. If interrupted, relaunch with "resume from engine/checkpoints/arms_r16.md" (brief = handoff_2026-11-26_r15.md bottom).

## 2026-11-26 (late) HANDOFF: READ docs/handoff_2026-11-26_r15.md FIRST
r14-r15 COMMITTED (d5c71bc). NEXT SESSION: Max/Charlie arms duplicated + weird -> clean video-game-style arms (see handoff bottom section).

## 2026-11-26 r14 DONE: why the motion is uncanny (both agents finished, nothing committed)
Findings engine/checkpoints/motion_uncanny_r14.md + engine_options_r14.md; LOCAL page docs/pages/motion_r14_local/index.html.
Ranked causes: (1) leg-IK pelvis pops 8-18 cm in one frame in ALL variants (figure.js), (2) root follows the old v44 path not the mocap travel (Max 2.8x too fast -> overstretched legs -> pops), (3) jumps fall at ~0.45 g (AI refs already ~0.7 g, beat-retime 0.78x, retarget -15%), (4) crouch/landing only ~60% as deep as the source, (5) no secondary motion, (6) no --mblur in the test clips.
Proof flag --walk mix --phys r14 (airborne x1.37 -> 9.9 m/s^2; lands ~0.1 s before the 84.35 bar). Recommendation: no game engine; fix 1-4 in-engine + springs for hair/hem/hat; MuJoCo only as a gated experiment later. JADE 11-26: "fix it" -> agent building --phys r15 (fixes 1-5, landing kept ON the 84.35 bar by moving takeoff later), checkpoint engine/checkpoints/motion_fix_r15.md, LOCAL page docs/pages/motion_r15_local/. r15 DONE (page has cur/r14/r15; pops 0, g 9.9 on bar, crouch 28 cm) BUT trio bunches 82.4-84.4 (Jade covers Max at the jump) -> r15b formation + stronger springs agent running, checkpoint "## r15b formation" in motion_fix_r15.md, renders *_r15_v2.mp4. If interrupted, relaunch with "resume from your checkpoint".

## 2026-11-26 HANDOFF: READ docs/handoff_2026-11-26_r13.md FIRST
r10d-r13 committed. NEXT: Jade wants to know why all walk-dance versions look uncanny / unphysical, and whether a physics/game engine can restore the mocap's gravity (hypotheses + plan in the handoff). Awaiting her verdicts on --pants v1 and --walk mix.

## 2026-11-25 (evening) HANDOFF: READ docs/handoff_2026-11-25_r10.md FIRST
--walk mix DONE (+ mix0 no-spread; Charlie acoustic in front under mix only). Page docs/pages/walk_mix_local/. Weak: wide spin arms, twirl+spin long 83.7-85.3, bunch ~83.0, stride landing. Awaiting Jade.
JADE walk picks 11-25: combo --walk mix -> Max/Charlie = mocap c_real_trio_kling walk+strum; Jade = f_real_jade_side_sd20 walk (loopable) + d_real_jade_sd20 jump spin; spread like ref B. Agent running, engine/checkpoints/walk_mix.md, page docs/pages/walk_mix_local/. SAVE FOR LATER: e_real_trio_veo motions useful in SECOND HALF (engine/out/review/walkref_r12/).
walk keyA + mocapB DONE (both partial: trio overlap hides moves; mocapB = GVHMR local on 3090, $0; Jade body groove good, Max/Charlie stroll, T-arms on jump). Waiting on Jade: pick/hybrid + spread paths like ref B. Pages walk_keyA_local, walk_mocapB_local, pants_r12_local, half1_r11_local.
walkref_r12 DONE (6 clips, $3.53 CF; ledger $23.07; docs/pages/walkref_r12_local/). Running in parallel on --pants v1: (a) --walk keyA hand-key from refs B/F/D (engine/checkpoints/walk_keyA.md, page walk_keyA_local); (b) --walk mocapB GVHMR/WHAM or fal sam-3 fallback cap $3 from refs F/E/C (engine/checkpoints/walk_mocapB.md, page walk_mocapB_local).
11-25 later: r11 half1 DONE (docs/pages/half1_r11_local/). Review pages now use docs/pages/_lib/abswitch.js (toggle fix). --pants v1 DONE (cloth pants + twirl-landing foot fix; docs/pages/pants_r12_local/; awaiting Jade). walkref_r12 still running; (a)/(b) agents to build on --pants v1.
HALF1 r11 DONE 11-25: out/review/half1_r11.mp4 = r10 build + --act2fix v1 --jadetrans v1 (+r10d eyes; walk = hand-keyed). LOCAL page docs/pages/half1_r11_local/ (r11 | current v4, abswitch.js). Diff vs r10 only 53.03-53.43, 55.9-67.73, 75.30-75.67 + Jade eye px. Nothing committed.
JADE 11-25 late: approved r10d eyes, act2fix v1, jadetrans (v1) -> r11 half1 render agent running. Walk still funny. Running: (1) video-model walk-dance REFERENCES, cap $5, engine/checkpoints/walkref_r12.md, page docs/pages/walkref_r12_local/; THEN two parallel agents: (a) hand-key moves from refs, (b) GVHMR/WHAM mocap from refs -> retarget. (2) bowleg pants fix (her diagnosis: rig treats whole leg as pants volume; worst at spin-jump landing) --pants v1, engine/checkpoints/pants_r12.md.
ALL 4 DONE 11-25 (waiting on her picks, nothing committed): r10d Jade eyes (engine now exports r10d; models_r7.md "## r10d eyes") · act2fix v1 (duck stays + yellows on "functions", ▶ switches colour on hits; docs/pages/act2_fix_local/) · jadetrans v1/v1b (1:15 + 0:53 pixel sing<->stand in-betweens; docs/pages/jade_trans_local/) · walk hymo/hymo2 + skin jade (HY-Motion + hyper3d rig; fal +$0.52, ledger $19.54; docs/pages/walk_r11_local/).
JADE NOTES IN: half1 r10 "pretty good"; Jade eye whites too dark vs Max/Charlie -> r10d paint-only agent (models_r7.md "## r10d eyes"). Page video renamed half1_r10c_540_v2.mp4 (cache bust; she saw old video for both). Asked: better motion tools now we have fal? -> survey agent -> engine/checkpoints/motion_tools_survey_2026-11-25.md.
JADE OK 11-25: try survey options 1 (HY-Motion text-to-motion) + 2 (auto-rig) on the 82-86 walk-dance -> agent, cap fal $3, checkpoint engine/checkpoints/walk_r11.md, page docs/pages/walk_r11_local/. Also pixel Jade sing<->stand sprite transition (pops) -> agent, checkpoint engine/checkpoints/jade_trans.md, page docs/pages/jade_trans_local/. r10d eye agent still running.
JADE 11-25: 0:56 rubber duck should not disappear; 1:00 tiles Max's guitar hits turn colorful -> agent, flag --act2fix, checkpoint engine/checkpoints/act2_fix.md, page docs/pages/act2_fix_local/.
r10c cast (Jade brows/pencils/strand fixed) + first half rendered with it behind --cast r10. Idle; waiting on her notes on
docs/pages/half1_r10_local/index.html. r10 work uncommitted.

## 2026-11-25 (morning) HANDOFF: READ docs/handoff_2026-11-25_r9d.md FIRST
r9 -> r9d 3D cast (whole-body Hunyuan voxels, Meshy paper retexture for natural eyes). Her r9d notes IN (see handoff): Max/Charlie lead = r9c; Jade lead = unpainted r9 eyes + fix pencils; keep native r9 face shape.
Review page LOCAL only: docs/pages/r9_cast_local/index.html. r9 work committed.

## 2026-11-24 (night) HANDOFF: READ docs/handoff_2026-11-24_r8f.md FIRST
r8f sent (Jade GA from her anime sheet; Max/Charlie side and head shape). Idle; waiting on her r8f, headphones and half1 v4 notes.
Review pages are LOCAL only (docs/pages/r8b_face_local/, docs/pages/r8_cast_local/). Nothing committed.

## 2026-11-24 (late) JADE r8 FACE NOTES IN -> r8b mix running
(r8 artifact BNxdToo9 no longer exists as of this note; use the local page.)
Her paste: face = MIX (G's face; eye whites truly white like GC, G's sometimes go skin-toned; some dimensionality, not flat,
but not GS's large non-Asian nose; GS chin + cheek shape OK). Head size as is; hair down fine; bun pencils fine.
She also wants a LOCAL html page with all candidates together (no artifact): docs/pages/r8b_face_local/index.html.
r8b DONE: FACEDESIGN GM (55% sculpt, lead) + GM2 (100%); $0 spend; r6 identity max diff 0. Local page SENT to Jade:
docs/pages/r8b_face_local/index.html (rebuild: face_r8/run_mix.sh show + make_page_r8b.py). Her r8b pick: GM. r8c hair-down DONE: GMd1 (straight) / GMd2 (layered), top section of the same local page; HER PICK: GMd2. Note: headphones look unattached (neck band missing) -> r8d DONE (silver slider arms + charcoal band, GM family only; top of the r8b local page; awaiting her ok). Cast agents launched: Max + Charlie (GM treatment), pages local docs/pages/r8_cast_local/. MAX DONE (FACEDESIGN GM8; max.html sent; blink specks in shared facegen rig = also in Jade GM, open). CHARLIE DONE (charlie_r7.js; charlie.html + index.html sent). Open: ladybug float at 101.5, r6 thrown-cap prop, subtle smiles (Max+Charlie), blink specks, Jade crown rings in-cut.
JADE (late): do those fixes; Max/Charlie must evoke inputs/{max-anime,charlie_anime}.png; try anime sheets -> Hunyuan 3D. Agents: cast_anime (Max+Charlie trial), fixes8 (specks, crown, ladybug, cap prop). Checkpoints in models_r7.md '## r8e anime' / '## r8e fixes'. MAX r8e DONE (hybrid: Hunyuan head-closeup hair + GM face recipe; raw Hunyuan trial on max.html; fal tally $7.97). CHARLIE r8e DONE (PixelLab cute redraw of sheet head -> Hunyuan -> GM recipe; new cap/curls; ladybug + cap props fixed). Max skin FIXED (--skin_to; remaining 156 darkness = act4 stage-right lighting ~0.6x, pre-existing, offer fill light). Face agent r8e fixes DONE (blink rig fix all 3; crown smooth at 150/156, faint steps 101.5 upper-left). Max/Charlie pages re-rendered post-fix; Max eye-white regression fixed. ALL r8e SENT to Jade (r8_cast_local/index.html + r8b_face_local/index.html). Her r8e verdict: better, good front, weird SIDE (jaw/head). r8f: use Hunyuan anime meshes for skull/jaw/profile (Max, Charlie agents); Jade anime-sheet trial + hybrid (face agent). Checkpoints '## r8f ...' in models_r7.md. MAX r8f DONE (Hunyuan head-closeup shape, --mix 1.0, r8e face baked; MAXDESIGN r8f default under GM8; $0). CHARLIE r8f pass2 DONE (GM8F; jaw/neck/nose fixed; side hair still boxy, jaw specks). JADE GA DONE (FACEDESIGN GA/GA8; fal +$1.275, ledger $9.245, now locked). ALL r8f SENT. Coord notes on GA: side profile face hidden by hair curtain, temple blotches/strays, 3/4 face pinched; raw Hunyuan head is nice. Open offer: fill light stage-right at 156.
Checkpoint engine/checkpoints/models_r7.md "## r8b mix". Cast (Max/Charlie) still paused at 19:00 entry.

## 2026-11-24 15:40 CHECKPOINT — READ docs/handoff_2026-11-24_v4_r8.md FIRST (v4 2D sent; r8 Jade face page v2 sent; cast r8 running)

## 2026-11-24 (latest) v4 SENT to Jade — brief docs/half1_v4_brief.md
Jade liked v3; asked to fix the §5 weak list + 0:24 purple chain and 0:28 pencil rainbow via PixelLab. act2 DONE (report in engine/checkpoints/half1_v4_act2.md; idents pass; hatch cut-outs softened in v4b follow-up, checked
at 57.8). TODO after act1: Jade's pencil rainbow also appears in Act II chorus (~57.8 s), still flat bands; reuse act1's new
rainbow there via the act2 agent. act1 DONE (engine/checkpoints/half1_v4_act1.md; idents pass; 50 PL gens). rainbow wired into chorus (v4c). BUILT engine/out/review/half1_pl_v4.mp4 (0 fallbacks); page https://claude.ai/artifact/9rebXTSrZQ3bfeMB1LneEg (GONE 11-24 late; use local docs/pages/half1_v4_review/index.html)
(source docs/pages/half1_v4_review/, v4|v3). Merged identity checks PASS (engine/out/dev/half1_v4/merged_ident/RESULT.md); checkpoints engine/checkpoints/half1_v4_{act1,act2}.md. NEXT: Jade's notes on v4.
Also in flight: r8 face agent (Jade's r7 face review: face mix / jaw wider / hair down needs work / "copy the PixelLab
face"; asked which fal/Cloudflare tools fit). Checkpoint: engine/checkpoints/models_r7.md "## r8 face"; out
engine/out/review/chars3d_r7/face_r8/; page source docs/pages/r8_face_review/ (coordinator publishes).
Follow-ups sent to the r8 agent: cute cartoon, not skull (memory 3d-face-direction); lead = hy31_front face at 390
(raw/clean); rebuild the bun pencils to canon; a cute hair-down variant; then Max + Charlie the same way
(docs/pages/r8_cast_review/). r8 Jade page PUBLISHED https://claude.ai/artifact/BNxdToo9fFjH65J3u6x9ha (waiting on
her paste; coordinator flagged 3/4 face streaks, ribbed crown, bun wedge to the agent). Agent now on Max + Charlie. fal cap lifted by Jade ($100 loaded; agent flags near $90).
IF INTERRUPTED: no agents survive a restart. Read the three checkpoints (half1_v4_act1.md, half1_v4_act2.md, the
models_r7.md r8 section), then relaunch each unfinished unit with its brief + "resume from your checkpoint".

## 2026-11-24 (later) half1_pl_v3 SENT — READ docs/handoff_2026-11-24_half1_v3.md FIRST (brief: docs/half1_v3_brief.md)
Jade liked half1_pl_v2 but everything around the new heroes read lower-bit. Units core / act1 / act2 upgraded backgrounds, props,
UI/type and motion behind `--art2d pl` (checkpoints engine/checkpoints/half1_v3_{core,act1,act2}.md, proof engine/out/dev/half1_v3/).
Cut: engine/out/review/half1_pl_v3.mp4 (720p, zero fallbacks). Review page (v3 | v2 switch): https://claude.ai/artifact/7LKJ9q5Dh3UUuaFSH5KixG (GONE as of 11-24 late; source still local)
(source docs/pages/half1_v3_review/). Coordinator reviewed stills only, NOT playback. Uncommitted. PixelLab ~1427 gens left.
Coordinator override: Act II tiles were redrawn at 2x in their original designs (Jade had said keep the originals); told her.
Still weak: 1:16 zoom on rainbow 出发 blocky; PAINT IT card + FIXTURES/FUNCTIONS letters 1x (scene raster() needs dens); busy hatch
55.7-61; flat grey void ground; press_start Jade two-pose pop; save screen untouched; Jade reaches the start line ~1.3 s early.
NEXT: Jade's notes -> fix pass; then 1080p master + full stitch with `--art2d pl`.

## 2026-11-24 HANDOFF — READ docs/handoff_2026-11-24_half1_pixellab.md FIRST
First half (0–86.4 s) rebuilt with PixelLab heroes, Eraser v2, new Act I tiles, void objects behind `--art2d pl` (default off). Nothing committed.
Cut awaiting Jade's notes: engine/out/review/half1_pl_v2.mp4. NEXT: her notes → fix pass; 1080p master + full stitch held until then.

## 2026-11-23 HANDOFF (3D character thread) — READ docs/handoff_2026-11-23_characters.md FIRST
Ricky→Max rename done repo-wide (uncommitted; Max was always the guitarist). PixelLab 2D cast built (assets/sprites/pixellab/, not wired in).
NEXT SESSION: improve the 3D character design (engine/src/core/heromodels/heroes.js); plan + pointers in the handoff file.

## V4 (2026-10-18) — CURRENT. Jade approved the v3 critique; start with docs/v4_brief.md (plan + checkpoints + verification).

### v4.8 PLANNING (2026-10-21) — READ docs/v48_brief.md FIRST
NOTE 10-23: Jade deleted all v4.8 review artifacts; every claude.ai link in this block is dead. Page sources stay in docs/pages/v48_*/ (republish to get new links).
Critique of v4.7 (A1-A12, Jade agreed to all) + acting direction with her subtext (Part B), results in Part D. Spend this round ~$16.
Card 03 acting test DONE ($4.63): page https://claude.ai/artifact/NiDpjK6aTKVuGNktyG8U41, state engine/checkpoints/v48_acting03.md; waiting on her pick. Lesson: never name a shot size in a first-frame Seedance prompt (it recomposes); pin the composition.
A/V note 10-22: Jade hears full_v4.7 (Debian default player, USB headphones) with different sync than the browser pages, though the files are frame/audio identical; sync test engine/out/review/av_sync_test.mp4 + https://claude.ai/artifact/JzqKio9KnYCRB2qyb4pmid . Result: browser perfect, Debian player slightly off -> ALWAYS publish full cuts on a browser page for her review.
06 SYNC 10-22: B3 never snaps (improvised mouth; lip closure before '-elf'); no offset or warp fixes it. Page https://claude.ai/artifact/D1tdohZwTZnMnNQjFcj2tf ; Jade picked 06 = v4.7 take + fix the floaty arm patch (make it behave sewn on) -> DONE: p06 'v47p' live (sewn-on patch, tools/cutscenes/pb_sewn48.py), page https://claude.ai/artifact/82Jqz7pn2VTFCdciyp18D2 ; Jade 10-22: better but floats over hair, should wrap/face away as the arm turns -> round 2: A cylinder decal 'v47c' built (tools/cutscenes/pb_cyl48.py, not live); B video edit failed upstream (p-video-replace 7003, aleph 2047 credentials). Page v2: Jade 'both weird: you can see where the circle is supposed to go under the disc, and it becomes a half circle with the arm' -> round 3: C label-shaped replacement (use the drawn label's own silhouette as mask) + D CF video edits (flux-3-video v2v, gemini-omni-flash, grok-imagine-video), cap $6. Runway 2047 is a Cloudflare-proxied provider credential error (not Google). Round 3 DONE ($0): C 'v47l' label rewrite (tools/cutscenes/pb_label48.py) = recommended, not live; D: grok edit needs upload URL, flux-3 v2v only continues, gemini-omni specs ready ($4.8-7.5/try, not run). Page v3 sent. Jade: label 'almost good enough, trim the white so the original black ring is not blocked' -> r5: writes only on label-white >=5 px from band/border (proof image), p06 'v47l' LIVE; Jade APPROVED 10-22 ('good, this works'). Card 06 DONE.
Acting (all live, frame-exact 24 fps upscales after the 25 fps drift fix): 03 A1 +0 · 04 t2 (-0.25) · 05 t1 (-0.105 = her +2) · 06 B3 fit +0.933 (her 'off by syllables' fixed) · bridge t2 plain fit. Pages: 06 timing https://claude.ai/artifact/HvrsU4pXuPaECZ6owyqWZ4 (v2, but its clips are the lanczos build; same timing) and bridge fit vs warp https://claude.ai/artifact/3B3JkQ6o8k6MMyyocvPuTC ; Jade 10-22: 06 fit + bridge fit approved ('fit is perfect'). ACTING DONE. Stale: docs/pages/v48_timing/ (drifted clips). Acting spend ~$14.2. Details engine/checkpoints/v48_acting.md ROUND 5.
Deleted with Jade's OK (10-21): full_v4.6_1080p.mp4, review/v43-v45, v47 card work mp4s, stale Chrome profiles. Disk ~1.7 GB.
WAVE (launched 10-21 ~18:00), plan items in docs/v48_brief.md, one checkpoint each engine/checkpoints/v48_<unit>.md, clips engine/out/review/v48/<unit>/, backups engine/out/bak_v48/<unit>/, switches null = v4.7:
  v48_open (A1 cold open + A6 drawer/aged page; cold_open, press_start, spread.js, page textures; cap $3) · v48_chorus (A2; act2/*) · v48_act4 (A3 lock, A4b gang wide, A5 bridge, act4 HUD; act4/* not paper.js) ·
  v48_act3 (A4a rap, A9 flood, doubled tag; rap/battle/flood) · v48_walk (A12 dance-walk; turn.js, new motion only) · v48_subtract (A7 rest, A8 one subtitle style, A10; subtitles, type/, act1 gags, hud5, drop2, verse2_r5 subs).
  ALL UNITS DONE 10-22 (subtract: GAGS_V48, HUD5_V48 off, PARTY_V48 off, SUBS_V48 cartridge_pixel, GLYPH_CLOSE_V48 paper). full_v4.8 540p SENT: engine/out/review/full_v4.8.mp4 (exit 0; checks full_v4.8_check/: 0 one-frame flashes, 172/242 cuts on 8ths vs 179/250 in v4.7). Review page https://claude.ai/artifact/EJ6ybTBwXm4BtXHDFfsz9h (src docs/pages/v48_review/). Jade 10-22: ALL 10 sections = v4.8; dance = needs work ('spin good, earlier moves generic; anime art style, base on real kpop/pop MV moves') -> v48_dance: S1 'hey hey hey' 92.566-94.233 built (3 takes), page SENT https://claude.ai/artifact/1yoVERxVgJSnk3R5iKUMEp ; S2 drop-2 whistle answer 181.9-183.3: 4 takes stuck at provider (job ids in engine/checkpoints/v48_dance.md); DANCE_INS_V48 in show/main.js; S1 = spin re-timed: LIVE 'v2a' (cut in at takeoff on the 93.000 cut, to 94.233; patch via tools/cutscenes/pb_smalllabel48.py), alt 'v2b'; page v2 sent. S2 jobs dead (~3 h); S2 DONE ($2.30): spin a1up (pick) / V arms b2 / two-step b1 on the dance page v3; Jade 10-22: s1 = A takeoff (v2a), s2 = spin (a1up) -> both LIVE, real-tree render of S2 = reviewed clip (diff 0). MASTER engine/out/master/full_v4.8b_1080p.mp4 DONE (clean; differs from v4.8 only in the two dance windows). Launch cut 3 re-done with S2 (band treatment), page v5 sent. Shadow tree engine_v48dance deletable; $4.66 so far. 1080p MASTER DONE: engine/out/master/full_v4.8_1080p.mp4 (440 MB, decodes clean, 0 flashes, = 540p except mblur at 174.57). Launch cuts + thumbnails DONE (engine/checkpoints/v48_launch.md), page sent https://claude.ai/artifact/NoGwFGpXym2amQiG6bgCoZ ; Jade: 9:16 cuts squished -> 2D parts of cuts 1-2 were non-uniformly stretched by native portrait render; FIXED (2D shown as an uncropped band over a blurred copy; 2D spans 70-100% of width so no crop works). Thumb: Jade picked B for now, likes D; wants new candidates like D from the last cards with all three (E1 outro bench, E2 end page) + an anime band-singing one (F, the 1:47 stage card); A dropped. Built B/D/E1/E2/F/C, Jade 10-22: cut1 = post CLEAN, cut2 = post CLEAN, cut3 = needs work ('parts squished; during the whispered 一笔一画 only the center 2 characters visible, pan across them') -> FIXED (montage band, pencil band shows all four, terraces + graphite pan in reading order on the whistle notes); page v4 sent, thumbnail F first + E2 second (YouTube A/B test). Dance insert at 181-183 would need cut 3 re-assembled. COMMITTED d939d17 (10-22; not pushed). Excluded engine_v48dance/ (shadow symlink tree) and video *.bak in media/cutscenes/_work/v48. v4.7 review (10-21): intros plate, stops drift, hands Good, jacket Good (all = live; cards/boss unmarked = superseded by v4.8). New note: "just wondering if her choreography while they're playing could be better, like dance moves as good as the shots in rare earth techno remix" -> added to v48_walk: reusable Jade dance library + list of guitar-playing shots; wiring into act4/act3 files after the wave.

### v4.7 SENT — HANDOFF (written 2026-10-20 ~00:30) — READ THIS FIRST
**State: idle and safe.** No agents, renders or gens running. Jade went to sleep; she reviews in the morning and pastes "v4.7 review: ...".
Her notes (verbatim) + unit plan: docs/v47_brief.md. Unit checkpoints engine/checkpoints/v47_<unit>.md; clips engine/out/review/v47/<unit>/; backups engine/out/bak_v47/<unit>/.
- **Review page SENT:** https://claude.ai/artifact/EAKt8rYx4hDPcsZmUFCc4c (source docs/pages/v47_review/, republish with root "." from that dir; encode.sh <src> <name>, CRF env default 26).
- **Full cut:** engine/out/review/full_v4.7.mp4 (540p, exit 0, 6090 frames, 393 s; log full_v4.7.log). Checks full_v4.7_check/: 68 luma drops (same count as v4.6b) / 84 cuts, 70 on grid;
  only cut change 170.667 -> 171.833 = the act4 montage replays the 1:32 shot, which is now the pull-back. Spot frames OK: 84.2 (Jade has her head; the hands unit's batch glitch didn't recur), 87.5, 92.7, 131.2, 170.6-172.2.
- **Live switches in the cut (= "in show" on the page):** INTRO_V47 'plate' (act1/paint_run_ship.js:36) · CARDS_V47 {p03,p04,p06:'v47'} (paper_inserts.js:21; p03 = R18 warp, p04/p06 = +0) ·
  DROP_V47 'drift' (act3/drop_r5.js:50) · CARD05_V47 'b2fix_shift+0' (act3/card05.js:21) · JADE_SING_V47 '+3' (act4/paper.js:17) · BOSS_V47 'coverage_ui' (act4/main3d.js:62; coord changed from 'coverage' + spelling colour->color :639) ·
  HANDS_V47 'grip' (core/voxfig.js:780) · spread.js:88 LIVE = LIVES.v47 (outro jacket fix; v45r2 = fallback).
- **Applying her picks:** each pick maps to one switch value above (variant names on the page = switch suffixes; card variants per checkpoint, e.g. CARDS_V47.p04 = 'v47_<take>_shift+2'; JADE_SING_V47 '-4'..'+6' or null; "Keep v4.6" = null).
  Small swaps: do directly, re-stitch 540p (~6.5 min). Anything needing new gens: brief a fresh agent from the unit checkpoint.
- **Open / known soft spots** (tell her if she asks): 0:49 lean-in lands after the 2.1 s card (would need a longer card); 2:24 'expressive' alt loses the pencil + patch unfixed; card 05 alt a1 patch unfixed;
  boss: Eraser look-down at 141.8-142.2 is subtle, braid thin early in the Max shot, black crumbs not thinned, 'arena' variant built but unreviewed; drop 'punch' clip predates the hands fix;
  outro patch is a crisp disc (slightly cleaner than the drawing), end-page patch blank (19 px). Spend this round ~$16.2 (cards $13.58, trio $2.61); project ~$150 of $500.
- **Then:** apply picks -> stitch full_v4.7b 540p -> checks -> 1080p master (`--res 1920x1080 --mblur 8 --shutter 0.33`, ~23 min, ~420 MB; disk has ~2.7 GB free, so delete
  out/master/full_v4.6_1080p.mp4 first only with Jade's OK) -> refresh launch cuts/thumbnails (engine/checkpoints/launch.md; the 186-203 outro, 0:04 intro and boss changed).
- Disk ~2.7 GB free. engine/out/dev/tmp holds ~225 MB of stale Chrome profiles (safe to clear when nothing renders). media/cutscenes/_work/v47/ is 181 MB (mp4s, gitignored; prune with her OK).

Unit results (newest last):
- v47_intro DONE ($0; engine/checkpoints/v47_intro.md): paint_run_ship.js INTRO_V47 'plate' (live) | 'card' (HUD portraits) | null; clips engine/out/review/v47/v47_intro/. Coordinator looked at compare_v46_plate_card.jpg: both clean.
- v47_drop DONE ($0; engine/checkpoints/v47_drop.md): the 1:27 freeze was intentional (tau() pinned the clock in the stops 87.26-87.83 / 90.375-91.11); drop_r5.js:50 DROP_V47 'drift' (live) | 'punch' | null; 1:32 pull-back V47.pull :468. Coord asked for a polish pass on the dark FUNCTIONS slab back in the wide. Re-render drop clips once HANDS_V47 is on.
- v47_hands DONE ($0; engine/checkpoints/v47_hands.md): cause = core/voxfig.js playGuitar (picking fist half inside the body, elbow behind). Fix HANDS_V47 'grip' (voxfig.js:780; null = v4.6), also core/motion/figure.js (backup bak_v47/v47_hands/figure.js.v46), slab_insert.js strumPose, drop_r5.js maxPick/laser chord t1. Before/after crops engine/out/review/v47/v47_hands/crops/ (coord checked 158.9, 152.5: hands on neck/strings). WATCH in the full stitch: one batched still render lost Jade's head at 84.2 (order-dependent; alone it was fine).
- v47_boss Phase 1 DONE (docs/v47_boss_design.md, mocks engine/out/review/v47/v47_boss/design/sheet_before_after.jpg): every Eraser attack draws part of 画; Max's held note becomes the braid fed by the 5 bugs; ring hit at 132.603. Coord approved option A 'coverage' + a callout sub-variant 'coverage_ui'; Phase 2 building (BOSS_V47 in act4/main3d.js).
- v47_trio DONE ($2.61; engine/checkpoints/v47_trio.md): card05.js:21 CARD05_V47 'b2up_shift+0' (alt a1; null = v4.6), paper.js:17 JADE_SING_V47 '+3' (variants -4..+6 + loops for Jade's ear; v4.6 card also had a 25->30 fps judder, fixed). Coord sent it back to fix b2's gibberish sleeve patch (reuse v47_outro's method if any).
- v47_trio patch fix DONE ($0): card05.js:21 CARD05_V47 'b2fix_shift+0' (patch asset inputs/sleeve_patch_1420MHz.png from v47_outro, tool tools/cutscenes/pb_trio47_patch.py); coord checked patch_before_after_3x.jpg: reads 1420 MHz. For the page, re-render the c05 shift clips from the b2fix slots (old ones show the gibberish).
- v47_cards DONE ($13.58; engine/checkpoints/v47_cards.md): paper_inserts.js:17-28 CARDS_V47 {p03,p04,p06:'v47'} (null = v4.6 per card); clips engine/out/review/v47/v47_cards/ (old, new +0/+2/+4/+6, alt). 04's lean-in lands after the cut (card is 2.1 s). 06 = pencil kept (canon); more expressive alt p06_alt_r1cur1 loses the pencil. Patch fixed on 06 (pb_patchtrack47.py).
- v47_outro DONE ($0; engine/checkpoints/v47_outro.md): tracked paint-over on the 1080 frames (tools/cutscenes/pb_spread47_jacket.py): hem/cuffs/shoulder strips/pocket slashes white, snap epaulettes, round 1420 MHz patch (inputs/sleeve_patch_1420MHz.png) on the band; end page page11 fixed (pb_spread47_page11.py, originals page11*_v46.jpg). Set spreadR_v47, spread.js:88.
- v47_boss Phase 2 DONE ($0): main3d.js ~:62 BOSS_V47 'coverage' (live) | 'coverage_ui' (callouts) | 'arena' (unreviewed) | null; clips engine/out/review/v47/v47_boss/boss_{v46,coverage,coverage_ui}.mp4. Coord fixed callout spelling colour->color (main3d.js:639). Coord recommends coverage_ui to Jade.

### v4.6 (done; master + launch cuts made) (started 2026-10-19 ~13:20) — READ THIS FIRST
Jade's v4.5 picks: **docs/v46_brief.md**. All picks already live except the outro -> r2 (act5/spread.js:79 LIVE = LIVES.v45r2). full_v4.5_preMax.mp4 deleted (her OK).
- Build next (her pick): v46_outstrum = Charlie strums on the 2011 page at the end (~194-195.4), reusing v45_open's rig. Checkpoint engine/checkpoints/v46_outstrum.md.
- v46_outstrum DONE ($0.13; engine/checkpoints/v46_outstrum.md): act5/spread.js:104 END_STRUM_V46 'groove'|'strum'|null (own rig cut from the spread page; Veo->still crossfade moved to 193.55-194.0 when on). Clips engine/out/review/v46/v46_outstrum/.
- full_v4.6.mp4 540p rendered (exit 0, 340.7 s, 135 MB). SENT review page https://claude.ai/artifact/X8jk9qk6ZhjPHyVt5BNXNi (source docs/pages/v46_review/, root = that dir). Waiting on "v4.6 review: ...".
- Found: a black blob in the montage at 171.467-171.600 in every full stitch (v4.4-v4.6), absent in a section render from 165 -> state leak. Unit v46_blob investigating (engine/checkpoints/v46_blob.md).
- v46_blob DONE ($0; engine/checkpoints/v46_blob.md): cause = act5/drop2.js rebinding the shared GTAO pass (post.setScene) at init, so every Act III/IV 3D frame in a render reaching 173.02 (full stitches' worker 2 = 101.5-203) took AO from the Act V world. Fix drop2.js:83 (own AO pass, shared one restored) + :232 (swap in only around its own render). Backup engine/out/bak_v46/v46_blob/drop2.js.start. Expect AO changes across 101.5-173 in the next stitch (darker wedges gone, e.g. 155, 112, 172.2-172.7). Verified engine/out/review/v46/v46_blob/{fix_171-173.mp4,before_after_1715_155.jpg}. Re-stitch after v46_outro lands.
- Jade v4.6 pick: end strum = groove (already live). Next: v46_outro (r2 1080 upscale + lag) and v46_blob, then 1080p master + launch cuts + thumbnail.
- v46_outro r1 DONE ($3.64; engine/checkpoints/v46_outro.md): flux-video-upscale 2x precise (creativity 0) of hyb_br1 -> spreadR_v46r2 (v45r2 entry seq/tex, spread.js:75-77); lip lag measured <1 frame, rt.lag stays 0. Found the v45r2 hybrid cut beside Jade's shoulder (vertical line through hill tip / Max's shirt edge, ~186.8-188.6, x~1165). Coordinator OK'd the proper fix (re-cut on take B's shoulder outline + re-upscale ~$2.33, cap $10) -> in progress, new set spreadR_v46r2b.
- v46_outro r2 DONE (total $5.97): seam re-cut on take B's shoulder outline (tools/cutscenes/pb_spread46_hybrid.py -> media/act5/_work/v46/hyb_br1b.mp4), 2x upscale -> spreadR_v46r2b (v45r2 entry, spread.js:75-78; backup engine/out/bak_v46/v46_outro/spread.js.r2a; fallback spreadR_v45r2 kept). Coordinator checked ab_seamfix_187.10.jpg + seamfix_sway: clean. Lag 0. Superseded media/gen/v46_outro_up20_ab78fbca00.mp4 (23 MB) can go.
- full_v4.6b.mp4 540p DONE (checks engine/out/review/full_v4.6b_check/: 84 cuts / 34 luma drops; the AO fix also removed black patches at 114.5, 118.93 (was a scan 'cut') and 119.7 that were in v4.4/v4.5).
- 1080p MASTER DONE 16:53: engine/out/master/full_v4.6_1080p.mp4 (421 MB; decodes clean; luma = 540p + 1 borderline montage cut at 170.700 dY -35.2 from motion blur; spot frames OK incl. 171.53 no blob). v4.1 master full_v4_1080p.mp4 deleted (Jade OK). v4.2 master deleted later (Jade OK).
- v46_launch DONE ($0; engine/checkpoints/v46_launch.md, launch.md updated): engine/out/launch/ 3x 9:16 (+_clean) + thumbs A (now 183.733) / B / C + launch_sheet.jpg rebuilt with v4.6 code. Cut 2: new pan for the orbit walk (close-up trims Jade's outer arm + Max's headstock, faces in), slate moved to the ground y1680, 0.85 s fade -> Jade to judge. Old files in engine/out/bak_v46/launch_v41/ (247 MB; seg/*.mp4 166 MB deletable with her OK). Coordinator checked launch_sheet + cut-2 end strip: OK.
- Deleted with Jade's OK: v4.2 master, engine/out/bak_v46/launch_v41/seg/ (old scripts there were superseded copies; current ones in engine/out/launch/seg). Only master left: out/master/full_v4.6_1080p.mp4. WAITING on Jade: launch cut 2 look.
- (old plan) review page (v46) with the end strum variants + re-stitch full_v4.6 540p (coordinator renders in Bash; codex = file checks only).
- Before the 1080p master: upscale the r2 outro 1080 frames (lanczos from 720p now), measure the outro lag, then master + launch cuts + thumbnail.

### v4.5 (done; sent, picks in v46_brief) (started 2026-10-19 11:45) — READ THIS FIRST
Jade's v4.4 picks + notes and the unit plan: **docs/v45_brief.md**. Unit state: engine/checkpoints/v45_<unit>.md (max, open, laser, lvl, jam, scout).
- Applied 11:45: walk = orbit (act3/turn.js:115), outro = take B (act5/spread.js:71). Backups engine/out/bak_v45/. Card 03 R18, card 05 long +0, open-mouth face were already live.
- Wave 1 launched 11:47: v45_max (outro take B, Max likeness), v45_open (0:00 Charlie strums on the 2011 sketch), v45_laser (~1:30 Max's strum turns on the laser).
- 11:55 Jade added: Max's guitar powers the party cart ride (~160.8-168, act4/main3d.js) -> given to v45_jam (same file).
- Wave 2 (launched 11:50): v45_lvl (~1:15 Max's guitar levels up reality), v45_jam (~2:30 Charlie + Max play, Max's guitar brings light), v45_scout (read-only list of more Charlie/Max moments).
- 12:00 v45_scout DONE (engine/checkpoints/v45_scout.md, 8 ranked proposals). Routed: #3 prompt-box ENTER chord (46-52.6) -> v45_lvl; #5 cart both play + #2 lock-shot strum (138.6) -> v45_jam; NEW unit v45_accents builds #1 drop-2 slab strums (180/183, act3/slab_insert.js) + #6 recruit chord (121.3, act3/battle.js). Later: #4 outro sketch strum (after open+max, spread.js), #7 2D Charlie on the save screen (needs new art; ask Jade), #8 skipped.
- 12:15 v45_lvl DONE ($0; engine/checkpoints/v45_lvl.md): chorus.js:278 LVL_V45 'notes'|'bolt'|null, :283 ENTER_V45 'chord'|'hat'|null; clips engine/out/review/v45/v45_lvl/{lvl_*,enter_*}.mp4. Coord look: reads, sprites small (~45 px) so the strum is subtle; ENTER chord good.
- 12:20 v45_open DONE ($0.13; engine/checkpoints/v45_open.md): cold_open.js:35 STRUM_V45 'groove'|'strum'|null (2D puppet forearm, page01 untouched; arm01/hole01/strum01 in media/act5/tex/). Clips engine/out/review/v45/v45_open/ (closeup_L-v44_M-strum_R-groove is the A/B). Coord look: clean, stays a drawing.
- 12:25 v45_laser DONE ($0; engine/checkpoints/v45_laser.md): act3/drop_r5.js:61 LASER_V45 'wave'|'strum'|null; Max plugs in 89.69, power chord 89.933 -> beam 89.95 (unchanged); 'wave' adds a Max insert 89.284-90.105 and nudges the glamour wide (still-10 framing). Clips engine/out/review/v45/v45_laser/. Overlap fixed 12:35 (Jade hidden during the insert, drop_r5.js:149 inIns; backup drop_r5.js.wave1); insert stays 0.82 s (longer would cut Charlie's landing).
- 12:45 v45_jam DONE ($0; engine/checkpoints/v45_jam.md): act4/main3d.js:49 JAM_V45 'light'|'play'|null (149.79-154.26), :55 CART_V45 'power'|null (161.73-168.08, + hud2d.js:53-80 bar steps), :59 LOCK_V45 'strum'|null (138.595 bolt to the top 一). Clips engine/out/review/v45/v45_jam/{jam,cart,lock}_*.mp4. Coord look: jam reads well; lock bolt is bold.
- 13:05 v45_accents DONE ($0; engine/checkpoints/v45_accents.md): act3/slab_insert.js:33 SLAB_STRUM 'new'|'off' (180.233 / 183.300), act3/battle.js:59 RECRUIT_CHORD 'new'|'off' (121.433 chord, RECRUIT? sign 121.523, YES 121.745; sign = in-world UI in the flood window, Jade's call). Clips engine/out/review/v45/v45_accents/.
- Review page docs/pages/v45_review/ (encode.sh <src> <name>); all cards encoded except the outro (waiting on v45_max; /*OUTVERS*/ /*OUTNOTES*/ /*OUTPICKS*/ placeholders).
- 13:15 Jade: delegate mechanical render work to codex via tmux. Codex (tmux session vibesong-codex, log engine/out/review/v45/codex_stitch.log) is stitching full_v4.5 540p (pre-Max outro = take B) + checks per engine/out/review/v45/codex_stitch_task.md -> engine/out/review/full_v4.5_check/REPORT.md. Re-stitch (or re-run that task) once v45_max lands.
- 12:52 full_v4.5 540p rendered by the coordinator (codex sandbox can't render: no localhost listen/GPU; full-access codex is blocked by the auto-mode classifier, so render in Bash, give codex only file checks). engine/out/review/full_v4.5.mp4 = pre-Max (outro take B). Checks (codex, workspace-write) engine/out/review/full_v4.5_check/REPORT.md: 85 cuts / 34 luma drops like v4.4; +cut 89.300 (laser insert), 163.733 still a cut (lamp flare lowered its score); log warnings identical to v4.4.
- ~13:10 v45_max DONE ($4.43; engine/checkpoints/v45_max.md): hybrid = take B pixels for Jade/Charlie + Max from Seedance re-runs of a fixed first frame (tools/cutscenes/pb_spread45_hybrid.py); spread.js:78 LIVE = LIVES.v45r1 (alt v45r2; take B line commented at :77). Open: Jade's sleeve patch in take B is a rectangular label (not the round 1420 MHz patch), flagged to Jade. 1080 outro frames still not upscaled.
- SENT: review page https://claude.ai/artifact/XVVnCgrsuQCrnYynZx6Ygb (source docs/pages/v45_review/, republish with root = that dir; 26 clips). Pre-Max full cut kept as engine/out/review/full_v4.5_preMax.mp4; full_v4.5.mp4 re-rendered with v45r1 at 13:03 (exit 0, 6090 frames; outro checked at 188 s). full_v4.5_preMax.mp4 (135 MB) can be deleted with her OK. Waiting on her picks ("v4.5 review: ..."). Spend this round ~$4.6 (open $0.13 + max $4.43).
- Then: collect clips, review page docs/pages/v45_review/ (from v44_review), stitch full_v4.5 540p, checks vs full_v4.4_check, send. Outro 1080 upscale + lag still open before the master.

### v4.4 IN PROGRESS (started 2026-10-19 10:15) — READ THIS FIRST
Jade's v4.3 notes + unit plan: **docs/v44_brief.md**. Unit state: engine/checkpoints/v44_<unit>.md (open, paper, walk, spread).
- Applied: card 04 = +0 (paper_0048_v43_shift+0.mp4 -> paper_0048.mp4).
- Wave 1 launched 10:22: v44_open (0:06 grey hat + whole-video grey-hat sweep + 0:08 Jade save-screen sprite face), v44_paper (card 03 +6 with +0 on "because"; card 05 at 1:47 animated + held longer than the 3D shot).
- Wave 2 launched 10:28: v44_walk (restage 81.6-86.4 as an engaging walk), v44_spread (outro spread at the colored-pencil card bar).
- v44_open DONE 10:36 (engine/checkpoints/v44_open.md): 0:06 thrown hat tagged (paint_run_ship.js:66); sweep found 3D battle caps 113-118.4 washed out -> battle_fx.js:44 hero mat (outside listed ownership, 1 line, backed up); new save-screen sprite face (jade_face.py, variant A in show, B=smile). Clips engine/out/review/v44/v44_open/. Flagged not changed: 116.9-117.3 cap cream in the white bloom flash.
- v44_paper DONE 10:42 (engine/checkpoints/v44_paper.md): card 03 = R18 warp (+0 through "because" 20.13-21.15, flow ramp 20.40-21.00, then +6; alts _R15/_R24); card 05 = new Seedance take a1 at +0 (variants _v44_shift*), $3.62.
  Coordinator installed card-05 V2: show/main.js card05 t1 109.62, type.wutai t0 109.58; type/beats.js wutai strokes 舞 109.62-109.92 台 109.92-110.24 (lyrics_timed line 27 is a syllable early; stem 舞 = 109.62). Backups engine/out/bak_v44/{main.js.pre_coord_V2,beats.js.pre_coord}. Check clip engine/out/review/v44/coord/p05_V2_installed.mp4 (looks right).
- v44_walk SAFE 10:48 (engine/checkpoints/v44_walk.md): variants lead (installed) / orbit / side behind `const WALK_V44` at src/scenes/act3/turn.js:115 (null = v4.3); beat-locked footfalls via additive follow({beats}) in track.js. Clips engine/out/review/v44/v44_walk/. DONE: lead polished (wide V, Charlie -24 / Jade +2 / Max +24), canon passes; re-render one variant: `bash out/review/v44/v44_walk/render_variant.sh <v>` from engine/ (rewrites the flag; reset it after).
- 10:55 coordinator: card-05 shift variants DONE (+0 restored) (engine/out/review/v44/coord/p05_variants.sh swaps paper_0147.mp4; IF INTERRUPTED restore: `cp media/cutscenes/paper_0147/paper_0147_v44_shift+0.mp4 media/cutscenes/paper_0147/paper_0147.mp4`). Review page being built at docs/pages/v44_review/ (from v43_review). v44_spread still running (state in its checkpoint; 2 Seedance takes in flight at 10:51).
- 11:07 v44_spread agent STOPPED (weekly API limit, resets 21:00); coordinator finished it: see the 11:07 section of engine/checkpoints/v44_spread.md. Installed v44a1 + 'page' (spread.js `const LIVE = ...` line); variants rendering via coord/spread_variant.sh.
- **11:35 SENT to Jade:** review page https://claude.ai/artifact/62wkmo7X1ozr2rDeuW9XLs (source docs/pages/v44_review/, republish with root = that dir). Full cut engine/out/review/full_v4.4.mp4 (checks full_v4.4_check/: same 34 luma drops as v4.3; 85 cuts, only change 107.633 -> 109.633 = card 05). Waiting on her picks ("v4.4 review: ..."). Switches: sprite face (jade_face.py smile + build_save02.py), card 03 (tools/cutscenes/pb_warp03.py variants R15/R24 in media/cutscenes/paper_0020/), card 05 length (main.js card05 t1 109.03 short / 109.62 long) + timing (paper_0147_v44_shift*.mp4), walk (turn.js:115 WALK_V44), outro (spread.js:71 LIVE/CAMV). Outro: lag not measured, 1080 frames not upscaled (do before the master). Spend this round ~$9.9.
- 11:20 coord: spread.js rt takes no longer settle-fade into the still at 194.06 (it ghosted: poses differ); outro variants re-rendering, then full_v4.4 540p stitch -> engine/out/review/full_v4.4.mp4 (log full_v4.4.log). After: checks vs full_v4.3_check, encode out_* clips into docs/pages/v44_review/v/, publish page.
- **CHECKPOINT 10:55 (safe):** open, paper, walk DONE; spread at its safe point (no src edited, no gen in flight, $6.30; next = pick take, upscale, conform spreadR_v44, spread.js switch). Only thing running: coord/p05_variants.sh (see restore line above).
  If the session died: (1) restore paper_0147 +0 if the variants script was cut off; (2) brief a fresh spread agent from engine/checkpoints/v44_spread.md + docs/v44_brief.md; (3) finish docs/pages/v44_review/ (index.html has /*SPREAD*/ and /*SPREADPICK*/ placeholders; clips in v/, p05_{m2,p2,p4,p6} come from engine/out/review/v44/coord/p05_V2_shift*.mp4, encode crf 25 + aac + faststart); (4) stitch full_v4.4 540p (command below, ~5.5 min), check luma drops/cuts vs full_v4.3_check, publish the page (Artifact, new URL), send to Jade.
- Then: stitch full_v4.4 540p, checks, review page with switchable variants (template docs/pages/v43_review/), send to Jade.

### HANDOFF 2026-10-19 v4.3 — READ THIS FIRST (written 2026-10-19 ~02:15)
**State: idle and safe.** No agents or renders running. Nothing committed (renders are gitignored; src/asset changes are uncommitted in the working tree).

**What exists.** v4.3 fixes all seven of Jade's notes on v4.2 (her words, song time):
| note | fix | unit checkpoint (each has a "v4.3" section, file:line, backups) |
|---|---|---|
| 0:03 reverse the opening lines | 2011 page: "For every partial project in a drawer." on top (larger), "a song about product management (2011)" under it (layers slate01/ded01 rebuilt by assets/v4_stills/tools/passB_oc/build_pages.py) | passB_open_close.md |
| 0:07 it was called "The Product Manager song" | save-screen title "The Product Manager Song" (build_save02.py -> save02/bg.png; cast.js SAVE_MARQUEE). Stays up after the 2011->2026 roll, like the old title | passB_open_close.md |
| 0:22 card 03 dot wrong side + stiff body | new still 03 v3 (dot on HER LEFT), re-animated with Seedance 2.5 singer prompt; +6 frames | passB_paper.md |
| 0:49 card 04 stiff body + lips out of sync | re-animated the same way; +6 frames (same lead she picked on card 03) | passB_paper.md |
| 0:41/0:44 Charlie's hat turns grey | hat props (parachute/trampoline/boomerang/thrown hats/shield) were not exempt from the pre-flood graphite grade; tagged in kaizo.js, chorus.js, act3/world/props.js. 8 ranges fixed | v43_hat.md |
| 1:22 walk unnatural | act3.turn 81.6-86.4 now mocap figures (new follow()/land() in src/core/motion/track.js); a light JOG, since the world timing needs 2-4 m/s | v43_walk.md |
| 3:07 eyes demented, reshoot | new Veo take spreadR_v14 (eyes closed singing / looking at guitars, matched eyes); spread.js:110. Alt spreadR_v14b moves more (Charlie ghosts ~194.5) | passB_paper_spread.md |
- 540p cut: `engine/out/review/full_v4.3.mp4` (checks `full_v4.3_check/`: same 34 luma drops and same 85 cuts as v4.2).
- Review page SENT to Jade: https://claude.ai/artifact/R4PUJAnnAH4Lux6DdqMnFd (source docs/pages/v43_review/; republish with root = that dir; v4.2|v4.3 per note,
  card 03/04 timing variants -2..+8, outro v14 vs alt; she pastes "v4.3 review: ..." from Copy answers).
- Section clips per unit in `engine/out/review/v43/<unit>/`. Spend this round $15.14 (paper $7.14, spread $8.00); project ~$112 of $500.
- 1080p master of v4.2 exists and is verified (`engine/out/master/full_v4.2_1080p.mp4`); v4.3 has no master yet.

**Waiting on Jade (her picks on the page):**
1. Card 03 and card 04 timing. To switch: `cp media/cutscenes/paper_00XX/paper_00XX_v43_shift+K.mp4 media/cutscenes/paper_00XX/paper_00XX.mp4` (XX = 20 for card 03, 48 for card 04; engine re-decodes on mtime). "Keep old" = restore from engine/out/bak_v4b/paper/v43/.
2. Walk: jog OK, or restage as a real walk (slower camera + shorter path in act3/turn.js; the switches and causeway chunks are timed to ~100 u/s, see v43_walk.md).
3. Outro: v14 (in show), alt = change `spreadR_v14` -> `spreadR_v14b` at spread.js:110, or reshoot again (brief from passB_paper_spread.md v4.3 section; v14 is calmer, she called v12 bodies "frozen" before).
4. Opening + save title + hat: Good / Change.
5. Still open from the morning handoff below: five fresh-eyes calls (#2 #4 #6 #7 #10 in engine/checkpoints/fresh_eyes_v4.md), credits read time, flood-line gloss yes/no, thumbnail pick and the 9:16 cuts.

**Then:** apply her picks (small ones directly; anything bigger via a fresh agent briefed from the unit checkpoint), re-stitch v4.4 at 540p if anything changed,
run checks, send, then the 1080p master (~20 min) and refresh the launch cuts from it (engine/checkpoints/launch.md; the cut-1 opening, the hat colours and the
walk changed since the launch cuts were made, so all three 9:16 cuts and thumbnail A need a refresh).

**Commands** (from engine/, `export TMPDIR=$PWD/out/dev/tmp`, check `nvidia-smi` first): same as the morning block below
(540p stitch ~5.5 min with --workers 2; master adds `--res 1920x1080 --mblur 8 --shutter 0.33`). Clips for a page: cut from the full mp4s with ffmpeg crf 25 + aac
(.venv/lib/python3.12/site-packages/imageio_ffmpeg/binaries/ffmpeg-linux-x86_64-v7.0.2); an artifact publish takes <=64 MB and <=15 MB per file.

**Disk:** ~6.5 GB free (other projects fill the rest). Deleted with Jade's OK on 10-19: full_v1/v2/v3/v3.1 540p cuts and full_v3_1080p.mp4 (logs, sheets, check folders kept).
More candidates (ask first): out/master/full_v4_1080p.mp4 (v4.1, 425 MB, superseded by the verified v4.2 master), half2_v1-v3 + act5_v1-v3 + turn_v13 review mp4s (~470 MB),
out/cache/clips/*paper_00{20,48}* pre-v4.3 caches (~500 MB, rebuildable), engine/out/bak_v4b/paper/spreadR_v11_pre_lidfix_all (231 MB), engine/out/launch/seg/*.mp4 (166 MB, rebuildable).

**Gotchas new this round:** two agents edited src/scenes/act3/world/props.js (hat materials only) and act3/turn.js + core/motion/track.js (walk); keep both.
spread.js line numbers shifted by ~4 (pointer now :110). Posed heroes in act 1 (crate flip, parachute dangles) are now in canon colour, not graphite (intended).

### HANDOFF 2026-10-19 MORNING (history; superseded by the v4.3 handoff above) (written 2026-10-19 ~01:30)
**What exists now.** v4.2 is the current cut. It has every Jade note from the Pass B checkpoint plus the fresh-eyes fixes.
- 540p review: `engine/out/review/full_v4.2.mp4` (checks in `engine/out/review/full_v4.2_check/`: 34 luma drops, all on cuts; 71/85 cuts on grid;
  the subtitle band differs from v4.1 only at 123.37 and 154.5-155.8, as intended).
- **1080p master of v4.2 was STILL RENDERING at handoff** -> `engine/out/master/full_v4.2_1080p.mp4` (log `full_v4.2_1080p.log`, luma `full_v4.2_1080p_luma.txt`).
  FIRST THING: check that the log says "wrote ..." and that the luma scan lists the same 34 drop times as `engine/out/review/full_v4.2_check/luma_scan.txt`.
  If it's missing or broken, re-run the master command below (about 23 min on 2 workers).
- `engine/out/master/full_v4_1080p.mp4` is the v4.1 master (superseded once v4.2 is verified).
- Launch deliverables (made from the v4.1 master): `engine/out/launch/` = 3x 9:16 cuts (prompt 41.03-59.43, shatter 71.11-86.40, terraces 169.67-186.66; each
  also as `_clean` without the end slate) + thumbnails A/B/C (A = carved FUNCTIONS slab, recommended) + `launch_sheet.jpg`; method in `engine/checkpoints/launch.md`.
  **Refresh** the 3D parts of cuts 2 and 3 and thumbnail A from the v4.2 master (the 3D Jade patch changed), using the commands in launch.md.
- Nothing is running except possibly that master render. No agents are alive (all of the 10-18 agents are gone): brief fresh ones from
  `docs/v4_passB_brief.md` + the unit checkpoint `engine/checkpoints/passB_<unit>.md` (+ `fresh_eyes_v4.md` for review items).

**Jade's decisions on 10-18 (evening)** — all applied in v4.2:
- Forehead lift on paper stills 03/04/05: approved (`assets/v4_stills/0{3,4,5}_*_v2.png`; the cards were re-generated from them).
- Card 03 lip timing: she picked **+6 frames** by ear on https://claude.ai/artifact/JDU4XBQZGSPuUrodkGr1pw (variants kept as `media/cutscenes/paper_0020/paper_0020_shift+K.mp4`).
  She can't judge timing from stills: give her videos on a page.
- Act 1 bridge: relabelled "blossoms" (it is the held "blossoms"), drawn as graphite branches with pink blossoms; petals when chewed (color unit M3/M3b, kaizo.js/level.js).
- No subtitle needed for "because" on card 03 ("it's ok if not every word is displayed").
- FIXTURES/FUNCTIONS slab: carved on both drops (stage_3d M3).
- Outro moving spread (186.65-194.9): she liked the v11 brows but called out frozen bodies, then "cross-eyed" eyes and the pencils -> now `spreadR_v13c`
  (new Veo take with whole-body motion, catchlights centred, pencils pasted from Veo frame 14, hair outline rebuilt). Fallbacks v13b/v13/v12/v11 in media/act5/frames/.
- Fresh-eyes fixes (no Jade call needed, done): the dedication is written by the opening pencil 198.47-199.10 (readable 3.9 s); no ghost subtitle at 123.37;
  the chorus-2 line waits for "And" (155.8); hatch streaks/violet glow/red hinge dash at 91.4-94.2 fixed; the 3D Jade 1420 MHz patch turned 40 deg to face camera, ON the band.

**Waiting on Jade (ask her these, with the recommendations):**
1. Her notes on v4.2 (she was about to watch; she may have watched v4.1 or the v4.1 master instead).
2. Five fresh-eyes calls (`engine/checkpoints/fresh_eyes_v4.md`): #2 card 05 is a 12-frame flash at 107.233-107.600 (rec: hold it for 107.15-107.71; stage_3d + paper);
   #4 glosses and the Chinese subtitle line are 4-5 px on a phone (rec: >=34 px glosses with a backing, >=30 px Chinese line; type);
   #6 the rap/bug battle 112.3-116.9 is hard to read (rec: widen one shot to show a bug becoming a feature; stage_3d);
   #7 the opening page barely moves 0.6-2.9 (she approved that hold; rec: slow push-in; open_close);
   #10 3D Jade's skin under the sunset grade is much darker/oranger than paper Jade, most visible on the cut into card 06 at 143.4 (rec: lift the 3D skin; color).
3. Credits: to fit the dedication, the five credit blocks now ink in 201.0-202.0, so each is fully readable for only 1.0-1.6 s. Keep that, or add a short silent hold after the music?
4. Flood line (fixtures lay the base, functions add the color) has no translation anywhere (zero-UI flood). Offer: a code-comment line in the couplet's editor half 123.354-~124.1 (type). Yes/no.
5. Thumbnail pick (rec A) and her view of the 9:16 cuts (flag: cut 1's 2D section is rendered natively in portrait, so the sprites are small in a tall dark frame).
   Also nice-to-haves in fresh_eyes_v4.md.

**Then:** apply her answers per unit (fresh agents), re-stitch v4.3 at 540p, run the checks (below), send it, re-master at 1080p, refresh the launch cuts.

**Commands** (from `engine/`; always `export TMPDIR=$PWD/out/dev/tmp`; check `nvidia-smi` first):
- 540p stitch: `node render.js --show main --from 0 --to 203 --fps 30 --res 960x540 --fig native --figscale 1.3 --figres 2.5 --look k08b+cs --mp4 out/review/full_v4.N.mp4 --audio --workers 2` (~5.5 min)
- 1080p master: same with `--res 1920x1080 --mblur 8 --shutter 0.33 --mp4 out/master/full_v4.N_1080p.mp4` (~23 min, ~425 MB)
- Checks: `../.venv/bin/python tools/v4/lumascan.py X.mp4`, `tools/v4/cutgrid.py X.mp4`, `bash tools/v4/sheets.sh X.mp4 OUTDIR sheet`; compare drop times and cut times with the previous
  version's check folder (every drop must sit on a cut; 72.167 and 169.5 are known and fine; the 52.633 off-grid cut is pre-existing).
  Subtitle-band diff vs the previous cut: crop=760:96:100:440 at 540p, gray, frame by frame, flag runs where >3% of pixels differ by >40.
- Section render: `--from A --to B --workers 1` into `out/review/passB/<unit>/`.

**Gotchas:**
- Disk is at 99% (~8 GB free). This project uses only ~8 GB; other projects fill the rest. Safe deletion candidates (ask Jade first): out/review/full_v1..v3*.mp4,
  out/master/full_v3_1080p.mp4 (402 MB), out/master/full_v4_1080p.mp4 (once v4.2 is verified), engine/out/bak_v4b/paper/spreadR_v11_pre_lidfix_all (231 MB),
  engine/out/launch/seg/*.mp4 (166 MB, rebuildable).
- The orphan headless Chromes using CPU and GPU belong to ~/Documents/rewind-take-two (2+ days old). Not ours; leave them. The GPU is shared, so section renders use --workers 1.
- `engine/src/scenes/act5/spread.js` was touched by several units: line ~59 OUT (blossoms 191.22, thats 191.95, ded [198.471, 199.10], pen/sbs/cred), line 106 pointer `spreadR_v13c`,
  line ~206 subIds [49, 48]. Keep them when editing.
- `src/core/ui.js` subtitleFor now shows a bar from the first sung word minus 0.12 s and never brings a line back after a clear frame (type M4). act4/main3d.js still keys K.gang to 154.26.
- GTAO state leak: drop-2's slab showed a dark band after drop_r5 frames in the same process. Workaround: AO off in slab_insert.js. The root cause (post.js/GTAO) is untraced; watch other 3D shots.
- Portrait rendering gaps (paper/3D subtitles sized by height, 3D cameras keep vertical FOV, aerial video stretched): see launch.md.
- An invisible old `ded` text object in spread.js still has the old wording; it never shows.
- Spend: paper unit ~$25.53 of its $40 cap; project ~$97 of $500 (genlog is media/genlog.jsonl).

### Session log 2026-10-18 evening (history; superseded by the handoff above)
#### RESUMED 2026-10-18 ~18:35 (no reboot happened: uptime 36 d; smoke test passed, out/dev/smoke_{a,b}.png)
Two paper agents RUNNING in parallel: (1) Tasks A+B (forehead lift 03/04/05 + card-03 "because" fix, $14 cap) -> appends "## M3" to
engine/checkpoints/passB_paper.md, renders out/review/passB/paper/m3_{18-25,46-52,106-111}.mp4; (2) Task C (outro spread v11 brows, $8 cap)
-> engine/checkpoints/passB_paper_spread.md + m3_184-197_spread.mp4. If they are gone, check those checkpoints, then brief fresh agents.
The orphan headless Chromes belong to ~/Documents/rewind-take-two (not ours); leave them.
UPDATE ~20:00: paper A+B DONE (M3 in passB_paper.md; stills assets/v4_stills/0{3,4,5}_*_v2.png; spend ~$22.60/$40). Task C brows DONE ($0, spreadR_v11);
Jade liked the brows but the bodies are frozen -> spread agent making Veo v12 takes (whole-body motion, $5 cap) -> m3b_184-197_spread.mp4.
NEW type agent: subtitle word-timing audit vs the vocal stem (line 7 was a word early; 18.1-20.08 is "blossoms" held) -> passB_type.md "## M3".
~20:30: spread v12 DONE (whole-body motion, $2.40; spread.js:106 -> spreadR_v12; coordinator also fixed spread.js:59 OUT.blossoms 191.22 / thats 191.95
and :206 subIds [49,48]). Type M3 DONE (24 words re-timed, passB_type.md). full_v4 RENDERED: engine/out/review/full_v4.mp4 (540p, log full_v4.log),
checks in engine/out/review/full_v4_check/ (luma all on cuts; cuts 72/86 on grid; 52.633 off-grid pre-existing). Paper spend $25.00/$40; project ~$96/$500.
SENT TO JADE: checkpoint page https://claude.ai/artifact/QdL1G3kbRNs5axSsMezj3f (v2; source docs/pages/v4_checkpoint/, republish with root=that dir).
Her 6 calls: card-03 by ear; forehead lift; outro v12 (pencil wobble -> composite bun+pencils from still?); act-1 'because' bridge (leave/relabel);
caption 'because' on card 03 (type unit: subs [6,7] + act1 drops line 6 bar); FIXTURES slab 180.2 reads flat (carve it?). Then 1080p master etc.
JADE ANSWERED ~21:00: forehead APPROVED; caption 'because' = leave (not needed); bridge -> relabel 'blossoms' that LOOK like blossoms (color agent,
passB_color.md M3); slab -> carve it (stage_3d agent, passB_stage_3d.md M3); outro: 'why cross-eyed now?' + fix pencils (spread agent -> spreadR_v13,
m3d render); card 03 'mouth a little too early' -> paper agent renders p03_var/p03_shift+{0,1,2,3,4,6}.mp4; comparison page SENT: https://claude.ai/artifact/JDU4XBQZGSPuUrodkGr1pw (source docs/pages/p03_timing/); JADE PICKED +6 (swapped in, passB_paper.md M3c); drop-in clips media/cutscenes/paper_0020/paper_0020_shift+K.mp4.
DONE ~22:30: card 03 = +6 (all 1080p frames); blossoms bridge M3b APPROVED (graphite branches + pink blossoms); slab M3 APPROVED (both drops carved;
GTAO band leak after drop_r5 frames -> AO off in slab_insert; root cause in post.js/GTAO untraced, watch other 3D shots; check 92.0 magenta glow, 93.8 red dash).
Outro: v13 eyes approved; v13b pencil-paste polish IN PROGRESS (spread agent -> m3e render). After it: re-stitch full_v4.1.
~23:30: outro = spreadR_v13c (eyes centred, Veo-frame-14 pencils pasted, hair outline rebuilt; fallbacks v13b/v13/v12/v11).
full_v4.1 RENDERED: engine/out/review/full_v4.1.mp4 (checks out/review/full_v4.1_check/: luma all on cuts, cuts 71/85, changes_sheet.jpg). SENT to Jade in chat.
1080p MASTER DONE 23:03 (luma = v4.1, spot-check out/master/spotcheck_1to1.jpg): out/master/full_v4_1080p.mp4 (log full_v4_1080p.log; v3 master cmd with --look k08b+cs, --to 203). RUNNING (agents): thumbnail + 3x 9:16 -> engine/out/launch/ + checkpoints/launch.md; fresh-eyes review -> checkpoints/fresh_eyes_v4.md. Waiting on Jade notes on v4.1.
FRESH-EYES DONE (checkpoints/fresh_eyes_v4.md): fixing now (agents): #1 dedication readable >=2 s (open_close, spread.js OUT.ded), #3 streaks/red rect 91.4-94.2 + #5 verify 3D patch
(stage_3d M4), #8 ghost subtitle at 123.37 + #9 chorus-2 line early (type M4). ASKED JADE: #2 card05 12-frame flash (hold/cut), #4 gloss size, #6 rap readability,
#7 opening stillness push-in, #10 3D skin under sunset grade. After fixes: re-stitch v4.2 + re-master.
~01:00: fixes DONE: dedication (open_close M3: pencil writes it 198.47-199.10, credits 201.0-202.0 = shorter read, asked Jade), type M4 (core/ui.js subtitleFor:
first-word lead 0.12 + no return after clear frame), stage_3d M4 (hatch 0.2x after 91.335, violet glow, hinge beam graphite; patch turned 40deg in heroes.js:251-258).
Launch DONE: engine/out/launch/ (3x 9:16 + _clean, thumbs A/B/C, rec A; checkpoints/launch.md) - REFRESH cut 2/3 3D parts after re-master (patch change).
v4.2 DONE (out/review/full_v4.2.mp4; checks = v4.1; subtitle band diff only 123.37 + 154.5-155.8 as intended). v4.2 1080p MASTER RENDERING -> out/master/full_v4.2_1080p.mp4. Open asks to Jade: v4.1 notes, 5 review calls, credits hold, flood-line gloss (yes/no).

### HANDOFF 2026-10-18 ~19:00: Jade is restarting to install updates. READ THIS FIRST.
**Nothing is running:** no renders, and all agents are stopped. The orphan headless Chromes from days ago clear on reboot.
After the reboot, run the §0 smoke test, then continue below. Disk is at ~98% (19 GB free); TMPDIR=engine/out/dev/tmp always.
**Pass B status by unit** (brief docs/v4_passB_brief.md; every unit's file:line changes and backups are in engine/checkpoints/passB_<unit>.md):
| unit | state | output |
|---|---|---|
| open_close | DONE (M2 approved) | out/review/passB/open_close/m2/ (2011 page holds 0-2.9 s, CONTINUE 7.167, year roll, outro page 11 + stamp + dedication) |
| type | DONE (M2 approved) | out/review/passB/type/ (绽 / 舞台 / 答, couplet 123.354, code-comment glosses, chorus-1 cut snaps; type.yibi removed) |
| color | DONE (M2 + hooks) | out/review/passB/color/ (opt-in `--look k08b+cs`; warm plaster pre-flood; hooks H1-H13 applied by color + stage_3d) |
| stage_3d | DONE (M2 + hooks H9-H13) | out/review/passB/stage_3d/ (its M2 mp4s predate 3 cut snaps + the hooks; the stitch verifies them) |
| paper | **IN PROGRESS: see "RESUME HERE" in engine/checkpoints/passB_paper.md** | cards upscaled (M2 approved); 3 jobs left, below |
**Paper's remaining jobs (Jade's answers, 2026-10-18):** (1) forehead lift on cards 03/04/05 (same method as #06), then re-gen, upscale, re-measure;
keep paper_0147.mp4's name and time base (stage_3d plays it at t-107.15). (2) Card 03 is off by a WHOLE WORD: the audio starts on "because" and the
lips start on "my". Re-gen with the exact card-window audio and measure per word (because/my/imagination); Jade re-checks by ear via
media/cutscenes/paper_0020/preview_540p_with_song.mp4. (3) Regenerate the outro's moving spread layer (186.65-194.9, act5/spread.js) from the v11 spread,
so the brows match. Paper cap $40 (spent ~$16.25); project ~$87 of $500.
**Then:** stitch full_v4 at 540p: `node render.js --show main --from 0 --to 203 --fps 30 --res 960x540 --fig native --figscale 1.3 --figres 2.5 --look k08b+cs --mp4 out/review/full_v4.mp4 --audio --workers 2`
(check nvidia-smi first), run the whole v4_brief verification (luma, cut-vs-grid, UI budget, subtitles, canon crops) plus seams at every unit boundary,
then send Jade v4 (update the checkpoint page https://claude.ai/artifact/QdL1G3kbRNs5axSsMezj3f in place; its source is lost with the scratchpad,
so rebuild it). After her notes: the 1080p master (the v3 command without --r5, with `--look k08b+cs`, -> out/master/full_v4_1080p.mp4), then the
thumbnail + three 9:16 cuts + a fresh-eyes review against the bar table.
**Pass A STARTED 2026-10-18** (two agents in parallel): Tier 1 + full_v3.1 at 540p -> engine/checkpoints/v4_tier1.md;
Tier 2 stills + brows v11 -> engine/checkpoints/v4_art.md (output assets/sheets/v11/, assets/v4_stills/, engine/out/review/v4_stills/).
Checkpoint after both: send Jade v3.1 + stills sheet + brows sheet; no animation of the new art before she approves.
**Pass A DONE 2026-10-18 ~13:35.** v3.1 = engine/out/review/full_v3.1.mp4 (540p, 0-203.0; r5 now default; report engine/checkpoints/v4_tier1.md).
Stills engine/out/review/v4_stills/{stills_sheet,brows_v11_sheet}.jpg (report engine/checkpoints/v4_art.md; spend $5.24, project $70.25/$500).
Jade APPROVED Pass A (all 11 stills + brows v11; notes: dedication -> "For every partial project in a drawer." at BOTH ends; #06 forehead taller + more hair volume).
**Pass B STARTED 2026-10-18** per docs/v4_passB_brief.md: five units (open_close, paper, stage_3d, type, color) build to M1 (1080p stills
in engine/out/review/passB/<unit>/m1_sheet.jpg), coordinator reviews, then M2 540p sections; checkpoints engine/checkpoints/passB_<unit>.md.
If agents are gone: brief fresh ones from the passB brief + their unit checkpoint.
Pass B state (2026-10-18 ~17:40): color M1+M2 APPROVED (warm plaster pre-flood; out/review/passB/color/), hooks H1-H7 + H16 DONE (out/review/passB/color/hooks_sheet.jpg; owns act1/kaizo.js); H9-H13 -> stage_3d, H14 not needed, H15 -> type, after their M2. Color unit idle.
type M1+M2 APPROVED (out/review/passB/type/m2_*.mp4); snapping 57.433; re-check the 0-14 gloss after open_close. open_close M1+M2 APPROVED (out/review/passB/open_close/m2/); idle. paper M2 APPROVED; now re-gen 03/04/05 (forehead lift; 03 sync was a whole word off: 'because') + regen the outro Veo spread layer with v11 brows. stage_3d M2 + hooks DONE. The final stitch adds `+cs` to --look (k08b+cs).
**full_v3 master command (reconstructed + verified 2026-10-18, v4_tier1):** from engine/, `export TMPDIR=$PWD/out/dev/tmp`, then
`node render.js --show main --from 0 --to 207.2 --fps 30 --res 1920x1080 --r5 --fig native --figscale 1.3 --figres 2.5 --look k08b --mblur 8 --shutter 0.33 --mp4 out/master/full_v3_1080p.mp4 --audio --workers 2`
(2 workers from the log: w1 starts at 103.6; 6216 frames, 1208 s). Verified by 1080p stills with the same setup range as each worker: 34-43 dB vs the
master (shutter 0.5 gives 29 dB, no mblur 24 dB at the same frame). **Since the r5 flip (v4) `--r5` is the default and a no-op; `--r5 0` opts out.**
v4 command = the same without `--r5`. Determinism caveat: Math.random is one seeded global stream consumed during scene setup, so a frame depends on
WHICH scenes the range sets up (a 5 s mp4 slice differs from the master at 23-35 dB; stills/slices whose range spans the same scenes match). Compare
renders only at equal setup ranges (details: engine/checkpoints/v4_tier1.md).
**Tier 1 DONE 2026-10-18 (13:30):** engine/out/review/full_v3.1.mp4 (540p, 0-203.0, audio; checks in engine/out/review/full_v3.1_check/,
report engine/checkpoints/v4_tier1.md). r5 is the default (`--r5 0` opts out). v3.1 command: `node render.js --show main --from 0 --to 203.0
--fps 30 --res 960x540 --fig native --figscale 1.3 --figres 2.5 --look k08b --mp4 out/review/full_v3.1.mp4 --audio --workers 2`. Picture now ends at 203.0.


## ROUND 5 (2026-10-17, Fable 5.1): legibility + stakes pass on half 2. STARTED ~10:30
**Jade's words:** "you have artistic freedom to change anything you want in the second half"; "build your vision".
**Read in order:** docs/game_design_half2_r5.md (the design, DECIDED), docs/round5_build_brief.md (unit rules + interfaces), the last
section of docs/decisions.md, then each unit's checkpoint in engine/checkpoints/{talos_r5,battle_r5,act4_r5,look_r5}.md.
**Units (all behind `--r5`; defaults byte-identical until flipped):** talos_r5 (86.385-107.13), battle_r5 (107.15-123.354 + battle_ui.js
incl. the final-boss window), act4_r5 (123.354-173.02), look_r5 (LOOK_R5 preset + per-shot API + column thinning). Each stops at
M1 (1080p signature stills vs keyframes, engine/out/review/<unit>/m1_sheet.jpg) for coordinator notes, then M2 (540p section mp4).
**Then:** stitch half2_v4 with `--r5`, check seams at 107.15 and 123.354, canon audit, send Jade the 12 signature stills first, then the mp4.
**ROUND 5 STATE 15:40 CDT: half2_v4 SENT TO JADE.** engine/out/review/half2_v4.mp4 (540p, 86.385-207.2, --r5; file time + 86.385 = song time),
signature stills engine/out/review/half2_v4_sig/ (13 x 1080p + signature_sheet.jpg). Seams 107.15 (hidden by the swirl) / 123.354 / 173.02 checked clean.
All four units DONE (checkpoints talos_r5 / battle_r5 / act4_r5 / look_r5). Defaults without --r5 still byte-identical.
**Waiting on Jade:** notes on v4; `> you` vs `> draw it again` / `> an eraser`; paper-clip lip sync ~0.4 s late on the first word (paper.js CLIPS lag, her pick B).
**Then:** apply notes per unit (brief fresh agents from docs/round5_build_brief.md + the unit checkpoint); flip r5 to default (render.js always ?r5=1 or R5() true;
remove talos's dev hook fetch out/dev/r5cam.json in drop_r5.js; back up first); 1080p master `--mblur 8 --shutter 0.33` (~17 min on 1 worker per look_r5).

**Gotchas:** another project's render is on the GPU (use --workers 1); disk 27 GB free; TMPDIR=engine/out/dev/tmp; backups in
engine/out/bak_r5/<unit>/. If agents are gone, brief fresh ones from the unit checkpoint + the two round-5 docs.


## HANDOFF 2026-10-17 (Jade paused to install updates; read this first)
**State: idle and safe.** No agents, renders, crons or edits in flight. All src edits are complete and pass `node --check`.
Leftover orphan headless Chrome from an old crashed render (~2 days old, parent = systemd) is harmless; a reboot clears it.
Disk: ~27 GB free on / (97% full): keep review output small, TMPDIR=engine/out/dev/tmp always.

**What Jade has:** engine/out/review/half2_v3.mp4 (540p, whole half 2, 86.385-207.2), sent 10-16 ~16:20. It fixes her 3 v2 notes
(sleeve patch on the orange band; beam/prop collisions 458 -> 0; foot support 141 -> 0, all cross ON the Room B bridge).

**Done since v3 (10-17), NOT yet in any mp4:** her end-card notes, in engine/src/scenes/act5/spread.js (backup out/bak_r4/captions/):
- 1:47 of the v3 file (= song 193.4): "Charlie wrote this about product management in 2011." / "We shipped The Vibe Coding Song in 2026."
- 1:54 (= song 200.75+): subtitle under the pencil 一笔一画 = "The Vibe Coding Song" (was "stroke by stroke").
- Stills: engine/out/review/act5/captions/{before,after}_{193.4,201.8}.png. Logged in docs/decisions.md; title rule in project memory.
- NB timestamps Jade gives on half2 files are FILE time: song time = file time + 86.385.

**Waiting on Jade:**
1. Her remaining notes on half2_v3 (so far only the end-card captions).
2. 4 open items on docs/pages/decisions.html: f-model-r6, f-talos-level, f-turn, f-headphones (details in the ROUND 4 block).
3. Whether to also change "stroke by stroke" in the act-1 cold-open gloss / lyric subtitles (I left them: they translate, they don't title).

**Next work, in order, once she replies:**
1. Apply her v3 notes (sort by owner; each unit's checkpoint is in engine/checkpoints/; the old agents are gone, so brief fresh agents
   from docs/round4_build_brief.md + the unit checkpoint, and review their sheets before showing Jade).
2. Re-stage with the new motion (src/core/motion, API in checkpoints/motion_r2.md): battle 107-123, Act IV 123.354-173.02, Act V 173.02-207.2;
   add lipSync on the singing beats. Fix the 124.6 dusk foreground (world_look). Small: Jade's 3rd-hey hop lands 0.09 s late; Room A hat
   shot heroes small.
3. If f-turn = native: re-render the turn 77.76-86.4 with native heroes and check seams. If f-headphones = everywhere: sprite mock first.
4. Render half2_v4 (command below, -> out/review/half2_v4.mp4), check sheets, send. Then the 1080p master with `--mblur 8 --shutter 0.33`.

**Commands (from engine/):**
- `export TMPDIR=$PWD/out/dev/tmp`
- half 2 review: `node render.js --show main --from 86.385 --to 207.2 --fps 30 --res 960x540 --fig native --figscale 1.3 --figres 2.5 --look k08b --mp4 out/review/half2_v4.mp4 --audio --workers 3` (~3 min; first make sure out/dev/talos_dump.json does NOT exist)
- stills: `node render.js --show main --stills 193.4:a.png,201.8:b.png --res 1920x1080 --fig native --figscale 1.3 --figres 2.5 --look k08b`
- decisions page: edit docs/decisions_open.json, then `python3 tools/build_decisions_page.py`
- to resume: `cd ~/Documents/vibesong && claude --resume` (or `claude --continue`), then say "read docs/RESUME.md and continue".


## ROUND 4 (2026-10-16): half-2 cinematic pass. CHECKPOINT ~16:05 CDT
**Read in order:** this block, docs/round4_build_brief.md (shared rules for units), docs/half2_cinematic_pass.md (plan + Status amendments),
the last two sections of docs/decisions.md (Jade's answers ~11:00; her notes on half2_v2 ~15:15), memory jade-character-rules.md (canon changed today).

**Where we are.** Jade approved the plan; all units built behind flags (default renders byte-identical). half2_v2 (engine/out/review/half2_v2.mp4,
540p, rendered with `--fig native --figscale 1.3 --figres 2.5 --look k08b`, sheets half2_v2_sheet_0-3.jpg) was sent to Jade ~15:00.
Her notes on it (all three being fixed): (1) sleeve patch must sit ON the orange band -> DONE models r6d/r6e (+ black crop top with bare
midriff per inputs/jade_anime.png; RARE EARTH narrowed to stay on the flat back); (2) a laser cut through a solid; (3) players walked through
the tripod -> talos_r4 M5 added a per-frame beam/prop collision check (458 -> 0 failures). Coordinator then found heroes crossing Room B's
gap in mid-air beside the bridge -> talos_r4 M6 DONE (support + beam + prop checks all 0). half2_v3 SENT TO JADE ~16:20 (engine/out/review/half2_v3.mp4), waiting on her notes; next = step 2 below.
10-17: end-card captions fixed per Jade (spread.js: product-management caption, "We shipped The Vibe Coding Song in 2026.", title subtitle "The Vibe Coding Song"); next half-2 render picks it up.

**Units (all checkpoints in engine/checkpoints/; agents are resumable only in this session, otherwise brief fresh from the checkpoint):**
| Unit | State | Checkpoint | Key outputs |
|---|---|---|---|
| models_r6 | DONE (r6e approved) | models_r6.md | out/review/models/r6/canon_r6e.jpg; rig:true default on --figres 2.5 (opt-out --figrig 0) |
| motion_r2 | DONE (r2c approved) | motion_r2.md | src/core/motion/*; API + snippets in checkpoint; drift_check.mjs (0 drift) |
| world_look | DONE (M3 approved) | world_look.md | --look k08b; leftover: 124.6 dusk foreground muddy |
| flood_k09 | DONE (m6b approved) | flood_k09.md | k09 wave on --look k08b; out/review/flood_k09/flood_k09_m6b_* |
| talos_r4 | DONE (M6 approved) | talos_r4.md | drop.js/verse2.js/talos_plan.js; old staging in drop_v2/verse2_v2 (?pb=v2) |

**Next steps, in order:**
1. Review talos_m6 (support/beam/prop counts 0; watch the Room B crossing ON the bridge at ~105.7-107.15). Then re-render half2_v3 with
   the same command as v2 (from engine/, TMPDIR=$PWD/out/dev/tmp; `node render.js --show main --from 86.385 --to 207.2 --fps 30 --res 960x540
   --fig native --figscale 1.3 --figres 2.5 --look k08b --mp4 out/review/half2_v3.mp4 --audio --workers 3`, ~3 min), check sheets, send to Jade.
2. Not yet re-staged with the new motion (told Jade): battle 107-123 (stage dressing, bugs walk, hit-stop), Act IV (paper ground in the erased
   world, Eraser face, all nine in one wide, cart wheels), Act V; lip sync on singing beats (lipSync API exists, no scene calls it yet).
3. Then the 1080p master with `--mblur 8 --shutter 0.33`.
**Open on Jade's page (docs/pages/decisions.html, 4 items):** f-model-r6 (her model incl. latest sheet), f-talos-level (level svg, Room B re-laid
like k08b), f-turn (the 1:17.8-1:26.4 turn still uses carve heroes -> visible model switch at 86.4; rec: native there too), f-headphones (half-1
sprites too? rec yes with a mock first). Edit docs/decisions_open.json then `python3 tools/build_decisions_page.py`.
**Gotchas:** TMPDIR=engine/out/dev/tmp always (/tmp full); disk ~29 GB free; account session limits can kill agents mid-edit (check files with
node --check + A/B before continuing); the "一笔一画 Half Two" claude.ai artifact no longer exists (source docs/pages/half2_design.html).
Spend this round: $0 (code only).

## HANDOFF FOR THE NEXT INSTANCE: read this block first

**Situation.** Round 3 (second half, 86.385–207.2) finished overnight while Jade slept. Before she went to sleep she said: "make the open decisions
yourself, I trust your judgement." Every unit stopped at a state I approved, and each one has a current checkpoint. **Nothing is running:**
no agents, renders or cron jobs (the CronCreate checkpoints were session-only and are gone). Jade has NOT watched anything from
round 3 yet. Her last words were "good night... you're doing great work." Her next message will most likely be notes on the cuts.

**Your first reply to Jade:** point her to `engine/out/review/half2_v1.mp4` (the whole second half in one file), then go through the
5 "Needs you" items in the Morning summary below. When she sends notes, sort them by owner (table below), brief a fresh agent
from that unit's checkpoint (the agents from last night are gone), and review its sheets/keys before you show her anything.
Log each decision in docs/decisions.md.

**Order of truth when docs disagree:** Jade's own words, then memory (jade-character-rules.md), then docs/decisions.md, then
docs/game_design_acts3-5.md (status DECIDED), then this file. Sections 2–3 further down were written before round 3 and have been
overtaken (see the notes on them).

**Owners and checkpoints (engine/checkpoints/):**
| Range / thing | Files owned | Checkpoint | Approved cut |
|---|---|---|---|
| Pre-battle 86.385–107.15 | act3 drop.js, verse2.js, prebattle_props.js | prebattle.md | out/review/prebattle/prebattle_v2.mp4 |
| Bug battle 107.15–123.354 | act3 battle.js, battle_cast.js, battle_fx.js (stage.js/rap.js are thin entries) | battle_scene.md | out/review/battle/battle_v4.mp4 (v3 is the fallback) |
| Battle UI overlay | src/show/battle_ui.js | battle_ui.md | out/review/battle_ui/ |
| Act IV 123.354–173.02 (M3 Eraser rule, M1 boss recruit, M2 rebuild/cart/speedrun/bar) | act4/*, BAR2 in build_bar.js (additive; Act II's bar untouched) | act4_ship.md | out/review/act4/act4_m3, _m1, _m2 .mp4 |
| Act V + outro 173.02–207.2 | act5/* (hud5.js, route5.js, doodles.js) | act5_ship.md | out/review/act5/act5_v7.mp4 |
| Native hero models | src/core/heromodels/ (sdf.js, heroes.js), FIGURE_SRC in src/core/voxfig.js | models.md | out/review/models/*_r5 / _r4 / _r3 |
| Bugs + Eraser creatures | src/core/creatures/ | creatures.md | out/review/creatures/*_r2.jpg |
| Half 1 (0–86.4), approved by Jade | act1, act2, turn | act1_ship.md, act2_ship.md, act3_turn_ship.md | out/review/half1_v5.mp4 |

**What would change with her answers (plans are ready, nothing has been built):**
- *Likeness notes on the native Jade (r5):* go to models (heromodels/heroes.js, Jade's head). After that, re-render the cuts that show her face
  (start with battle_v4 and act4_m1, then re-stitch half2_v1). Do not iterate on likeness without her notes.
- *"Native heroes everywhere"* (flip FIGURE_SRC to 'native'): this touches every 3D act, including the approved half-1 turn (77.76–86.4)
  and density's world. Check the turn's 2D→3D landing and the 41/77 seams, and scale-check the shots that were framed for carve heights
  (carve ≈52 units tall, native ×1.3 ≈69). Render half1's 3D tail plus half2 again and check the seams frame by frame. Back up src first.
- *Headphones* (two approved paper assets show them: the bridge singing clip at 125.77, which also appears in the 168–172 montage, and the
  outro spread's right page): (a) an image-edit pass (~$0.10–0.50, can shift likeness), (b) a re-take, or (c) keep them as part of the
  paper look. This is an art-dept request (engine/ART_REQUESTS.md). Show her a still before swapping any clip.
- *Skid-Eraser eyes (Act I ~34.3):* an art request to match them to the heavy-lidded chase Eraser (~$0.10–0.30). It touches approved half 1,
  so re-render act1 around 33–36 and diff against half1_v5.
- */tmp cleanup:* only with her explicit OK. It is the rewind-take-two project's scratch (/tmp/claude-1000/-home-jade-Documents-rewind-take-two),
  not ours.

**Environment gotchas (learned the hard way last night):**
- **/tmp is a 16 GB tmpfs and 98% full.** Prefix every render with `TMPDIR=$PWD/out/dev/tmp` (from engine/). Without it, Chrome and ffmpeg
  fail in confusing ways.
- **Root disk is 97% full (31 GB free).** half2_v1.mp4 alone is 115 MB, and the frame caches are large. Ask Jade before deleting old review
  versions (the candidates are in section 6).
- **Edit shared files atomically:** copy the file, edit the copy, run `node --check`, then `mv` it over the original. Twice last night a
  half-written heroes.js/voxfig.js made renders come out silently wrong or fail.
- **Don't run one `--stills` call across both Act IV and Act V:** it can lose the GPU context. Render each act separately.
- **Act IV renders at fov 45 on purpose** (main3d.js lookFrom doesn't update the projection; the battle hand-over matches it). Don't "fix" it
  unless you plan to re-frame all of Act IV.
- **Review renders of the second half use** `--fig native --figscale 1.3`. Without them you get the carve heroes and different framing.
- `ffmpeg -ss` can land one frame late. Compare by frame index or with direct stills.
- If the machine was rebooted or updated, run the smoke test in §0 before anything else.

**Re-render commands (from engine/):**
```bash
export TMPDIR=$PWD/out/dev/tmp
# whole second half (~3,624 frames)
node render.js --show main --from 86.385 --to 207.2 --fps 30 --res 960x540 --fig native --figscale 1.3 \
  --mp4 out/review/half2_v2.mp4 --audio --workers 3
# one section, e.g. the battle
node render.js --show main --from 105 --to 126 --fps 30 --res 960x540 --fig native --figscale 1.3 \
  --mp4 out/review/battle/battle_v5.mp4 --audio --workers 3
```
(Check `engine/out/review/half2_v1.log` for the exact flags used last night if anything differs.)

**Budget:** $500 overall cap. Overnight spend was $2.15 of a $15 overnight cap (mocks only; all builds were code-only). Round 2 art spent $4.31.
Every paid-gen step needs its own cap, and its spend goes in that unit's checkpoint.

**Sharing:** the design page for Charlie and Max (https://claude.ai/artifact/8mZdwYEJGbSqq8EBsQxA1U) no longer exists as of 2026-10-16 ~14:00 (deleted or unshared). The source is still docs/pages/half2_design.html (v2); republish only if Jade asks.
It is private. Only Jade can share it. If cuts change, update that page in place (same file path, same URL), don't create a new one.

**Transcripts for exact details:** round 3 is `~/.claude/projects/-home-jade-Documents-vibesong/403d79b5-caea-45a3-8d32-3d77a3ecf8ab.jsonl`,
round 2 is `76555f03-a4c7-4120-a7f3-503912b5cb7c.jsonl`. Backup of this file before this edit: engine/out/dev/RESUME_bak_2026-10-16.md.

---


Sections 0–7 below: written 2026-10-15 at the end of round 2 ("start shipping"), before Jade restarted the machine to install updates.
Read this file first, then whatever it points to. Nothing is running: no agents, no renders.

## 0. First thing: smoke-test the render pipeline (the updates may have changed it)

The renderer depends on system pieces that an update can move:
- Chrome: `/usr/bin/google-chrome` (153.0.8010.36 on 10-15), driven by `puppeteer-core` 23 (override with `CHROME=`).
- NVIDIA driver 550.163.01 on the RTX 3090; Chrome renders through ANGLE/Vulkan (`--gpu vulkan`, the default).
- ffmpeg is NOT on PATH: render.js finds it through a Python venv's `imageio_ffmpeg` (override with `FFMPEG=`).
- Node v22.23.2.

```bash
cd /home/jade/Documents/vibesong/engine
nvidia-smi --query-gpu=name,driver_version --format=csv,noheader
google-chrome --version
node render.js --show main --res 960x540 --stills 23.8:out/dev/smoke_a.png,104.6:out/dev/smoke_b.png
```
Look at both stills. 23.8 is the 8-bit Act I and 104.6 is the 3D world with the sculpted heroes. If they look like
`out/review/act1_v5_keys/` and `out/review/density/p2c/`, the pipeline is fine. If the frames come out black, slow
(much more than ~0.25 s/frame at 1080p) or fail to launch, the GPU path broke: try `--gpu gl`, check the driver, and
use `--gpu swiftshader` only as a last resort (very slow). Speed numbers are at the bottom of engine/README.md.
**Disk is 97% full (31 GB free on 10-16).** Delete old review versions before any big render (see section 6).

## 1. Where we are

**Update (10-15 late): second-half game design drafted, awaiting Jade:** docs/game_design_acts3-5.md (pacifist JRPG:
bug battle = turn-based with dual/triple techs, bugs recruited as features; Eraser rule fixed (erases graphite only,
color floats); final boss recruited via `> an eraser`; second LV2->LV3 bar; 3D-native heroes ~96 voxels tall recommended,
which answers §2.1 if she approves). Don't build until she answers its "For Jade to decide" list.
### Morning summary for Jade (written 04:05, updated 04:40, 10-16)
**Ready to watch: START HERE → `engine/out/review/half2_v1.mp4`** (the whole second half, 1:26-3:27, one file, 3,624 frames checked,
seams verified; sheet `engine/out/review/half2_v1_sheet.jpg`). Per-section cuts below (960x540 with audio; native 3D heroes, which you haven't approved yet, so they're only in these review cuts):
- 1:26-1:47 before the battle: `engine/out/review/prebattle/prebattle_v2.mp4`. Your slashes make the slabs, Charlie tags the order, Max's beam
  links them into a bridge; the room-1 moves in 3D; Max tests the stone "e"; the first bug sightings.
- 1:47-2:03 THE BUG BATTLE: `engine/out/review/battle/battle_v4.mp4`. Encounter, 5 turns with dual/triple techs, Victory flood, the recruit.
- 2:01-2:23 the Eraser rubs out the graphite, color floats, the lock: `engine/out/review/act4/act4_m3.mp4`.
- 2:19-2:36 the Eraser joins: `engine/out/review/act4/act4_m1.mp4`. `> an eraser`, glider lift, gray → pink, cap, party 8 → 9.
- 2:27-2:55 the rebuild, all nine, the party cart, 出发, the speedrun and 99% → 100%: `engine/out/review/act4/act4_m2.mp4`.
- 2:52-3:27 drop 2 + outro: `engine/out/review/act5/act5_v7.mp4`. "100% · LOADING…" in the silence, the bar shatters, "✓ LEVEL LOADED",
  a world-map route with flags and nine party dots on the photoreal 一, lamp + pink-Eraser doodles in the sketchbook margins.
- Hero models: `engine/out/review/models/` (face_jade_r5.jpg, turnarounds_r3.jpg, inscene_r4.jpg, caps_inhand_3x.jpg).
- Bugs/Eraser: `engine/out/review/creatures/` (upright_sheet_r2.jpg, features_sheet_r2.jpg, eraser_sheet.jpg).
- Page for Charlie/Max (share it from its menu): https://claude.ai/artifact/8mZdwYEJGbSqq8EBsQxA1U
**Still in progress:** nothing. Every team stopped at an approved state with a current checkpoint.
**Needs you:**
1. Your face on the new 3D model (face_jade_r5.jpg and the cuts). Likeness is your call; I stopped iterating at r5.
2. OK to make the native 3D heroes the default for the whole video? (Today they're used only in review cuts.)
3. Headphones still appear in two approved paper assets: the bridge singing clip (2:05) and the outro sketchbook's right page
   (you, now); the PAPER clip also appears in the 168-172 speedrun montage. OK to try edit passes (small cost, could shift likeness), re-take them, or decide headphones are part of the paper look?
4. ~~Skid-Eraser eyes~~ DONE 10-16 (heavy lids, $0 pixel edit; clip engine/out/review/act1_eraser_eyes_v1.mp4; half1 needs a re-render to pick it up).
5. /tmp: Jade OK'd cleanup 10-16. ~1.3 GB of idle rewind-take-two folders qualify (see decisions.md 10-16); the rm was blocked by the permission check, so it's pending her running it. The 3 big folders belong to open sessions: leave them.
Spend overnight: $2.15 of the $15 cap (mocks only). Pre-battle v2 re-rendered with the fixed pencil caps at 04:02.

**Overnight 10-15 -> 10-16 (Jade asleep; she said "make the open decisions yourself, I trust your judgement"):**
All decisions + gate verdicts are logged in docs/decisions.md (2026-10-15 late + "(overnight)" lines). Overnight spend cap $15.
Spend: $2.15 so far (mocks only; all builds are code-only).

| Unit | State | Gate verdict | Next | Checkpoint |
|---|---|---|---|---|
| m3 mock fix | DONE | passed (pants/straps/bands/patch/Charlie cap OK at 3x); page republished v2 | none | engine/out/mocks/half2/spend.txt |
| BATTLE UI (src/show/battle_ui.js) | DONE | PASSED (out/review/battle_ui/) | none; the battle team may make the one-line tag-overlap fix | checkpoints/battle_ui.md |
| CREATURES (src/core/creatures/) | DONE (r2) | r1 + r2 PASSED (out/review/creatures/, *_r2) | none; the battle team flips STANCE to upright | checkpoints/creatures.md |
| MODELS (FIGURE_SRC switch, default 'carve'; render.js --fig native --figscale 1.3) | pencil-cap fix RUNNING | r1 no; r2 provisional; r3 bodies PASS; r4 accepted; r5 = morning candidate | r4: Jade face toward k09, hair grooves not speckles, Max hair, Charlie cap -> _r4 face sheets | checkpoints/models.md |
| BATTLE SCENE (act3/battle.js, battle_cast.js, battle_fx.js; stage.js/rap.js are thin entries) | DONE (v4 approved) | v4 APPROVED = morning cut: out/review/battle/battle_v4.mp4 (v3 fallback) | v4: widen the 107.7 master, Charlie unobstructed at 121.5, re-render with the r4 heads (if r4 is >60 min late, render with r3 heads) -> battle_v4.mp4 | checkpoints/battle_scene.md |
| PRE-BATTLE (act3 drop.js/verse2.js, 86.385-107.15) | DONE (v2 approved) | v2 APPROVED = morning cut: out/review/prebattle/prebattle_v2.mp4 | none tonight | checkpoints/prebattle.md |
| ACT IV (act4/*, build_bar.js LV2->LV3) | M2 RUNNING | M1 APPROVED (out/review/act4/act4_m1.mp4) | M1 -> stop for review; then M2 rebuild/gang/cart/speedrun/bar, M3 Eraser rule fix (color shells) | checkpoints/act4_ship.md |
| ACT V (act5/*: toast, bar LOADING/shatter, world-map route + 9 dots, outro doodles) | v7 RUNNING | - | -> out/review/act5/act5_v7.mp4 | checkpoints/act5_ship.md |

Next actions (coordinator, as of 01:24): (1) when models writes "pencil caps fixed": check the 3x stills, then have the battle
and prebattle teams re-render their approved cuts (mp4 + stills only, no other changes); (2) review Act IV M2 -> then M3 (Eraser rule
shells) if time allows; (3) review Act V v7; (4) by 3:47 write the "Morning summary for Jade" at the top of this section.
Morning cuts so far: out/review/prebattle/prebattle_v2.mp4 (86.4-107.15), out/review/battle/battle_v4.mp4 (107.15-123.35),
out/review/act4/act4_m1.mp4 (141-156). Models: out/review/models/face_jade_r5.jpg + *_r3/_r4 sheets (default still 'carve').
Deferred to Jade (touch approved art or likeness): headphone removal on the bridge clip, skid-Eraser eyes. Act IV renders at fov 45
by design (lookFrom); the Act IV team made it explicit.
Battle mocks (image model + code UI, $1.08): engine/out/mocks/half2/. Page for Charlie/Max: https://claude.ai/artifact/8mZdwYEJGbSqq8EBsQxA1U (source docs/pages/half2_design.html).

The 8-bit half (0–1:26.4) is shipped for review: **engine/out/review/half1_v4.mp4** (960x540, audio, 1:26.40).
The seams at 41.028 and 77.757 are verified frame for frame. Jade has the link but has NOT watched it or given notes yet.
**Update (10-15, Jade's notes on v4):** the level card now reads "The Vibe Coding Song / (一笔一画)" instead of
LEVEL 1-1 · DRAFT / PASSWORD (act1/common.js buildLevelCard). Character-select hops are evenly spaced every 3 beats
(cues.json select_hops 7.183/8.466/9.749), so each hero is on screen for ~1.28 s; Jade used to get only 0.46 s. Charlie's
and Max's demos were compressed to fit. The new cut is out/review/half1_v5.mp4. Backups are in engine/out/bak_2026-10-15b/.

| Unit | State | Checkpoint / output |
|---|---|---|
| Act I (0–41.03) | DONE v5, real A-2 art | engine/checkpoints/act1_ship.md · out/review/act1_v5.mp4 (+ _keys/) |
| Act II (41.03–77.76) | DONE v6, 41.028 seam matched | engine/checkpoints/act2_ship.md · out/review/act2_v6.mp4 (+ _keys/) |
| Turn (77.76–86.4) + act3.drop's 86.385 click | DONE v13 (review final of this round) | engine/checkpoints/act3_turn_ship.md · out/review/turn_v13.mp4 (+ _keys/) |
| 3D density | phases 1, 2, 2b, 2c DONE | engine/checkpoints/density.md · out/review/density/{,p2,p2b,p2c}/ |
| Art dept | DONE A-2, A-3, A-4 (with canon fixes). Spend $4.31 | engine/ART_REQUESTS.md · assets/sheets/NOTES.md, CHECKPOINT_a2.md |
| Acts III-rest / IV / V / outro (86.4–~207) | from round 1, not touched in round 2 except density's world | checkpoints/teamB.md, teamC.md, teamD.md · act3_v9, act4_v7, act5_v4–v6 |

## 2. Waiting on Jade (written in round 2; mostly overtaken)

> **Overtaken in round 3:** item 1 was answered by building the 3D-native models (Jade approved the plan in game_design_acts3-5.md; she still needs to approve the likeness and the default flip). Item 2 was decided: headphones OFF (Jade). Item 3 is still open (Morning summary #4). Item 4 was decided: TIP stays at A7 only.


1. **3D hero direction.** After three polish rounds the sculpted voxel figures (src/core/voxfig.js) beat the flat
   sprites but are still short of the concept keyframe keyframes/concepts/k08b_coop_crossing.png (and k07_the_turn_plaster.png).
   Remaining flaws: Jade's long hair reads as a black mass at 3/4; Charlie's side curls cover his face in profile and
   from behind; the bun pencils read as antennae/horns; jacket and pants are slightly patchy in some shots.
   Options: (1) accept; (2) build hi-detail 3D-native hero models; (3) hybrid.
   **Our recommendation is (3)** for this cut: keep the current figures for wide and running shots, and hand-polish the
   close-ups at **1:41 (co-op crossing, cam range 101.01–102.245)** and **1:47 (stage, 107.14–108.675 + 109.645–110.405)**.
   Do (2) later if there's time and budget.
2. **Orange headphones.** docs/bible.md lists them, but no sprite has ever drawn them, so they're OFF. Ask: on or off?
3. **Skid/peer Eraser eyes (Act I ~34.3).** They're round cartoon eyes, unlike the heavy-lidded chase Eraser. We offered
   to match them (an A-2-style art request, about $0.10–0.30).
4. Small (Jade's call): the TIP text "TIP: color is hard to erase" is at A7 only; she wrote "A1 & A7". We kept A1
   wordless so it stays a clue, and offered to add it there too.

When she gives notes on half1_v4, sort them by owner (Act I / Act II / Turn / density / art), the same split as round 2.

## 3. If she picks... (round-2 plans; the hybrid/accept options are moot now that native models exist)

- **Hybrid (3):** a new "hero close-up" unit. Per close-up shot: a per-shot override in voxfig (camera-facing hair
  volume with strand cuts and a lighter rim instead of a black mass; Charlie's curls pulled back off the cheek in the
  side view; bun pencils stuck THROUGH the bun like hair sticks, X crossing hidden inside the bun (bible canon), so they stop
  reading as antennae; flatter
  jacket panels). Compare side by side with k08b at the same framing. Render only the two shot ranges above for review,
  then the full 77.76–123.35 range to check that the wide shots are unchanged.
- **Accept (1):** no hero work. Move on to her notes on half1_v4, then the second half (Acts III-rest to V) with
  density's world.
- **3D-native (2):** scope it first (modeling approach, time, cost) and get her OK before building. It touches every
  3D act (B, C and D teams' shots).
- **Headphones ON:** art request for the A-2/A-3/A-4 strips that show Jade's head (portrait, run, dangle, turnarounds),
  plus voxfig re-carve. Audit the canon after (see section 5).

## 4. Known minor issues (acceptable; fix only if Jade flags them)

- Act I A4 linked-freeze silhouettes overlap slightly.
- ~41.8: Charlie swoops left fast after Max lets go (story motion, but it can read as a jump).
- 81.8: the parachute descent is still flat pixel art. The look switches to the 3D sculpted figures at landing.
- Max's left (fret) hand is mostly hidden behind the guitar neck from the usual cameras; no hand-keyed animation.
- Mesa A grass reads a little gravelly at the 101.5 low camera.

## 5. Rules that always apply

- **Jade's character canon** is in memory (jade-character-rules.md): pencils in an X through the bun, yellow bodies, one blue cap
  (rainbow core) and one pink/orange cap (graphite core); the hair rule (up in a bun with pencils, DOWN from 17.38 with the twin-pencil draw); white jacket with
  orange stripes, black crop top, small pale-blue chest dot, 1420 MHz patch; back = big dot + RARE EARTH.
  **Audit every frame you ship against it** (crop at 3x).
- Approved design: docs/game_design_acts1-3.md, with the "Round 2 notes". PAINT IT (Jade) / RUN IT (Max) / SHIP IT
  (Charlie). Color is hard to erase. Prompt `> level up reality`. Log every decision in docs/decisions.md.
- LOC counter: +1 per drawn stroke/block; decreases only while the Eraser rubs graphite; colored lines are locked.
- No real photos of anyone; illustrations only.
- Budget: $500 overall cap. Art batches get their own cap (round 2's was $25; it spent $4.31). Log spend in the checkpoint.
- Work style Jade liked: delegate units to subagents that each own files and write a checkpoint in engine/checkpoints/
  as they go; the coordinator stays lean, reviews sheets/keys, and sends notes. Show her keyframes or a sheet before
  any long or expensive run.
- Shared-core ownership: the Act I team owned the choreo formation, the HUD (core/ui.js) and the loc.js ACT I block;
  the Act II team owns src/show/build_bar.js. Cross-team needs go in engine/CORE_REQUESTS.md / ART_REQUESTS.md.
- Read engine/HANDOFF_ACTS.md before writing a scene. Seam contracts: HANDOFF_41.md, HANDOFF_77.md, HANDOFF_123.md.

## 6. How-to

```bash
cd /home/jade/Documents/vibesong/engine
# review range with audio
node render.js --show main --from 0 --to 86.4 --fps 30 --res 960x540 --mp4 out/review/half1_v5.mp4 --audio --workers 3
# contact sheet only (one frame per beat)
node render.js --show main --from 77.76 --to 123.35 --res 960x540 --sheet out/review/x_sheet.jpg --sheet-only
# stills (+ labelled sheet)
tools/stills.sh out/dev/x 1920x1080 101.5 108
# live preview
node render.js --serve   # http://localhost:8123/web/?show=main&t=101.5&w=960&h=540
# dev turntable for the heroes: show 'dev' t 40..76 (Jade close-up 66-68.5, Charlie hat/hatless 68.5-70, Max 70-72)
# keyframe mocks: show 'mocks' (src/scenes/mocks/)
```
- Gotcha: `ffmpeg -ss` on a review mp4 can land one frame late. Compare by frame index (round((t - start) * 30)) or
  with direct stills.
- Voxel heroes: `Actor.voxel()` gives the sculpted figure by default; `{ figure: false }` gives the old extruded sprite
  (the 2D phase of the turn uses it to pixel-match Act II). Charlie hatless: `set({ hat: false })`.
- Backups: engine/out/bak_2026-10-15/ (src before round 2), out/bak_density_p2/, out/bak_density_p2b/.
- Disk cleanup candidates (ask Jade before deleting): superseded review versions in out/review/
  (act1_v1–v4, act2_v1–v5, turn_v10–v12b, half1_v3) and their _keys/ folders.

## 7. Links

- Review page artifact (decisions store): https://claude.ai/artifact/FhEr3QNn8JzPRh2VXuReLx
  (artifact links have died before when auth dropped; docs/decisions.md is the mirror of record). Optional: put
  half1_v4 and the density sheets on it for Charlie and Max.
- Previous session transcript (for exact details):
  ~/.claude/projects/-home-jade-Documents-vibesong/76555f03-a4c7-4120-a7f3-503912b5cb7c.jsonl
- 3D face-match coordinator state: docs/COORDINATOR_HANDOFF.md (read first after compaction)
