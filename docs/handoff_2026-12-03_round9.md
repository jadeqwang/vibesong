# Handoff 2026-12-03 (round 9): act 3 in Godot through verse 2; motion swap + stage in flight; face route open

Read this first. Older context: docs/handoff_2026-12-02_round8.md (machine rules unchanged, repeated briefly below).
Spend so far this round: $0.

## Machine rules (unchanged)
- GPU shared (another Claude session + Jade's other video). `nvidia-smi` first. render_clip.sh / stills.sh / render_act3.sh /
  render_v2.sh take `/tmp/vibesong-gpu.lock` THEMSELVES: never wrap in flock. Standalone Godot/Blender: `flock /tmp/vibesong-gpu.lock <cmd>`.
- Godot never steals focus: launches pass `--position 7680,2160`. Don't open windows/browsers except review pages for Jade (xdg-open).
- Venv `/home/jade/Documents/vibesong/.venv/bin/python`. Never `pkill -f` a pattern that's in your own command line.
- **/tmp is 98% full** (tmpfs 16G, ~12 GB is another project's session scratch in /tmp/claude-1000): tell Jade; keep scratch in
  gitignored repo out/ dirs. Root disk 155 GB free.
- Native_main resolves `--out`/`--smooth_cast`/`--dump` relative to bakeoff/godot_native even when absolute: pass relative paths.

## Decisions by Jade this round (full text: bottom blocks of docs/decisions.md; godot-scope memory)
- PORTING RULE (2026-12-03): parity with the master is a guide, not the goal. If Godot looks better, keep Godot's (memory godot-better-wins.md).
- Drop 81.4-94.2 and verse 2 94.2-107.15 natively in Godot with the SMOOTH glTF band: approved ("carry on").
- Gate lamps LIT; FIXTURES stone blank; Charlie's flying hats like master (thrown 1.3x, spare 2x).
- Jade after the drop: hair DOWN (jade_down.glb), pencils in hand: graphite (pink/orange cap) RIGHT, blue LEFT, no swap, 1.3x,
  DRUMMER grip (real MakeHuman-derived hands, hand_graft.py). Hands, grip, sleeves approved. Eyes "good enough for now".
- Max: right hand rests on guitar body while walking (elbow_hinge), taut strap (strap_taut.gd). Charlie: upright calibration.
- Motion canon: one canonical idle/walk/run per character, natural gait, ONE locked heel strike per BAR with natural steps between;
  dance-walks only on the stage and at the victory; Skip dance-walk for the bridge paint run.
  Sets: Jade = 100STYLE Elated, Max = Proud, Charlie = real Hands-in-pockets walk + plain run.
  Drop first stretch 86.4-88.033 = candidate B (brisk walk-in, motion-matched); Max/Charlie accelerate into A2 (cut hides it).

## In flight at handoff (background agents of the previous session; they die with it)
If the session ended, these stopped mid-way. Read their checkpoints, then resume or relaunch with the same brief.
1. **Motion swap** (engine/checkpoints/motion_swap_act3.md + motion_swap_act3_{jade,max,charlie}.md; tools bakeoff/motion_swap/,
   page docs/pages/motion_swap_local/ not yet built): canonical/motion-matched locomotion replacing the interim dump route over the drop
   + verse 2. Pre-swap cast frozen at bakeoff/act3_cast/cast_cur/. Jade fork found REGRESSIONS to decide on (poke 5.3->11.4 cm,
   tripod palm 8.9->13.7 cm, plant 1.2->23.8 cm; Skip paint run lags camera/paint ~2 m at 92.97): coordinator must decide reverts
   (likely: keep the dump for those action windows as layers, canonical legs elsewhere). Key lessons in its checkpoint (world-speed
   profiles / s; small specials as layers over planted mocap; join dump segments only where both stand still).
2. **Stage onward** (engine/checkpoints/native_stage.md + native_stage_*.md; tools/st_assemble.sh): stage 107.15-110.41 (card05 video
   107.23-109.62) then on toward the battle. Done so far: v2f3 = verse 2 with hat sizes (bakeoff/godot_native/out/v2f3/review/);
   stage overlay layer (out/st/ovl). Will publish docs/pages/godot_drop_local version stage-2026-12-0x.
   STAGE STATUS (13:xx 12-03): window 107.1667-112.4333 (stops at the clean cut 112.467; fallback stop s99/110.45). Units W/FX/CAST/OVL
   done, look unit was still running. Remaining: render_st.sh st1 -> tools/st_assemble.sh st1 v2f3 -> tools/st_metrics.py -> page
   godot_drop_local stage-2026-12-03 (cards: stage+first battle turn OK? [carry on]; add canonical groove layer on stage [yes]).
   Build the stage cast with CAST_OUT=<own dir> (cast/ race with motion swap); s1-s2 use the pre-swap cast_cur. Hats done in v2f3.
   playthru fix: feet_ik.ref_range / place_solve_times (adding segments had moved earlier feet 2-5 cm); motion swap told to use them.
Uncommitted working-tree changes at handoff belong to these two units (act3_cast/cast/*, v2_* builders, native_main.gd,
engine battle.js hook): commit after checking their checkpoints say the work is consistent.


## Paid/free tools installed 2026-12-03 (details: docs/playthru_usage.md "Installed tools")
Faceit 2.3.73, Auto-Rig Pro 3.79.25 full (+ AI Smart module at ~/opt/arp_ai, one-device EULA: never in git) + Proxy Picker,
UVPackmaster 4.1.4 PRO (engine ~/opt/uvpm-engine), Ucupaint 3.0.2, Rhubarb Lip Sync 1.14.0 (~/opt/rhubarb-lip-sync). All verified
headless in Blender 4.5. NOT installed: ARP rig_tools (lite duplicate), ARP io_scene_gltf2 (old exporters that would shadow the built-in
glTF exporter our pipeline uses). NexTopo was bought but is WINDOWS-ONLY (developer dropped Linux 2026-08-19): Jade is getting a refund.
REMESHER (Jade's licence research 2026-12-03): Quad Remesher is OUT for the pipeline (EULA bans scripted/headless/blender -b use and
calling its engine; manual GUI use only). Use free tools: Blender QuadriFlow (bpy.ops.object.quadriflow_remesh, needs a clean manifold
mesh), Instant Meshes (BSD CLI), optionally QuadWild-BiMDF (GPL CLI).
QREMESHIFY (Jade asked to note it): $7 Blender extension (Superhive), Linux supported, wraps QuadWild-BiMDF inside Blender, usually
better edge flow than QuadriFlow. Check its licence allows scripted/headless use and that its operator runs under blender -b, then
suggest Jade buy it if the remesh spike ranks QuadWild best or the raw QuadWild CLI won't build. Plan: auto-remesh a starting mesh, then
hand-retopologise the eyes and mouth. Spike results: engine/checkpoints/instant_meshes_spike.md.
Use these instead of homebrew where they fit: ARP Remap for retargeting (Charlie hunch / Max arm / rest-pose bugs came from our
retarget), Faceit for face shapes, UVPackmaster for face texel density, Ucupaint to clean baked lighting, Rhubarb for visemes.

## Visemes (Rhubarb, 2026-12-03; log engine/checkpoints/rhubarb_visemes.md)
All 38 sung lines (21 EN, 17 ZH) -> work/visemes/visemes_song.json (cues on the song timeline) + rhubarb_to_arkit.json (A-H/X -> ARKit
weights, untuned). EN usable (median 41 ms; first-word cue often late +0.13 s, up to 0.67 s: add a pass snapping the first cue to the
aligned_refined.json word start; treat A < 80 ms as B). ZH phonetic mode = jaw open/close only, jittery: drive Mandarin from the lyric
text instead (pinyin initials -> shapes, finals -> jaw, syllables on work/syllable_onsets.npy). Chants 13-16, 33-36 = gang.

## Remesh spike (2026-12-03; engine/checkpoints/instant_meshes_spike.md, bakeoff/remesh_spike/contact_sheet.png)
Instant Meshes installed (~/opt/instant-meshes, prebuilt, runs with no display): best start, `-d -b -r 4 -p 4 -f 1500` (~6k quads)
or `-f 2500` (~10k); mean fit 0.1-0.25 mm, <1 s. QuadriFlow needs solidify+voxel+decimate prep, loses eyelids, back shell: last.
QuadWild-BiMDF v0.0.2 downloaded to ~/opt/dl/quadwild/x/ but NOT run (auto-mode blocked executing the downloaded binary; needs Jade's
OK). It's the only candidate that might give real eye/mouth loops. None gave loops on the test input; the input (jade_down face crop:
2.1k tris, open, hair shards fused at brows/eyes) is the bigger problem: separate a clean head from the hair first.

## Faceit headless spike (2026-12-03; engine/checkpoints/faceit_headless_spike.md, bakeoff/faceit_spike/)
Faceit runs fully headless (setup -> 52 ARKit shape keys in ~9 s, tools/run_all.sh). The one interactive step, landmark placement, is
replaced by: CPU front render -> MediaPipe FaceLandmarker (free) -> 31/41 Faceit landmarks mapped, 10 warped -> +Y raycast projection.
Gotchas: split eyes/teeth into one object per Faceit group; clear shape_keys.animation_data.action (faceit_bake_test_action) before
render/export; init_retargeting's UI-redraw error is harmless. Default expression strengths are uneven (jawOpen too wide, eyeWide
pulls the lid off the iris): tune per expression. Load PHONEMES + TONGUE too for singing. Main risk: MediaPipe on the stylised cute
face; fallback = Jade nudges landmarks in a prepared GUI session (~5-10 min/character), then agents rerun headless.

## ARP Remap spike (2026-12-03; engine/checkpoints/arp_remap_spike.md, bakeoff/arp_spike/)
Verdict: KEEP our retarget.py for mocap; don't adopt ARP Remap (feet slide ~6x the mocap, no contact locks or leg-ratio scaling, no
per-character calibration, would need a take->BVH writer). Max's arm twist came from instrument.gd IK, not the retarget. ARP's one win
shows OUR debt: retarget.py over-bends knees (heel-strike knee 14-21 deg vs mocap 3-5) and flattens foot pitch (10-18 vs 24-27 deg):
fix those in playthru retarget.py (TODO, small). ARP stays useful for rigging NEW characters (clean game rigs, Godot export). Bone map
for 100STYLE -> our Mixamo-named cast: bakeoff/arp_spike/bonemap_100style_mixamo.{json,bmap}.

## UPDATE (end of 2026-12-03 afternoon): both in-flight units FINISHED and committed
- Motion swap: canonical locomotion shipped (cast_ms2) for drop + verse 2; Jade approved (ms1). ms2 page open: paint_follow
  [fine as is], mocap_buy [core: IM3D Music Mocap $99.99 after asking seller about its "AI usage: No" flag + Quick Motion NPC Carry
  & Lift Kit $7.99]. Max's FUNCTIONS power chord waits on that purchase (no free commercial guitar mocap). Free CMU/Quaternius
  interaction clips listed in motion_swap_act3.md + bakeoff/motion_swap/out/cmu_meta.csv: next step (needs CMU download + importer;
  never commit raw CMU data, public repo).
- Stage: 107.15-112.43 done (world dE 2.56), page godot_drop_local stage-2026-12-03: stage_look [carry on into the battle],
  stage_groove [subtle hip dip + head nod]. Next: adopt ST_REF=stage + stage-pinned instrument solve, re-render stage with cast_ms2
  (+ groove if yes), then battle from 112.47 (RAP_FIRE reverse, firefly lamp, moth glider ... to the flood at 119.02).
- QuadWild: works on clean input (prep step OK on both bakeoff/remesh_spike/qw/{mh,jade}); quad_from_patches step not yet run
  (Jade runs it: auto mode blocks agents running downloaded binaries).

## Open for Jade
- (DECIDED, queued, not started) **Face route B** (Jade 2026-12-03, page face_quality_local face-r1): rebuild the head as a clean
  retopologised game head with full face shapes (ARKit-style set incl. visemes for singing, real eyeballs + lids, jaw), 8-12 agent-days,
  $0. **Jade first; Max and Charlie only after she approves hers.** Start it in the next session (she chose not to start it now).
  Brief: docs/face_quality_r1.md (diagnosis, route B section, prototypes in bakeoff/face_r1/). Watch the main risk, face-shape
  drift: gate likeness against the approved model (jade.glb / jade_down.glb) and memory jade-character-rules.md + 3d-face-direction.md
  (cute cartoon, not skull; liked hy31_front face). Use MakeHuman/MPFB only as a parts library (eyeballs, teeth, shape targets), not
  the face. Keep shape and bone names stable so Godot wiring doesn't change. Work on copies; swap the glb at a clean point (no units
  rendering). FACEIT APPROVED by Jade ("we definitely want faceit"): she buys it herself (suggest Faceit 2.3, $99 one-time, GPL, unlimited expressions; 1.8 = $78 ARKit-only); STATUS 2026-12-03: Faceit 2.3.73 BOUGHT and INSTALLED (Blender 4.5 user_default extension, 174 bpy.ops.faceit ops headless; also Ucupaint 3.0.2 + Rhubarb Lip Sync 1.14.0 installed, see docs/playthru_usage.md "Installed tools"). No need to ask her to install; first ask her whether the purchase went through and to install it in Blender (or give the downloaded .zip path) before starting. Check what can be scripted headless (landmark placement is normally interactive: if so, ask Jade to place landmarks, ~10 min/character, or drive it via its operators). Checkpoint with turntables + an expression/viseme sheet on a
  face_quality_local page version for her approval before Max/Charlie.
- Coming: motion_swap_local page (current vs canonical, drop + verse 2) and godot_drop_local stage page.

## How to receive Jade's decisions (she pastes "Decisions (docs/pages/<page>, page <version>): - card: answer — note")
1. Append them verbatim-ish to docs/decisions.md under a dated heading; update memory godot-scope.md if they change scope/canon; commit.
2. Map each answer to work:
   - godot_drop_local "looks right / carry on" -> next section via the same pipeline (oracle export -> native port -> parity/dE ->
     smooth band segment -> page). Remaining act 3 after the stage: rap / battle to 123.35 (see native_stage.md for where it stopped).
   - motion_swap_local picks -> set motion_sources.json entries; then apply the recipe to the stage/battle windows.
   - face_quality_local route -> brief a face unit on copies (never overwrite character .glb while other units render; swap at a clean point).
   - Any "none of the above" + note -> brief a unit to fix the note, re-offer on the next page version.
3. Brief background agents (general-purpose, Opus) with: what to read first, Jade's canon, machine rules, ownership of files/pages,
   $0, no commits, checkpoint file, deliverable = 540p clips + open-decisions page (abswitch.js, cache-busters, version label).
4. When they report: commit (keep big regenerable exports gitignored; page mp4s are gitignored hard links), push vibesong; scan +
   commit + push ~/Documents/playthru; xdg-open the page; tell Jade the exact cards with recommendations.

## Known issues / backlog
- Heroes washed out under the k8 look; sun shafts not ported; sea.gdshader unclamped nv (no visible bug yet).
- Drop clip not re-rendered since the sky/rim NaN fixes (hero dots) and the cast fixes: re-render in the motion-swap pass.
- Jade puffy sleeves: starburst shading at close range; faint see-through sheets inside the right cuff on forearm twist (scan filler).
- Max guitar sits lower than band photos (neck 18 vs 25-35 deg); Max's guitar into Charlie 3.1 cm in verse 2; thigh brushes guitar.
- FP view: Jade's hands lower in frame than master. No facial acting on glTF faces (face route above).
- playthru strap gap QA reads one frame late (false ~3 cm penetration).
- Scratch that can go (ask Jade, give `! rm` lines): bakeoff/godot_native/out/{drop3,d3fhS,d3fhO,d3m,d3g,w_a2*,w_rtest*,w_v2*,v2look*,
  v2fx*,v2w1*,v2f1*}, out/dropfx/tmp, bakeoff/drop_oracle/out/eng_v2*, bakeoff/drop_oracle/world_k8 (815 MB). Check page links first.

## How Jade likes to work (unchanged; see memory dir)
Delegate to background agents, relay conclusions; agents $0 unless approved; checkpoint with timestamps; coordinator commits.
Reviews by watching switchable 540p variants on an open-decisions page; open the page for her and name the exact cards.
