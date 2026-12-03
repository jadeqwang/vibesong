# Handoff 2026-12-02 (round 8): Godot is the default; act 3 drop started natively; smooth band after the drop (first stretch)

Read this first. Both repos committed and pushed at handoff. Nothing running. Spend this round $0.
Older context: docs/handoff_2026-12-02_round7.md (hair round 3, gw3-v8, native behaviour built).
Machine is SHARED with another Claude session, and Jade works on another video on this screen:
- GPU: `nvidia-smi` first. `render_clip.sh` / `stills.sh` / `render_act3.sh` take `/tmp/vibesong-gpu.lock` THEMSELVES:
  never wrap them in another `flock` (deadlock). Standalone Godot/Blender: `flock /tmp/vibesong-gpu.lock <cmd>`.
- Godot never steals focus: `project.godot` has `window/size/no_focus=true`; every launch passes `--position 7680,2160`
  (screen is 7680x2160; Godot clamps it into the corner). Don't open windows/browsers except the review page when asked.
- Python venv: `/home/jade/Documents/vibesong/.venv/bin/python` (there is no bakeoff/godot_native/.venv).

## Decisions by Jade this round (all in memory dir godot-scope.md)
1. **Godot is the DEFAULT over the custom three.js engine** ("so we make playthru better, and future video-game-themed MVs").
   Pre-turn 2D pixel acts (< 80.815) stay engine: she has NOT said to port them; ask before touching.
2. Beams start at the Godot cast's guitar/hand (no engine-position parity).
3. HUD-shatter plates 81.40-81.90 ported to Godot (done, pixel-identical).
4. `--native all --bhv native` is the default for 81.367-86.385 ("hard for me to spot the difference. let's default to whatever godot does").
   render_clip.sh / stills.sh pass it; opt out with `NATIVE= ./render_clip.sh <tag>`. native_main.gd defaults unchanged (turn_join etc.).
5. **Band after 86.385 = the SMOOTH glTF cast** for the rest of the video (option 2), replacing the blocky r10 voxel figures the
   master switches to at the drop.
6. Review pages follow proof's decisions.html: only open decisions shown by default (memory decision-page-open-only.md).

## Done this round
- **bhv2** (native behaviour clip, 958 s): page docs/pages/godot_world_port_local `bhv2-2026-12-02b`, now "No open decisions".
- **HUD-shatter plates** native: playthru behaviour/shatter*.gd; vibesong builders/act3/plates_ui.gd, data/turn_plates/.
- **Act 3 drop, native** (log engine/checkpoints/native_drop_a1.md):
  - Shot A1 86.385-86.833 + A1F to 88.033: camera/objects state parity (465/524 dynamic objects native, err <= 7.4e-5 u),
    k8 voxel-grass ground (k8ground_*) and Room A (rooma_*) exact, the 4th click, slab rise, gate field.
  - k8/r5 look ported (look_k8.gd, post3d_k8.gdshader, playthru post3d_diorama): sky, K8 materials, height fog, two-colour grade,
    tilt-shift DOF (matches), k8grow grass, grass skips AO + `--ao_k8 0.3`, carve shader compiles (`--carve` default 1).
  - Clip `REUSE=bhv2 DROP_FRAMES=0:50 ./render_act3.sh act3a` (81.4-88.033): world dE 2.61 mean (A1 2.43-3.07, A1F ~2.0; first half 2.2).
  - Drop oracle exports in bakeoff/drop_oracle (1.7 GB, gitignored, regenerable via run_chain.sh; culls.json kept in git).
    Engine renders the drop's visibility per frame (cypresses, ruins, compose group, switch 4) -> dumped culls; native rule TODO.
  - Headless engine renders after 86.385 lose most hero meshes (GLTFLoader blob errors): use the master
    engine/out/master/full_v4.8b_1080p.mp4 as the engine reference for heroes.
- **Smooth band after the drop, first stretch** (log engine/checkpoints/smooth_cast_act3.md), behind `--drop_heroes smooth`
  (default still `oracle` = voxel replay):
  - Route: dump the engine's final voxel skeletons (bakeoff/act3_cast/tools/dump_skel.mjs, headless, 120 Hz) -> SMPL take
    (r10_skel.py + r10_smpl_map.json, playthru motion/skel2take.py) -> playthru retarget.py `--place world` bake -> Godot
    PlaythruCharacter + v8 foot lock + springs + guitars. `tools/build_seg.sh <seg>` ~1 min. Baked anim/ is gitignored.
  - QA pass: 0 pops; foot slide Charlie 0.34 / Jade 3.01 (WARN) / Max 0.05 cm. Engine glitches smoothed (Jade slash ~97 deg/step,
    Max knee flip 88.025) at 1000 deg/s over 30 ms. Max's thigh/forearm brush his front-hung guitar (WARN 5.5 / 2.4 cm).
  - Clip out/sm2/drop_a1_smooth.mp4, side by side out/sm2/drop_a1_master_vs_smooth.mp4.
  - Estimate for the rest of act 3 on the smooth cast: ~8-9 agent-days, $0 (drop rest 1.5 d, verse2 2.5-3 d, stage/rap/battle 3 d,
    integration 1 d). card05 / dance.s1 inserts are videos: nothing needed. playthru needs: multi-clip per hero, hand-held prop
    layer, hand IK to dumped contact points, per-foot ground height.

## Open for Jade: page docs/pages/godot_drop_local (drop2-2026-12-02), 6 cards (my suggestion in brackets)
1. Drop world 86.385-88.033 in Godot looks right? [yes, keep going]
2. Gate's three lamps: dark like engine, or lit (Godot's sky reflects in their glossy material)? [dark]
3. Smooth band first stretch: right direction? [yes]
4. Jade hair + pencils after the drop: master has hair DOWN + two pencils in hand; smooth Jade has the bun with pencils, which breaks
   her "bun with pencils OR hair down with pencils in hand, never both" rule. [hair down + canonical pencils in hand, as in master]
5. Max's guitar while walking: right hand on the body, or slung at his side until the amp? [hand on body]
6. Small stone in front of the FIXTURES slab reads "> level up reality" in Godot, blank in master. [blank]
Defaults stated on the page unless she objects: Charlie's guitar slung on his back from the drop; engine motion glitches smoothed;
battle keyed poses keep timing + free catalogued mocap (100STYLE/CMU) layered for idles/singing (subtext + one shift). No paid mocap.

## Known issues / next
- Heroes look washed out under the drop look (voxel replay too): look issue, not the cast.
- Sun shafts not ported (need a light-space depth pass; ~6% of fog in A1). Gate lamps (card 2). Grass k8stub missing on oracle mats.
- Carve uniforms need driving from drop_bhv from 89.95 (FUNCTIONS glow) and SHOT[3].
- drop_bhv should set S.cam["target"] and S.glob = Glob.glob(...) for t >= 86.385 (renderer still reads the oracle k8 glob).
- Rest of the drop A2-A5 88.05-94.204 (beam, receiver, firefly, hat canopy glide, cable/laser, gate opening, paint run), dance insert
  at 93.0, then verse2 / stage / card05 / rap / battle (94.2-123.35): each needs its own export + port; pipeline is reusable.
- Remaining v8 pops in the first half: 86.03-86.07 right-knee kink, 84.80 hand speed.
- Scratch that can go (ask Jade, give `! rm` lines): bakeoff/drop_oracle/world_k8 (815 MB), bakeoff/godot_native/out/x_* debug stills.
  Page mp4s are gitignored hard links: check before offering deletes.

## How Jade likes to work (unchanged; see memory dir)
Delegate to background agents, relay conclusions; agents $0 unless approved; checkpoint with timestamps; coordinator commits.
Reviews by watching switchable 540p variants on an open-decisions page; open the page for her (xdg-open) and name the exact card.
