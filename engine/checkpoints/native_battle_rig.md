# native_battle: unit RIG log (five bug DANCER proxies on one shared humanoid skeleton). Parent: native_battle.md.
Brief: DANCE_BRIEF.md + COMMON_BRIEF.md, docs/art_direction_half2_world.md 3 + 4.3. Consumers: CAST (native_battle_cast.md), FXB (native_battle_fxb.md).

## INTERFACE (read this first; stable from 15:10, changes logged below)
- Files: bakeoff/common/bugs/{ladybug,beetle,moth,caterpillar,firefly}.glb + caterpillar_seg.glb (follower segment rig),
  proportions.json (every joint rest position per bug), LICENCES.md, build/build_bugs.py (Blender 4.5, rerunnable:
  `flock /tmp/vibesong-gpu.lock /home/jade/opt/blender-4.5.17-linux-x64/blender -b --factory-startup --python build/build_bugs.py`).
- Frame: same as the cast glbs: metres, +Y up, the bug FACES +Z, its LEFT = +X, soles on y = 0, root node "Armature" at the origin,
  scale 1 (no node scale anywhere; the ladybug is the same skeleton with joint positions x 0.70/0.90 baked in).
- Height H (sole -> crown, antennae excluded): 0.90 m (ladybug 0.70). Antenna tips reach ~1.10 H.
- Rest pose: A-pose, arms 45 deg below horizontal, legs straight, feet parallel pointing +Z.
- Skeleton (one skin "Armature", identical bone list + hierarchy in all five; Mixamo names, no prefix, same as jade/max/charlie.glb):
    Hips > Spine > Spine1 > Spine2 > Neck > Head > HeadTop_End
    Head > LeftEye, RightEye (gaze: rotate the eye bone; eye meshes are separate objects weighted 100% to them)
    Head > Spring_AntennaL1 > Spring_AntennaL2, Spring_AntennaR1 > Spring_AntennaR2
    Spine2 > Left/RightShoulder > Arm > ForeArm > Hand > Hand{Thumb,Index,Middle,Ring,Pinky}{1,2,3}   (mitten mesh; finger bones exist so
             retarget.py (Hand -> HandMiddle1) and character.gd anchors (HandPinky1) work)
    Spine2 > Left/RightShoulderLag > ArmLag > ForeArmLag > HandLag   SECOND ARM PAIR: bones only, unweighted for now. Intended driver:
             copy Shoulder/Arm/ForeArm/Hand local rotations 3-4 frames (0.1-0.13 s) late at 70% amplitude (slerp from rest).
    Spine2 > Spring_WingL1 > Spring_WingL2, Spring_WingR1 > Spring_WingR2   (ladybug/beetle wing cases, moth cape wings, firefly wings)
    Hips > Spring_Tail1 > Spring_Tail2   (firefly lamp abdomen; unweighted on the others)
    Hips > Left/RightUpLeg > Leg > Foot > ToeBase > Toe_End
- retarget.py: works unchanged (bones not in its mapping, the Lag / Spring / Eye bones, are left at rest).
- character.gd: feet IK (LeftFoot/RightFoot), groove (Hips/Spine*/Neck/Head), springs (prefix Spring_) work unchanged.
- Caterpillar: caterpillar.glb = the LEAD (front segment with face, arms, first pair of feet) on the shared skeleton. caterpillar_seg.glb =
  one follower segment (ball + two little feet), its own mini skeleton with the SAME names: Hips > Spine; Hips > Left/RightUpLeg > Leg > Foot >
  ToeBase. Instance it 4x; follower i (1..4) replays the lead's Hips/Spine/leg local rotations i beats late (beat 0.405 s) and sits on the
  lead's root path i * 0.21 m behind (path-follow; Hips translation y scaled by seg hip height / lead hip height).
- Materials: glossy principled, one signature colour each; firefly lamp = emissive yellow (material "lamp") + a KHR point light "LampLight"
  parented to Spring_Tail2 (hide it if not wanted). No textures, no checker.
## 15:10 start + licence: quaternius.com UBC page = CC0 (verified on the site + itch page + License_Standard.txt in the zip); free Standard zip downloaded at $0 without account -> bakeoff/common/bugs/_raw/ubc_dl (gitignored, .gitignore '# (db)' line). Donor = UE-named skeleton (pelvis/spine_01..), renamed to Mixamo names; joint positions re-proportioned. build/build_bugs.py + build/render_check.py written; first build queued on the GPU lock.
## 15:12 built 5 bugs + caterpillar_seg (2 s, CPU only: the build does no GPU work, so it runs WITHOUT the lock; renders go under the lock; CPU previews use Cycles-CPU via BUGS_CPU=1). retarget.py UNCHANGED on beetle with CMU 141_12: scale 0.309, hips drop max 1.2 cm, stretch 0, contact slide med 0.07/0.80 cm/s, p90 0.96/0.88 cm/s, toe min 2.0 cm. Preview strip out/db_rig/prev/dance_strip.jpg reads as the twist.
## 15:12 limbs thickened, hands 0.10 / feet 0.16 (1.6x), ladybug dome + beetle horn + firefly lamp/wings enlarged. Final EEVEE (lineup, ladybug turntable, beetle 141_12 strip) queued on the GPU lock: out/db_rig/render_final.sh -> out/db_rig/sheet.jpg.
## 15:31 FINAL EEVEE renders done: out/db_rig/lineup_front.png, lineup_34.png, dance/d_*.png (beetle, CMU 141_12, 10 frames) + feet.json/feet_stats.json, sheet.jpg. Turntable re-render (fix: glTF import roots are quaternion mode) running. Feet (my crude planted heuristic incl. ramps): max drift 3.2 cm in planted runs; retarget's own contact slide p90 0.9 cm/s, ankle on contact 4.6 cm (= flat-foot ankle height).
## 15:40 DONE (handback). sheet bakeoff/godot_native/out/db_rig/sheet.jpg (lineup front + 3/4 with Jade, ladybug turntable, beetle dance strip).
OPEN: (1) bugs' heads pitch down in the 141_12 retarget (CMU posture + big head): fix per bug via glb root extras playthru_retarget
  {"rest_pitch_deg": {"Head": ..}} or the groove/gaze layer; (2) not yet loaded in Godot/character.gd (should work: same names; untested);
  (3) mouth shape key not built (lids blink/squint are); (4) Lag arms unweighted, no meshes; caterpillar follower driver = FXB/CAST;
  (5) firefly LampLight in the glb (KHR punctual) - hide if unwanted; (6) "buggy" graphite state / checker patch not built (proxy colours only).
