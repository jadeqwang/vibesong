# Engine / physics options for character motion (r14, 2026-11-26)

Research only; repo untouched except this file. Companion to motion_tools_survey_2026-11-25.md (not repeated) and the parallel
measurement agent (time-warp g, foot slide, scale). Version facts from web search; marked (unverified) where I could not confirm.

## What our pipeline already has (from engine/src/core/motion)
- Rigs are three.js Object3D joint trees (voxfig buildFigure; MotionFigure in figure.js) posed by sampled clips (clips.js Pose,
  warpPhase, scaleGaitPose), with contact-interval foot locking and two-bone leg IK already present, hand IK (contacts.js), and a
  deterministic spring system (springs.js: 60 Hz fixed-step look-back re-sim from rest, pure function of (track, t)) used for bun
  pencils and guitar. So option 1 is partly built: the gap is (a) airborne-phase ballistics and contact-preserving retime, and
  (b) springs for hair/hem/hat/jacket and tuning.
- Rendering is deterministic per frame and frames may render in any order. Any physics we add must be a pure function of time,
  i.e. either baked offline to joint angles, or re-simulated from a fixed look-back like springs.js. This is the key constraint.

## Option 1: fix inside our engine
Work: (1) per-clip contact/flight segmentation (from foot height/velocity, or the existing contacts); retime ONLY grounded phases
to the beat, and keep flight phases at real-time duration (adjust by moving the takeoff/landing, or shorten a ground phase);
(2) in flight, replace root height with a parabola fitted from takeoff velocity (g scaled to the figure: g_world = 9.81 x
unit_per_metre), so hang time and apex are self-consistent; (3) root-contact consistency: pelvis horizontal speed from foot
stance (stance-foot lock already exists; add a root-velocity ceiling during contact); (4) springs.js extended to hair/hem/hat,
tuned, plus a landing "squash" (pelvis drop + knee flex proportional to impact speed) and a pre-takeoff anticipation dip;
(5) optional lightweight momentum: angular momentum smoothing of arm swing in flight.
- Fixes: gravity/hang time YES (if time-warp is the cause, this is the direct fix); foot slide YES (IK exists); momentum partly
  (ballistic root, landing impact); secondary motion YES for light parts.
- Effort: 3-5 agent days (segmentation + retime 1.5, ballistic + landing 1, springs 1, review page 0.5-1).
- Risk: low. No new deps, deterministic, keeps look. Weakness: it is kinematic; limb/torso dynamics in flight (spin rate vs
  arm extension, torque-consistent rotation) are only approximated.
- Back into renderer: native. Licence: ours.

## Option 2: JS physics in-process
- Rapier (@dimforge/rapier3d-compat; latest I could confirm 0.19.x, npm wrapper over Rust Rapier 0.29, Sept 2025; there is a
  separate `rapier3d-deterministic(-compat)` build that gives cross-platform determinism, slower). Apache-2.0. Has multibody
  joints + motors (PD-ish via joint motor stiffness/damping), good enough for ragdoll. Same-machine determinism is fine for us
  (single 3090 box, same wasm), and the wasm is integer-order-stable if we always step a fixed 1/120 s from t=0 or a look-back.
- Jolt (jolt-physics npm, JoltPhysics.js; version listings conflict 0.36-0.39 across sources, unverified). MIT. Best-in-class
  ragdoll/constraint/soft-body (cloth) quality and has a real Ragdoll + SkeletonMapper + motor-driven "ragdoll following animation"
  API (the PD-tracking use case). Deterministic natively; JS build claims to match native; cross-platform flag needs a custom
  build. Bigger API to bind, less documentation in JS.
- ammo.js (Bullet wasm): old, stale, GLUE-heavy API, zlib licence. Not recommended over the two above.
- How it would work: build a capsule/box ragdoll matching our joint tree (22 joints, masses from segment lengths), drive each
  joint with PD motors to the retimed mocap pose, give feet friction on a ground plane, root left FREE (not pinned) so it
  must balance; add a weak "helper" root force to keep it from falling over (as in DeepMimic/PHC residual force control). Run a
  fixed-step sim offline, per clip (NOT per frame), cache the baked joint quats/root to a JSON next to the clip, play back like
  mocap. That keeps determinism and frame-order independence.
- Fixes: gravity/hang time only if the sim root is free (flight becomes true ballistic, landing true impact), but then the
  character no longer follows the beat-snapped root exactly: the retimed target must be physically feasible or tracking fails
  (it will lag/fall). Foot slide: friction gives realistic stance, but PD feet on a ground plane often skate/jitter. Momentum YES.
  Secondary motion YES (springs as joints, Jolt soft-body for hem).
- Effort: 6-10 days for a stable biped tracker that does not fall on spins/jumps (tuning gains per clip; inertia of stylised
  chibi proportions differs from humans; chunky voxel feet). Rapier slightly less code, Jolt better quality.
- Risk: medium-high. PD tracking of aggressive dance with spins is an unsolved-by-hand-tuning problem; typical outcome is a
  jittery or lazy character. Hand-tuned PD humanoid trackers are exactly why PHC/DeepMimic use RL.
- Back: bake to joint angles (Pose arrays) via a node script; trivial. Licence: Apache-2.0 / MIT.

## Option 3: offline physics tracking in Python
- MuJoCo (Apache-2.0, current 3.x, pip `mujoco`, headless EGL not needed; has `mujoco.mjx` GPU path). Good deterministic CPU
  stepper, fast (thousands of steps/s for a 22-body humanoid), built-in position actuators (PD), contact solver, good for foot
  contact. Build a humanoid MJCF from our neutral skeleton (HY-Motion glb skeleton we already use in mocapB) with our segment
  lengths scaled to metres, then track.
- (a) Simple PD tracking: per-joint position actuators following the mocap target; same caveats as Option 2 but in a stronger
  solver and Python tooling (plots, optimisation). 3-5 days to get a standing/walking clip stable; dance with jumps 7+.
- (b) Trajectory optimisation / sampling (MPC-style, e.g. MuJoCo MPC / "iLQG" or CMA/CEM over actuation targets with the mocap
  as cost) per 2-3 s clip. Offline so cost is fine on a 3090 + many CPU cores. This is the realistic way to make a JUMP physically
  consistent without training an RL policy: find an actuation sequence so the sim reproduces the mocap including flight. 5-8 days.
- (c) Learned trackers PHC / PHC+ / PULSE (Meta/CMU, ICLR 2024; Isaac Gym based, PHC licence non-commercial research-style,
  needs SMPL body model files which we deliberately do not have; this repo is a music video so licence matters) and NVIDIA
  ProtoMotions (Apache-2.0; Isaac Lab/Isaac Gym/Newton backends; ships pretrained SMPL/SMPL-X trackers; heavy install, needs
  SMPL files, and retarget to its own humanoid). Pretrained trackers give very robust physically consistent output for AMASS-like
  motions; they are poor on stylised, retimed, non-human-proportioned inputs, and they ignore our beat constraints. 5-10 days,
  and the SMPL licence/file blocker. I would not start here.
- Fixes: all four (this is the principled answer) but trackers change the pose by up to several cm/degrees and still do not
  respect beat sync unless we retime ground phases first (so Option 1's retime is a prerequisite regardless).
- Back: write a joint-angle JSON (per-frame local quats on our 24 fps grid) and load it as a new clip source. Node side only
  needs a loader. Licence: MuJoCo Apache-2.0, ProtoMotions Apache-2.0 (+ SMPL licence), PHC non-commercial (check).
- Risk: medium-high; the sim-to-our-rig mapping (chibi proportions, hat/guitar masses) and balance tuning.

## Option 4: full game engine / Blender
- Godot 4 headless (MIT): has SkeletonModifier3D (4.3+), PhysicalBone3D ragdoll, SpringBoneSimulator3D (4.4+), BoneAttachment,
  retargeting via RetargetModifier3D (4.4). Jolt is the default physics in 4.4+. BUT physics in Godot is run realtime stepped;
  headless offline rendering needs `--write-movie` (Movie Maker mode, fixed fps, deterministic-ish). Cloth is weak (no built-in
  cloth; soft body is basic). We would have to rebuild the voxel look (voxel mesh vertex colours, our edge patching shader,
  lights, camera moves, ~every scene) or export baked motion. Exporting from Godot = write a script that samples bones per frame
  to JSON. Effort 8-12 days for parity; or 3-4 if only used as a physics solver for ragdoll bake, which is then just Option 2
  with a heavier tool. Risk high. Gains over Jolt-in-JS: spring bones + a retarget UI, which we mostly have.
- Unity / Unreal: Unreal has Control Rig, Chaos cloth, Physics Control (active ragdoll component), Motion Matching; Unity has
  Animation Rigging, Cloth, ragdoll. Both: licence/seat terms, GUI-heavy, Windows-centric workflows, huge install, no
  agent-friendly CLI for scripted deterministic batch render of our assets, and our voxel look and shaders must be rebuilt.
  Effort 15+ days; risk very high; no. Unreal MetaHuman/Chaos cloth is overkill for voxel statues.
- Blender (GPL; bpy headless, `blender -b`): rigid body (Bullet) with active-ragdoll-like setups is clumsy; cloth sim is good
  and deterministic-baked (pants hem, jacket tails, hair as soft body/cloth pinned to head) and exports via glTF/Alembic/shape keys.
  Useful as a cloth BAKER for pants, not for body physics. The existing pants system (r12) is already a skinned cloth mesh. Effort
  3-5 days for cloth bake of one garment; round-trip via glTF animation of vertex/bone data is lossy and doubles file sizes.
  Rigid-body character physics in Blender: not recommended (no motors in a usable way). Also useful as the glb converter we already use.
- Fixes: Godot/Unity/Unreal fix secondary motion and ragdoll but NOT the cause of "floaty" if it is retime/gravity: they would
  just play our already-warped animation. Back: bake joint transforms to JSON/glb. Licence: Godot MIT, Blender GPL (output
  free), Unity/Unreal commercial terms.

## Comparison
| option | gravity / hang | foot slide | momentum | secondary | days | risk | back-in | licence |
|---|---|---|---|---|---|---|---|---|
| 1 in-engine | yes (ballistic + ground-only retime) | yes (IK, exists) | partial | yes (springs.js) | 3-5 | low | native | ours |
| 2 Rapier/Jolt | yes if root free | maybe | yes | yes | 6-10 | med-high | baked JSON | Apache/MIT |
| 3 MuJoCo etc. | yes | yes | yes | no (rigid) | 5-10 | med-high | baked JSON | Apache (+SMPL) |
| 4 Godot/Unity/UE | not by itself | partial | yes | yes | 8-15+ | high | baked / re-render | MIT / commercial |
| 4 Blender cloth | no | no | no | cloth only | 3-5 | med | glTF bake | GPL tool |

## Recommendation
Do not adopt a game engine. The "floaty / not obeying gravity" symptom is, per Jade's own hypothesis and basic physics,
most plausibly produced by retiming flight phases (apparent g scales with k^2) plus scale and no impact response; none of
those are fixed by a physics engine that would be fed the same warped targets. Order:
1. Option 1 first, starting with the measurement-backed fix: segment flight vs contact, never warp flight, parabola-fit root
   in flight at scaled g, landing squash, extend springs.js to hair/hem/hat. Ship a source | current | corrected page with
   root-height-vs-g-parabola plots.
2. Then, if the result still reads non-physical (limb/torso dynamics in spins and jumps), a small MuJoCo experiment on ONE 2-3 s
   jump clip (PD tracking or sampling-based trajectory optimisation, free root, our segment lengths), baked back to joint angles.
   This is the only route that yields true momentum consistency; gate it on a go/no-go after 2 days.
3. Rapier/Jolt in JS only for secondary bodies (hair chains, guitar strap, hem) if springs.js proves too stiff; Jolt soft body
   for cloth. Skip ammo.js, Unity, Unreal, Godot. Blender only as an optional cloth baker.
Things that would change this: if measurement shows source-mocap g is already wrong (AI video refs are not physical), then even a
perfect physics sim reproduces the wrong thing and the right answer is ballistic correction (Option 1) or real mocap as control.
