# bakeoff QA: automatic "uncanny motion" checks

Goal: nobody has to spot motion glitches by eye. Any engine (our three.js voxel engine, Godot, ...) writes its evaluated poses in
**bakeoff-pose-v1** and `check.py` turns them into a PASS / WARN / FAIL table.

```
.venv/bin/python bakeoff/qa/check.py <file.pose.json> [--from T0 --to T1] [--out bakeoff/qa/out/name]   # -> name.md + name.json
.venv/bin/python bakeoff/qa/check.py --compare out/a.json out/b.json --out out/compare                   # side-by-side table
bakeoff/qa/run_engine.sh            # engine dumps (both configs) -> pose files -> reports (about 2 min total)
```
Engine side: `tools/dump_engine.mjs` (puppeteer, GPU draw stubbed; no engine edits) -> `tools/convert_engine.py`.
Outputs: `out/current.{md,json}`, `out/r15_v2.{md,json}`, `out/compare.md`. Dumps: `dumps/` (raw_*.json.gz + *.pose.json/.npz).

---------------------------------------------------------------------------------------------------------------------------------
## Format: bakeoff-pose-v1

One JSON file (optionally `.json.gz`). **Any array may be written inline** (nested lists, `null` = missing/NaN) **or** as
`{"$npz": "<key>"}`, a reference into a sidecar `.npz` named by the top-level field `"npz"` (path relative to the JSON).
A Godot dumper can simply write everything inline.

Conventions: metres, **+Y up**, right-handed (glTF / three.js / Godot), one shared world frame for everything in the file,
times in **song seconds** (the same clock as the music; 82.0 = 82 s into the song).

### top level
| field | type | meaning |
|---|---|---|
| `format` | `"bakeoff-pose-v1"` | required |
| `source` | string | engine / exporter description |
| `config` | string | label shown in reports (e.g. `godot_v1`) |
| `units`, `up`, `handedness`, `time` | `"m"`, `"+Y"`, `"right"`, `"song seconds"` | informative |
| `ground_y` | float | height of the (flat) ground the characters walk on; optional (else estimated from the lowest joints) |
| `cuts` | [float] | optional: times of camera / scene cuts where characters may teleport (also auto-detected: whole body > 0.5 m in one sample) |
| `characters` | {id: Character} | `jade`, `max`, `charlie` for the bake-off |
| `props` | {id: Prop} | optional, e.g. `guitar_max` |
| `cameras` | {id: Camera} | optional (`show`, `trio`) |
| `npz` | string | optional sidecar file name |

### Character
| field | type | meaning |
|---|---|---|
| `joints` | [J] names | **Mixamo names without prefix** (list below) + optional `Spring_*` |
| `parents` | [J] name or null | parent joint of each joint (Hips: null) |
| `t` | [T] | sample times, strictly increasing, constant rate. **Use 120 Hz** (60 Hz minimum; at 30 Hz fast limbs/strums look like pops) |
| `pos` | [T][J][3] | joint WORLD positions (the joint/bone head). Whole row null = character absent at that sample |
| `height_m` | float | standing crown height (optional; else p90 of HeadTop_End over the clip) |
| `radii` | {bone: m} | optional capsule radius per bone (else estimated from surface points, else defaults = fraction of height) |
| `ground_y` | float | optional per-character override |
| `surface` | Surface | optional but **strongly recommended** (geometry checks need it) |
| `extra` | object | free |

**Joints.** Required: `Hips, Spine, Spine2, Neck, Head, {Left,Right}{Arm, ForeArm, Hand, UpLeg, Leg, Foot, ToeBase}`.
Recommended: `Spine1, HeadTop_End, {Left,Right}{Shoulder, HandMiddle1, Toe_End}` (missing ones are reported, checks fall back).
Optional extras: Mixamo finger bones, `Spring_*` chains (ignored by most checks).

**Bones / capsules.** Bone `X` = segment from joint X to its primary child (bone named by its head, as in glTF/Godot):
Hips->Spine, Spine->Spine1->Spine2->Neck->Head->HeadTop_End, Shoulder->Arm->ForeArm->Hand->HandMiddle1,
UpLeg->Leg->Foot->ToeBase->Toe_End. (No HandMiddle1: the hand capsule is 8 cm along the forearm direction.)

### Surface (per character; also used for props)
| field | type | meaning |
|---|---|---|
| `labels` | [P] | owning bone of each point (= bone with the largest skin weight; rigid parts: their bone). Props: any string |
| `colors` | [P][3] uint8 | **sRGB** display colour of the surface at the point (albedo; lighting/AO ok) |
| `t` | [S] | sample times (may be lower rate than the joints, 30 fps is fine) |
| `pos` | [S][P][3] | WORLD positions; null = point hidden/absent at that sample (e.g. mesh variant swapped out) |
| `groups` | [P] | optional mesh/part name per point |

Sampling: ~2-5k points per character, roughly uniform over the visible surface, >= 100 per hand. The engine dumper uses quad centres
of the voxel meshes (rigid parts: mesh matrixWorld x local centre; skinned pants: GPU-equivalent skinning on the CPU).
A Godot dumper should sample the **skinned** mesh (e.g. `MeshDataTool` / `ArrayMesh` vertices, skinned on the CPU with the
skeleton's global bone poses, or read back the deformed mesh), pick a fixed random vertex subset once, and keep the same subset
every frame.

### Prop
| field | type | meaning |
|---|---|---|
| `kind` | string | `guitar` |
| `owner` | character id or null | who carries it |
| `t` | [T] | sample times (same as the owner's joints recommended) |
| `visible` | [T] bool | optional |
| `points` | `{names: [K], pos: [T][K][3]}` | named world points. Guitar: `grip_neck, grip_body, strum, strap_top, strap_bottom` (the shared-spec empties) + `body_bottom, body_top, headstock_end` |
| `capsules` | [{name, a, b, radius}] | segments between named points (guitar: `neck` body_top->headstock_end, `body_core`) |
| `grips` | {hand joint: [point names]} | where that hand may touch/penetrate the prop: `{"LeftHand": ["grip_neck"], "RightHand": ["strum", "grip_body"]}` |
| `grip_radius_m` | float | default 0.12: hand within this distance of an allowed grip point = allowed contact |
| `surface` | Surface | surface samples of the prop (labels free) |

### Camera
`t [C]`, `pos [C][3]` (camera centre), `quat [C][4]` (x, y, z, w world rotation; the camera looks down its local **-Z** with +Y up,
like three.js / glTF / Godot Camera3D), `fov_y_deg [C]` (vertical), `aspect` (scalar or [C]), `near`, `far`.

---------------------------------------------------------------------------------------------------------------------------------
## Checks and thresholds (check.py `TH`, values are WARN / FAIL)

Capsule radii for penetration tests: `0.7 x radius`, radius capped at 1.25 x the anatomical default (loose clothing is not body).
Every check reports counts, worst value and its time; the markdown has a summary table + details, the JSON everything.

**(a) integrity + geometry**
- missing required joints -> FAIL; NaN in a required joint while the character is present -> FAIL.
- bone length change (max-min)/median over the clip: 3% / 8%.
- detached geometry: surface points whose median distance to their own (or an adjacent) bone axis exceeds radius + 0.10 m: 5 / 20 points.
- skin stretch: per-point variation of that distance over time: 0.04 / 0.08 m (rigid parts: 0; broken skin weights: large).
- **stray limbs** (baked hands/forearms): skin-coloured clusters (HSV skin band AND within 0.07 chroma of the character's own hand
  skin; cluster link 5 cm, >= 6 points) on torso bones (Hips, Spine*, Shoulder) and on carried props. Explained if: at the neckline
  (< 6 cm outside the Neck capsule), flush with the surrounding surface (protrusion p75 < 3 cm: bare midriff, V-neck), covered by a real
  arm in >= 80% of frames, or (props) > 25% of the prop / > 25 cm long (skin-toned wood trim). Unexplained cluster extent: 0.04 / 0.07 m.
  Limitation: a prop painted in exactly the owner's skin colour (Max's Strat) cannot be checked by colour.

**(b) interpenetration**
- self: forearm/hand vs own torso capsules, leg vs leg (thighs at the pelvis excluded): 0.03 / 0.06 m.
- character vs character: all bone capsules (60 Hz common grid) and surface points inside the other's core capsules
  (3rd deepest point per frame, so single stray points do not count): 0.02 / 0.05 m. Also reports min hips distance.
- props: hand/forearm through the prop away from its grips 0.015 / 0.03 m; prop through its owner's torso/thighs 0.04 / 0.08 m
  (a strapped guitar rests on the body); prop through another character 0.02 / 0.05 m.

**(c) feet** - sole height = lowest foot/toe surface point (else joints vs their planted height); contact = sole < 2.5 cm and pivot
speed < 0.5 m/s for >= 0.1 s (2 samples trimmed at each end); pivot speed = min(heel=Foot, toe=ToeBase) horizontal speed.
- slide per contact (integral of pivot speed): 2 / 5 cm; median planted speed over all contacts: 5 / 10 cm/s.
- hover (stationary foot, >= 0.15 s, sole above ground): 0.02 / 0.04 m; sink below ground: 0.02 / 0.04 m.

**(d) pops** - per joint and sample: the step into the sample must differ from BOTH neighbouring steps (a position discontinuity;
an impact/landing only changes velocity and is not a pop): `min(|d_k - d_k-1|, |d_k - d_k+1|)`.
- Hips: 2 / 4 cm + 30 m/s^2 x dt^2; other joints: 4 / 8 cm + 150 m/s^2 x dt^2. Events within 2 samples are merged.
- pelvis acceleration on the 30 fps grid: 50 / 100 m/s^2. Also reported: max pelvis step per sample / per 30 fps frame.

**(e) gravity** - airborne = both soles > 4 cm for >= 0.1 s; fit a parabola to the COM height (segment-mass model, de Leva weights)
over the tight window (both soles > 7 cm, >= 0.12 s): |g - 9.81| / 9.81: 15% / 35%. Pelvis g and apex rise also reported.

**(f) joint angles** (positions only, so rest-pose independent)
- elbow flexion (0 = straight): 150 / 165 deg. Elbow bent backward: the forearm's bend direction vs the anatomical neutral
  (torso forward carried by the minimal rotation from "arm hanging" to the actual upper-arm direction), only when flexed > 15 deg and
  the arm is not overhead: 135 / 160 deg (humeral rotation covers up to ~110).
- knee flexion: 155 / 170 deg; knee bent backward (shank swings forward of the thigh, vs the pelvis forward carried by the thigh,
  > 120 deg off): angle 5 / 12 deg.
- wrist (forearm vs Hand->HandMiddle1): 80 / 100 deg. Neck (Spine2->Neck vs Neck->HeadTop_End): 60 / 80 deg.
- spine bend (Hips->Spine vs Spine->Neck): 50 / 75 deg; spine twist (hip line vs shoulder line about the chest axis): 60 / 80 deg.

---------------------------------------------------------------------------------------------------------------------------------
## What a Godot (or other) dumper must include
1. All three heroes, Mixamo joint world positions at **120 Hz** over 81.4-86.385 (song time; stop at the 86.385 cut), `parents`, `height_m`.
   Include `HandMiddle1`, `HeadTop_End`, `Toe_End`, `Shoulder` (the angle and capsule checks use them).
2. Surface samples per character (skinned!) with bone labels + sRGB colours at >= 30 fps: without them the stray-limb, detached-geometry
   and surface penetration checks are skipped (reported as such).
3. Guitars as props with the five spec empties + `body_bottom/body_top/headstock_end`, `capsules`, `grips`, and surface samples.
4. Same world frame as `bakeoff/common/scene_82_86.json` (engine world / 44.375, +Y up, ground y = 0), so cameras and positions line up.
5. Optional: `cameras` (the show/trio camera actually used), `cuts`.

---------------------------------------------------------------------------------------------------------------------------------
## bakeoff/common/scene_82_86.json (bakeoff-scene-v1, written by tools/convert_engine.py --scene)
`range_s`, `camera_fps` 30, `engine_units_per_m` 44.375 (Jade's crown 71 u = 1.60 m), `world_frame` (engine world / 44.375, no offset),
`ground_y_m` (~0), `causeway` (road along world +X at z 0, top y 0, `half_width_m` 0.54, `lane_limit_m` 0.47, `segments` with x0/x1 m and
raise times), `heroes.<id>` (`height_m`, `present_from_s`, `hips_xz_30fps` [[t, x, z]], `hips_y_median_m`, engine variants),
`cameras.show` / `cameras.trio` (per 30 fps frame: `t`, `pos`, `quat_xyzw`, `fov_y_deg`, `aspect`, `near`, `far`; same convention as above)
for the reference config r15_v2, and `cameras_by_config.current` (the show camera differs: r15 widens the orbit 83.0-83.85).
The trio camera replays engine/out/dev/motion_r15/trio.mjs including its smoothing under the `--mblur 8 --shutter 0.33` call sequence
(= the trio_*.mp4 clips); before all three heroes are visible (81.625) it equals the show camera.

## Engine notes
- engine u -> m: 44.375 u/m. Jade 1.61 m, Max 1.59 m, Charlie 1.56-1.58 m (p90 crown incl. hair/cap).
- Mixamo mapping: legs->Hips, chest(waist pivot)->Spine, head(neck pivot)->Neck, shoulderX->XArm, elbowX->XForeArm, wristX->XHand,
  handX (grip/palm point)->XHandMiddle1, hipX->XUpLeg, kneeX->XLeg, ankleX->XFoot, toeX->XToeBase, bun/cap/hairBack/hairTop/hemX->Spring_*.
  Synthesised as fixed points of the rigid r10 parts: Spine1/Spine2 (1/3, 2/3 waist->neck), Shoulder (clavicle), Head (30% neck->crown),
  HeadTop_End (head part top), Toe_End (toe part tip).
- engine vertex colours are linear (x AO); the converter writes sRGB.
- Charlie is two figures (`charlie` / `charlie_nohat`) swapped at the hat throws; the pose file merges them (hidden points = null).

**(h) mesh integrity** (`mesh_qa.py`, hooked into check.py; reads `bakeoff/common/characters/<id>.glb` + `anim/<id>_*_song.glb`):
welded open boundary loops >= 1 cm (holes = see-through) WARN 1 / FAIL 3; flipped-winding and non-manifold edges 1 / 50; skinned
(song clip, CPU LBS, 30 samples) strand edges (> 3x rest and > +3 cm) 20 / 200, plus the worst hole perimeter after skinning.
Standalone: `.venv/bin/python bakeoff/qa/mesh_qa.py [hero.glb ...]`.
