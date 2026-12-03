# Handoff 2026-12-03 (round 10): act 3 in Godot to 112.43; all open questions on ONE page; face route B + tools ready

Read this first. It supersedes docs/handoff_2026-12-03_round9.md (keep that for detail: spikes, tool notes, decisions in full).
Nothing is running at handoff. Both repos (vibesong, ~/Documents/playthru) are committed and pushed. Spend: $0 by agents; Jade bought
Faceit, Auto-Rig Pro, UVPackmaster (and NexTopo, refund pending: Windows-only).

## Machine rules
- GPU shared (another Claude session + Jade's other video). `nvidia-smi` first. render_clip.sh / stills.sh / render_act3.sh /
  render_v2.sh / render_st.sh take `/tmp/vibesong-gpu.lock` THEMSELVES: never wrap in flock. Standalone Godot/Blender:
  `flock /tmp/vibesong-gpu.lock <cmd>`. Godot launches pass `--position 7680,2160` (never steal focus).
- Venv `/home/jade/Documents/vibesong/.venv/bin/python`. Blender 4.5: /home/jade/opt/blender-4.5.17-linux-x64/blender (no PATH entry).
- Never `pkill -f` a pattern that's in your own command line. native_main resolves --out/--smooth_cast/--dump relative to
  bakeoff/godot_native: pass relative paths.
- /tmp is ~92% full (13 GB is the proof project's scratch, not ours). Keep scratch in gitignored repo out/ dirs.
- Auto mode blocks agents running DOWNLOADED binaries (QuadWild). Jade runs those with `! <cmd>`, ONE command per message
  (a second pasted `!` line is skipped).

## THE page: docs/pages/godot_drop_local (version open-2026-12-03) holds every open question
(motion_swap_local is superseded and points there; face_quality_local has no open cards.) Cards, suggestion in brackets:
1. stage_look: stage + first battle turn 107.15-112.43 in Godot OK? [carry on into the battle]
2. stage_groove: band groove on the stage/battle line? [subtle on-beat hip dip + head nod]
3. paint_follow: paint + camera now follow Jade's Skip (barely visible: she reaches the plank as the 93.0 insert cuts in) [fine as is]
4. mocap_buy: core = IM3D "MetaHuman Cinema Pack: Music Mocap" (Fab, $99.99; ask the seller first about its "AI usage: No" flag vs
   renders used as video-model guides) + Quick Motion "NPC Carry & Lift Kit" (Fab, $7.99) = $107.98 [buy core after the seller answers]
5. quadwild_run: TO-DO for Jade: run the two quad_from_patches commands (one per message)
6. scratch_cleanup: delete this round's regenerable scratch (list + one `! rm` line on the card)
When she pastes "Decisions (docs/pages/godot_drop_local, page open-2026-12-03): ...", do the "How to receive" steps below.

## State of act 3 in Godot (all with the smooth glTF band)
- 81.4-94.2 drop: approved. Canonical motion (cast_ms2) approved. Paint follows Jade (drop_bhv `--jade_live`).
- 94.2-107.15 verse 2: approved, canonical motion approved, hats like master (thrown 1.3x, spare 2x).
- 107.15-112.43 stage + first battle turn: built (world dE 2.56; spotlights now real; look fixes), rendered with the PRE-swap cast
  (cast_st1). Awaiting cards 1-2. Log engine/checkpoints/native_stage*.md.
- Next after Jade's answers: adopt ST_REF=stage (feet ref range [109.6, 1e9]) + stage-pinned instrument solve_range; re-render
  s1-s2 + stage with cast_ms2 (+ groove layer if yes); then the battle from 112.47 (RAP_FIRE reverse shot, firefly lamp, moth glider
  ... to the flood at 119.02) with the same pipeline (oracle export -> native port -> parity/dE -> band segment -> page).
- Motion recipe for new windows: bakeoff/motion_swap/tools/swap.py (mm_search -> take_beatlock (1 strike/bar) -> take_fit --warp ->
  take_layer story arms -> take_clear -> take_gaze -> retarget --place world -> compose). Build review casts with CAST_OUT /
  MOTION_SOURCES so they don't race cast/. Small specials as layers over planted mocap; join dump segments only where both stand still.

## Jade's standing rules from this round (memory + docs/decisions.md)
- Godot is the default; parity with the master is a guide, not the goal: if Godot looks better, keep Godot's (godot-better-wins.md).
- Use real mocap (free or paid packs she buys) instead of in-house keyed motion for performance moves and object interactions;
  hand IK only for the last few cm (surface-paid-tools-early.md). Name proven tools with price + licence up front.
- Canon after the drop: Jade hair down (jade_down.glb), graphite/pink cap RIGHT, blue LEFT, 1.3x, drummer grip; Max right hand on
  guitar body (elbow_hinge) + taut strap; Charlie upright, guitar on his back unless playing. Sets: Jade Elated, Max Proud,
  Charlie hands-in-pockets walk + plain run; one locked heel strike per bar; dance-walks only on stage + victory; Skip for the paint run;
  natural speeds even if marks end short.
- Review pages: open decisions only by default, newest first; abswitch.js + cache-busters + version label; open them with xdg-open.

## Queued work (decided, not started)
1. **Face route B, Jade's head first** (Max/Charlie only after she approves hers). Faceit 2.3.73 installed and proven fully headless
   (engine/checkpoints/faceit_headless_spike.md: MediaPipe landmarks; ~9 s to 52 ARKit keys; load PHONEMES + TONGUE; clear
   faceit_bake_test_action; tune uneven strengths). Steps: separate a CLEAN head from the hair (hair is fused into the body mesh; see
   bakeoff/remesh_spike/qw/jade/jade_clean.obj for one approach and its limits) -> auto-remesh start (Instant Meshes `-d -b -r 4 -p 4
   -f 1500`, or QuadWild if card 5 shows better loops; QRemeshify $7 = QuadWild inside Blender, check licence/headless before
   suggesting) -> hand-retopo eyes + mouth -> real eyeballs/lids/jaw -> UVPackmaster for face texel density -> Ucupaint to remove
   baked lighting -> Faceit -> gate likeness vs jade.glb/jade_down.glb (jade-character-rules.md, 3d-face-direction.md: cute, not
   skull). Work on copies; swap the glb only when no unit is rendering; keep bone/shape names stable. Checkpoint: turntables +
   expression/viseme sheet on a face_quality_local page version. Write-up: docs/face_quality_r1.md. Quad Remesher is OUT (EULA).
2. **Visemes**: work/visemes/visemes_song.json (Rhubarb, 38 lines). EN: snap first cue to aligned_refined.json word start; A<80 ms->B.
   ZH: drive from pinyin + work/syllable_onsets.npy instead of Rhubarb phonetic. Map via rhubarb_to_arkit.json (tune on the real face).
3. **Mocap**: free CMU/Quaternius picks for poke, tripod, vault, cap throw/catch, trampoline, glide landing, plug, typing
   (bakeoff/motion_swap/out/cmu_meta.csv; CMU = commercial OK, never commit raw CMU data, public repo). Paid packs after card 4.
   Max's FUNCTIONS power chord waits on the IM3D pack.
4. **retarget.py debt** (ARP spike): our retarget over-bends knees at heel strike (14-21 deg vs mocap 3-5) and flattens foot pitch
   (10-18 vs 24-27 deg). Fix in playthru motion/retarget.py. ARP Remap NOT adopted; ARP is for rigging new characters.

## Tools installed (docs/playthru_usage.md "Installed tools")
Faceit 2.3.73, Auto-Rig Pro 3.79.25 (+ AI module ~/opt/arp_ai, one-device EULA: never in git, + Proxy Picker), UVPackmaster 4.1.4
PRO (engine ~/opt/uvpm-engine; pack needs mode_id='pack.single_tile'), Ucupaint 3.0.2, Rhubarb 1.14.0 (~/opt/rhubarb-lip-sync),
Instant Meshes (~/opt/instant-meshes), QuadWild-BiMDF v0.0.2 (~/opt/dl/quadwild/x, Jade runs it). Deliberately NOT installed:
ARP rig_tools (duplicate), ARP io_scene_gltf2 (old exporters that would shadow Blender's built-in glTF exporter).

## Known issues / backlog
- Stage: band darker/tinted by spots vs master; Charlie's acoustic brown under the rose spot; Charlie's glide toe jump 112.29;
  Jade's typing strokes too big (29-40 cm); Max elbow single-frame flips; Charlie guitar capsule check fails 8.4 cm (no visible clip).
- Contacts: Jade's poke 5.3 cm short of the cog; tripod grip 7-9 cm off in the carry; Max's plug 4-5 cm off (real mocap should fix).
- Heroes slightly washed out under the k8 look; sun shafts not ported; sea.gdshader unclamped nv; render_v2.sh dies silently on a
  missing fx map (fixed in render_st.sh only).
- Jade's puffy sleeves: starburst shading close up; see-through sheets inside the right cuff on forearm twist.
- Max's guitar lower than in band photos (neck 18 vs 25-35 deg). No facial acting until face route B lands.
- Drop clip on the page predates some later fixes (hero dots, ms2 cast): re-render the drop when the stage is re-rendered.

## How to receive Jade's decisions
1. Log them under a dated heading at the bottom of docs/decisions.md; update memory (godot-scope.md etc.) if scope/canon changes; commit.
2. Map answers to work (card 1 yes -> battle; card 2 -> groove layer; card 4 -> paid mocap builds once she has bought, ask her for
   the download paths in ~/Downloads; card 5 -> resume the remesh comparison; card 6 -> nothing to do if she ran the rm).
3. Brief background agents (general-purpose, Opus for build work): what to read first, canon, machine rules, file/page ownership,
   $0 unless approved, no commits, timestamped checkpoint, deliverable = 540p clips + an open-decisions page version.
4. When they report: commit (big regenerable exports gitignored; page mp4s are gitignored hard links), push vibesong; playthru
   tools/scan.py then commit + push; xdg-open the page; tell Jade the exact cards with recommendations.
