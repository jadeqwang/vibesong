# Free mocap for act 3 (2026-12-03, free-mocap agent)

Jade's decision (page open-2026-12-03): FREE mocap only for now; judge the look, buy only if not satisfied. Also find free/open DANCE
mocap whose licence allows our use: renders of the retargeted motion become GUIDES for image/video models (Veo, Seedance), and the
video is posted commercially on YouTube/Twitter. Spend $0, nothing bought, no accounts made.

Review page: docs/pages/mocap_free_local, version fm1-2026-12-03 (6 open cards). Checkpoint log: engine/checkpoints/free_mocap.md.
Raw licence notes (quotes, URLs): bakeoff/free_mocap/out/{licence_research,dance_notes,academic_notes}.md (local, gitignored).

## Verdict in one paragraph
CMU is the workhorse: free for all uses including commercial products, no AI clause, credit requested, never redistribute the raw or
converted data. It covers every interaction we need EXCEPT rock guitar. No free mocap dataset with guitar allows commercial use (the
best ones, MMIP and the Xu & Wang guitar set, are CC BY-NC), so Max's power chord comes from **video mocap**: GVHMR (already installed,
local, $0) run on Creative-Commons-BY YouTube footage of real guitarists (credit the uploader). For dance, every academic dance set
(AIST/AIST++, Motorica, FineDance, Bandai Namco, LaFAN1, ChoreoMaster, Motion-X, AIOZ) is non-commercial or needs a paid licence:
NOT usable. Usable free dance = CMU (Macarena, Chicken Dance, Charleston, salsa, lambada, Twist, pantomime "dancing ant / animal /
bear"), 100STYLE stylised walks for victory dance-walks (already credited), ACCAD Open Motion (CC BY 3.0, small), and, with an
account Jade would have to create, Mixamo (Adobe ID; terms only forbid ML *training*) and Rokoko's free packs (sign-up form).

## Picks per move

| move | take (window) | source | licence verdict | link |
|---|---|---|---|---|
| Max: FUNCTIONS power chord | GVHMR video mocap of a real standing electric guitarist (see "Power chord" below) | CC BY YouTube footage -> local GVHMR | OK with credit to the uploader (CC BY 3.0 on YouTube); GVHMR output is ours. Weights: GVHMR code/ckpt research licence, see note | see below |
| Jade: poke at the cog | CMU 69_73 "walk up to object, lean over, pick up object" (2.0-4.6 s: the lean-over reach) | CMU | OK (commercial, credit, no raw redistribution) | http://mocap.cs.cmu.edu/search.php?subjectnumber=69 |
| Jade: carry + place the tripod | CMU 69_70 "walk up to object, squat, pick up object, set down in another place" (pick-up 2.5-3.6, carry, squat set-down 6.8-8.0) | CMU | OK | same |
| Max: plug-in | CMU 62_24 "bolt tightening, with putting bolt in" (reach to a fixture at chest height, 3.6-14 s) | CMU | OK | http://mocap.cs.cmu.edu/search.php?subjectnumber=62 |
| Jade: vault | CMU 127_25 "Run Jump Over" (2 s); alt 40_07 "jump over stepstool". No hand-plant vault in CMU: keep the hand contact as a layer | CMU | OK | http://mocap.cs.cmu.edu/search.php?subjectnumber=127 |
| Charlie: cap throw / catch | CMU 141_10 "Toss and Catch"; alt 22_22 "catches keys", 124_09 frisbee throw | CMU | OK | http://mocap.cs.cmu.edu/search.php?subjectnumber=141 |
| trampoline bounce | CMU 49_02 "jump up and down" (4.5-7.5: squat + big jump); alt 124_11 "2 foot jump" | CMU | OK | http://mocap.cs.cmu.edu/search.php?subjectnumber=49 |
| glide landing | CMU 82_02 "Jump off ledge" (10-12.5 landing); alt 141_04 "Jump distances" | CMU | OK | http://mocap.cs.cmu.edu/search.php?subjectnumber=82 |
| Jade: typing | CMU 79_85 "typing on a laptop" (standing) | CMU | OK | http://mocap.cs.cmu.edu/search.php?subjectnumber=79 |
| bug dance battle | CMU 55_27 "dancing ant", 55_25 "dancing animal", 120_05 "Mickey dance", 143_35 Macarena, 93_08 "xtra fancy Charleston", 141_12 "Dance, Twist" | CMU | OK | subjects 55 / 93 / 120 / 141 / 143 |
| victory dance-walks | 100STYLE (Proud, Elated, Strutting, WiggleHips, Skip, HighKnees ...); CMU 104_12 "ExcitedWalk", 142_09 "Joy" | 100STYLE CC BY 4.0, CMU | OK with credit | https://zenodo.org/records/8127870 |

Rendered look tests (540p, current in-house vs free): poke, tripod, power chord, two dance sets; see the page. The rest (plug, vault,
throw/catch, trampoline, glide landing, typing) were picked from stick-figure strips only (bakeoff/free_mocap/out/strips/, local).

## Dance packs: licence verdicts (read from the actual terms)

| source | licence (decisive text) | commercial | AI / ML clause | verdict |
|---|---|---|---|---|
| CMU Graphics Lab (dance subjects 05, 55, 60, 61, 93, 120, 141, 143) | "This dataset of motions is free for all uses." "You may include this data in commercially-sold products, but you may not resell this data directly, even in converted form." | yes | none | **OK** (credit) |
| 100STYLE (stylised locomotion) | CC BY 4.0; "For creative or commercial work please credit ... 'The 100STYLE Dataset - Ian Mason'" | yes | none | **OK with credit** |
| ACCAD Open Motion Project | CC BY 3.0 Unported | yes | none | **OK with credit** (few dance clips: "Dance Motion 1", "Break Dancer 1") |
| Mixamo (Adobe) | FAQ: free "for unlimited commercial or non commercial use"; "The only research application Mixamo content can't be used in is training machine-learning models." Adobe General Terms 17(C): no use to "create, train, test, or otherwise improve any machine learning algorithms" | yes | training only; renders as conditioning input are not training, but use video-model settings that don't train on uploads | **OK with caveat; needs an Adobe ID (Jade)** |
| Rokoko free packs | Studio ToS 5.1 licence lasts while the account exists; 5.4 no use "for developing, training, or enhancing ML/AI models"; club pack "including for commercial use" | yes | training only | **OK; needs an account / sign-up form (Jade)** |
| Quaternius UAL1/UAL2 | CC0 | yes | none | OK, but no real dance (emotes only) |
| AIST Dance DB / AIST++ | AIST terms: commercial use needs "a commercial license agreement with AIST"; AIST++ annotations CC BY 4.0 but derived from the AIST videos | no | broad | **NOT OK** |
| Motorica Dance (KTH) | "Use for commercial purposes is not permitted without prior written consent" | no | yes | **NOT OK** (consent: simonal@kth.se) |
| FineDance, AIOZ-GDANCE | non-commercial research/education/art only | no | - | **NOT OK** |
| Bandai Namco Research Motiondataset | CC BY-NC 4.0 | no | - | **NOT OK** |
| Ubisoft LaFAN1 | CC BY-NC-ND 4.0 | no | - | **NOT OK** |
| ChoreoMaster, Motion-X, DanceCamera3D | non-commercial research only | no | - | **NOT OK** |
| PopDanceSet / POPDG, EDGE | code MIT; data = BiliBili videos / AIST++ | unclear | - | **lean NOT OK** |
| BEAT / BEAT2 (gesture) | conflicting (Apache-2.0 card vs CC BY-NC) | unclear | - | AMBIGUOUS |
| ActorCore / Reallusion free motions | EULA restricts "For machine learning, AI training, fine-tuning"; staff read renders as covered | video yes | broad | **AMBIGUOUS, lean NOT OK** |
| Unity Asset Store free mocap | "as inputs for artificial intelligence or machine learning model programs" prohibited | in products | **covers our use** | **NOT OK** |
| MoCap Online free packs | "AI usage is strictly prohibited ... Any use of artificial intelligence ... with our animation data" | capped | **covers our use** | **NOT OK** |
| Fab free assets | standard licence fine, but listings tagged NoAI / "Allows usage with AI: No" excluded | yes | per listing | OK per asset (skip NoAI) |

## Guitar: no free commercial mocap
- MMIP (mmip.cs.ucy.ac.cy): FBX body + fingers + instrument, ~3.5 h incl. guitar; CC BY-NC-SA 4.0, commercial by request
  (t.kyriakou@cyens.org.cy). Xu & Wang guitar set (github.com/xupei0610/guitar): CC BY-NC-ND 4.0. KIT Whole-Body #636/#637
  "stroke guitar": no licence stated (ask H2T). Paid Fab packs (IM3D, Ailive) carry "AI usage: No".
- So: GVHMR video mocap of CC BY footage (route already used for the 8-guitarist arm reference, engine/out/dev/guitar_nat/ref).

## Power chord (video mocap)
- **Licence blocker found:** GVHMR's own LICENSE (engine/out/dev/mocap_r12/dl/GVHMR/LICENSE) allows "educational, research and
  non-profit purposes only ... For commercial uses of this software, please send email to xwzhou@zju.edu.cn". So any GVHMR take is a
  LOOK TEST until ZJU grants permission (a free email). This also applies to the older GVHMR "mocapB" walk (opt-in only, not shipped as
  far as I can see: engine turn.js `?walk=mocapB`).
- Takes made (sub-agent, $0; bakeoff/free_mocap/specs/pc_sources.json): source "Cardinal Bloom - Waste Your Time, Live on KRCL"
  (https://www.youtube.com/watch?v=KhXX1uIX_HA, uploader KRCL Radio, "Creative Commons Attribution license (reuse allowed)"), left
  guitarist, strat on a strap, full body, front 3/4. `pc_cb_dip` (hit at 5.0 s: pelvis drops 4 cm, torso 10 deg into the guitar, head
  nod) and `pc_cb_bend` (bent 25-31 deg into the guitar with the head hanging, then straightens). Rejected: KRCL "Fleeing The Scene"
  (singer occludes; tracks break), "Giants in the Oak Tree" (gentle strumming, no accents).
- Finding: individual strum strokes barely register (wrist 0.1-0.4 m/s in both GVHMR and raw 2D keypoints): a strum is mostly forearm /
  hand rotation. The big strum-arm downstroke needs a layer whatever the source.
- No true wind-up power-chord hit was found in clean CC BY full-body footage. Cleanest real route: film one ourselves (phone on a
  tripod, full body, 3-4 hits) and get ZJU's permission for GVHMR, or use a commercially licensed video-mocap tool (not checked here).

## Pipeline (new, $0)
- `bakeoff/free_mocap/tools/amc2skel.py`: CMU ASF/AMC -> playthru-skel-v1 (one joint per ASF bone, rest = CMU T-pose), then playthru
  `motion/skel2take.py --map bakeoff/free_mocap/specs/cmu_smplmap.json` -> playthru take (SMPL-22 P/Q + contacts) -> `retarget.py`.
  Any CMU trial now goes into the swap.py recipe as a take (take_fit / take_layer / take_gaze / retarget --place world).
- `tools/compare.py specs/cmp_*.json`: retarget each panel onto the cast glb, render with `tools/render_cmp.py` (Blender 4.5 EEVEE,
  `--factory-startup`, under the GPU lock), label, hstack -> `render/<id>.mp4` (540p). `tools/strip.py`: stick-figure filmstrips.
- `tools/build_page.py VERSION`: the review page from `page/cards.json`.
- Downloads: ~/.cache/playthru/mocap/cmu_amc_fm1, cmu_amc_fm2 (outside git, one new dir per batch). Converted takes / anims /
  renders in bakeoff/free_mocap/{takes,anim,render,out} (gitignored). Never commit them: CMU forbids redistribution even converted.

## Credits to add at picture lock (docs/credits_models.md "Motion sources")
- CMU: "The data used in this project was obtained from mocap.cs.cmu.edu. The database was created with funding from NSF EIA-0196217."
- 100STYLE (already there). Each CC BY YouTube guitarist used for the power chord: uploader + video title + URL.
- ACCAD (CC BY 3.0), if an ACCAD take is picked: "Open Motion Project by ACCAD / The Ohio State University".
- Mixamo: no credit required (optional courtesy line "Some animations from Mixamo (Adobe)").
- Rokoko (free "6 dance animations" pack): no credit required; optional courtesy line "Some animations from Rokoko". The licence lasts only while Jade's Rokoko account exists, so keep the account.

## Retarget debt (handoff item 4)
NOT changed in this round: playthru motion/retarget.py is untouched (knee over-bend at heel strike / flattened foot pitch remain).
The look tests here are mostly standing actions, where the debt shows least.

## Round 2 (fm2, 2026-12-03 evening)

### Do our routes depend on SMPL / SMPL-X body-model files? (Max Planck licence, non-commercial)
- **CMU route: no.** `amc2skel.py` reads only CMU's own ASF skeleton + AMC angles. `specs/cmu_smplmap.json` maps CMU bones to the
  22 SMPL joint NAMES / topology that the playthru take format uses; no SMPL number, mesh, template or regressor is involved. The same
  holds for the new `bvh2skel.py` + ACCAD / 100STYLE maps.
- **GVHMR route: no model FILES, but two indirect dependencies.** (1) `run_gvhmr.py` stubs GVHMR's SMPL-X layer: no SMPL / SMPL-X
  file is on disk or loaded. (2) But the stub's fixed 22-joint rest skeleton (`engine/out/dev/mocap_r12/work/rest22.json`) was read off
  the HY-Motion glb, whose skeleton is the SMPL-H neutral rest pose: those 22 joint positions are SMPL-H-derived numbers (no mesh,
  shapes or regressor). post_smpl.py FKs GVHMR's predicted SMPL-X joint ROTATIONS on that skeleton, so the take's joint positions come
  from those numbers. retarget.py then uses only rotations / directions on our own characters' bone lengths. (3) GVHMR's network
  outputs SMPL-X pose parameters (it was trained on SMPL-X-fitted data); the weights are covered by GVHMR's own non-commercial licence.
  Cheap fix for (2): replace rest22.json with a skeleton measured from our own character or CMU (retarget only needs directions), so
  no SMPL-derived numbers remain. Shipping still needs ZJU's permission for GVHMR itself; whether ZJU's licence also covers its
  SMPL-X parameterisation is worth asking in the same email.

### Tripod squat glitch (Jade: legs go out at the bottom; her hunch: the asymmetrical starting legs)
- It is in the SOURCE, not our retarget. In CMU 69_70 the actor squats with the knees splayed 45-50 cm sideways (checked with two
  independent converters), and the REAR (right) leg of the staggered stance (left foot ~20 cm ahead) swings past sideways: up to 112 deg
  off forward about the hip-ankle axis. The raw data already fails retarget's own knee-back check on 53 frames (2.85-7.4 s). At the
  bottom the heels lift (no foot contacts 7.2-7.4 s), so the feet are free there. So Jade's hunch is half right: the asymmetry matters
  (it is the rear leg that opens), but the main cause is the actor's wide knees-out squat.
- Fix: NEW `tools/knee_in.py` (limits knee splay about the hip->ankle axis; hips, ankles and feet untouched) -> `takes/cmu_69_70_kin`
  (knees 0.48 -> 0.27 m out). Alternatives rendered: 69_72 stoop set-down, 69_68 bend-over set-down, 115_06 knees-bent lift.
- Retarget debt (knee / foot pitch): not the cause here. It shows at the contact transitions in and out of the squat (flat-foot
  slerp forces the feet flat while the actor's heels are up). Still not changed in playthru retarget.py.

### Dance options (party flavour)
- New sources: ACCAD Open Motion (CC BY 3.0: credit "Open Motion Project by ACCAD/The Ohio State University"; only Female1/Male2 BVH
  clips are skeleton data; "Break Dancer 1" / "Dance Motion 1" are marker-only c3d) and 100STYLE stylised walks fetched by HTTP range
  (WiggleHips, Robot, Penguin, Chicken, HighKnees, FairySteps, Swimming, Kick). Converter `tools/bvh2skel.py` + maps.
- Swapping into the battle cast: `bakeoff/act3_cast/tools/db_dance.py` (battle agent's file) reads `bakeoff/free_mocap/takes/cmu_<trial>`
  by trial id; CMU options swap by changing the trial string. ACCAD / 100STYLE takes are `accad_<clip>` / `s100_<style>_FW` in the same
  folder: db_dance.py needs a one-line change to accept a full take name (left to the battle agent).

### Mixamo vs Rokoko
Agree: Mixamo first. Bigger free library (many dances), plain FBX export, our cast already uses Mixamo bone names, licence not tied to
keeping an account. Rokoko's Studio terms 5.1 tie the asset licence to "the period in which you have an Account": a long-lived YouTube
video would depend on keeping that account alive. Mixamo's caveat: Adobe General Terms 17(C) (no use to train / improve AI, even
indirectly): keep video-model settings that don't train on our uploads.

### Mixamo takes folded in (download agent's batch, `bakeoff/free_mocap/dl/manifest.json`)
- 42 Mixamo FBX (X Bot, 30 fps, root motion kept, no skin). Rokoko: 0 downloaded. The free packs need a sign-up form with personal data and a marketing-consent box, or the Rokoko Studio desktop app, so Jade has to do it herself.
- New converter `bakeoff/free_mocap/tools/fbx2skel.py` (Blender 4.5, `--factory-startup`, under the GPU lock). It turns any FBX armature into playthru-skel-v1, with rotations relative to the rest pose and Z-up converted to Y-up. Then `skel2take.py --char fbx --map bakeoff/free_mocap/specs/mixamo_smplmap.json`. All 42 converted (`takes/mx_<slug>.take.json`, gitignored). Like the other routes it uses bone names only: no SMPL files involved.
- Extra candidates on the fm2 page:
  - Jade party dances M1-M8 (raise the roof, shimmy, running man, samba, around the world, northern soul, house, rockette kick).
  - Charlie grooves CM1-CM4 (just listening, side to side, slide, moonwalk).
  - Tripod option E (Putting Down An Object).
  - Max power chord on Mixamo "Guitar Playing": a GVHMR-free body, so no ZJU permission is needed. The Max fork does this one.
- Also converted and ready:
  - one-hand vault: Jade's scene vault is a jump up onto a 0.76 m terrace, so this is only an option
  - seated typing, throw, pop-fly catch, landings, jump in place
  - unison candidates: twist, shim sham, maraschino, shopping cart, hokey pokey
  - bug dances and stumbles: cabbage patch, robot, tut, locking, chicken, timid, trips and slips
  - victory walks and jump
- Licence: commercial use OK, no credit required, no redistribution of the raw files (dl/ is gitignored). The only AI clause bans ML training, testing or improving (Adobe General Terms 17(C)). Using a take as motion for a guide render is not training.

### Rokoko "6 free dance animations" pack (Jade's account, `bakeoff/free_mocap/dl/rokoko/dance6/Dancing/`)
- DancingMedium, DancingwithDrink, DoTheRobot, DoTheTwist, GentleSwayingDancing, NPC_DancingParty (`*_mixamo.fbx`: Mixamo skeleton, 30 fps, with fingers). Same converter: `fbx2skel.py` + `mixamo_smplmap.json` -> `takes/rk_<name>.take.json`.
- Licence (Rokoko terms): media productions OK; s.5.4 bans only ML/AI training; the licence lasts as long as the account exists. Raw files are not redistributed (dl/ is gitignored).
- Candidates on the fm2 page:
  - GentleSwaying / DancingMedium / NPC_DancingParty as Jade and Charlie dance options
  - DoTheTwist vs CMU Twist for Charlie
  - DoTheRobot for the bugs (noted for the battle agent; not rendered on the bug cast here)

## fm3 (2026-12-03 late): automatic foot splay / flutter QA, and what it found
Jade (page fm2): on the tripod set-down the feet "rotate outward like a butterfly stretch" then "flutter like tissue paper in the wind".
New reusable check in playthru: `qa/tools/foot_orient.py` (library `qa/playthru_qa/footorient.py`, thresholds `foot_orient` in
`qa/thresholds.json`, self-test `qa/tests/test_footorient.py`). It runs on a take (source) and on the same take retargeted onto a cast glb,
at the 30 fps render rate: SPLAY (foot vs pelvis heading), SWING (largest outward turn of a low foot within 1 s, world or vs pelvis),
FLUTTER (3rd-largest kink = second-difference angle of the foot frame inside 0.34 s: one kink is a step, repeated kinks are a rattle),
TWIST (foot vs bent knee). Profiles: `planted` (carry / set-down / plug: all graded) and `dance` (pivots are the move: flutter only, looser).
Run over the picks: `bakeoff/free_mocap/tools/fm3_foot_qa.py specs/fm3/foot_qa.json out/fm3/foot_qa` -> out/fm3/foot_qa.md.

Findings (both halves were real):
1. SOURCE (CMU 69_70, tripod A): the rear foot turns out ~50 deg against the body as the actor squats on his toes (heel up, no contact),
   and the other foot rattles +-10 deg at 600-1000 deg/s around 7.0-7.3 s (marker noise at the bottom of the squat). knee_in.py moved
   the knees, not the feet, so it could not fix this. Verdict FAIL (swing 56, flutter 8.2). Other takes pass: B 69_72, C 69_68, D 115_06,
   E Mixamo Putting Down.
2. RETARGET (all takes): the flat-foot contact blend snapped each foot flat and back whenever the contact flag flickered (600-1500 deg/s
   spikes in squats; a kicked-back foot in Mixamo Running Man spun 10000 deg/s when its yaw flipped). Fixed in playthru motion/retarget.py:
   contact-flag hysteresis (clean_flags) + flat_gate (only feet the actor already has within 15-35 deg of flat are flattened);
   `--flat_legacy` reproduces the old behaviour. The retarget now adds ~no flutter (69_72 7.3 -> 3.6, 69_68 4.7 -> 2.0, Running Man foot
   kink 113 -> 11 deg). Side effect: heel-up / pointed feet keep their mocap pitch (part of the "retarget flattens foot pitch" debt).
3. TIME-WARP: fitting a set-down 2.2x faster (fm2 in-scene trip_bc) multiplies per-frame kinks (in-scene take FAIL even with the fix):
   keep warps gentle (<= ~1.3x).
