# concepts_build_r12_bugs: the five stationery bugs (Pin, Clip, Nib, Link, Bulb) on the proxy dancer skeleton
Brief: coordinating build agent, from docs/art_direction_half2_world.md 10.2/10.3/11 + docs/decisions.md (concepts-r2 2026-12-03).
Out dir: bakeoff/common/bugs/stationery/ (build/, out/ gitignored, _dl/ gitignored).

- 23:31 start. build_bugs.py: only change = final 'main()' wrapped in 'if __name__ == "__main__":' (Blender --python runs scripts as __main__: verified with a 1-line probe printing NAME_IS __main__), so its own behaviour is identical and it is importable. Proxy glbs untouched.
- 23:31 Measured the dbb anims: Neck/Head local rotations vs rest reach 22-26 deg each (ab clips; 10 deg in d clips), Spine2 = 0, Spine/Spine1 ~10 deg. Anything weighted to Head-children (eye bones, antennae) on a body rigid to Spine2 would drift by up to ~50 deg of head pitch => decision: googly eye shell + white rigid to Spine2; pupil on the eye bone (rolls); consumer should mute Neck/Head rotation tracks for these bugs (glb root extras stationery.mute_rotation_bones). Measured drift reported in the verify step.
- 23:43 build_stationery.py written + run (CPU, ~3 s for all 10 glbs + 5 follower glbs). Skeleton check (build/check_skeleton.py -> out/skeleton_check.json): ALL PASS, every pair bit-identical (joint set+order 75/75, parents, local TRS, world rest, inverse binds: max diff 0.0) vs proxy glbs AND vs the dbb_*_ab anim glbs; link_seg_* vs caterpillar_seg 10/10 joints identical. Library check: Poly Haven stationery_supplies + lightbulb_01 downloaded (CC0) to _dl/, NOT used: both textures carry printed brand text ('Lumen', 'HB', brand names) = violates no-text rule; geometry too low-poly for a 0.9 m hero / lightbulb_01 is an A19 household bulb, not a fairy-light globe. All five hand-modelled (exact simple shapes). CPU previews out/render_cpu/.
- 23:48 verify_anim.py (Blender CPU; imports each new glb + dbb_<proxy>_ab/_d, assigns the action, 10 frames per clip, both states, Neck/Head muted vs raw) -> out/anim_check.json. Muted: rigid body shear <= 0.004 mm, pupil drift vs body <= 0.0003 R, foot-frame drift of Foot-weighted verts <= 0.7 mm, wire max edge-length change <= 10 mm (knee/shoulder noodle bends). RAW (Neck/Head not muted): pupils drift up to 3.6 eye radii off the eye (=> the consumer MUST drop Neck/Head rotation tracks for these bugs; flag in Armature extras 'stationery'.mute_rotation_bones). Fixed on the way: wire weights now parametrised by each tube vertex's own centreline arc length (attribute wire_s, stripped before export) - projecting on the joint polyline tore the wire at corners (34x edge stretch); Clip/Bulb arm roots re-routed to avoid hairpin bends.
- 23:51 CPU previews iterated (googly dome black-based alpha 0.30 so pupils read black; Nib hex turned flat-face-front; Pin dome enlarged/lowered; thicker wires + bigger map pins; shavings frilled with ring bands; Bulb glow core; drawer glass dark). Dance strip in out/render_cpu/dance_sheet.jpg shows rigid lean, noodle legs, shoes attached. Starting the ONE GPU-lock EEVEE hold: render_stationery.py --mode eevee --what all.

## INTERFACE (stationery bugs, 2026-12-03 night)
- Files (bakeoff/common/bugs/stationery/): pin.glb, clip.glb, nib.glb, link.glb, bulb.glb (befriended) + <name>_drawer.glb (graphite
  dust + fault_*); link_seg_1..4.glb (follower link: yellow, orange, pink, purple) + link_seg_drawer.glb (plain steel); stationery.json
  (objects, verts, materials, notes per file). Proxy glbs in bakeoff/common/bugs/*.glb untouched.
- Rebuild (CPU, ~3 s, no lock): /home/jade/opt/blender-4.5.17-linux-x64/blender -b --factory-startup --python
  bakeoff/common/bugs/stationery/build/build_stationery.py [-- --only pin,clip --state friend|drawer|both --blend]
- Skeleton = proxy skeleton, bit-identical (build/check_skeleton.py): pin->ladybug (x0.70/0.90), clip->beetle, nib->moth,
  link->caterpillar, bulb->firefly; link_seg_*->caterpillar_seg. Use the existing cast configs/anims, swap only "model".
- Node layout per glb: Armature (root; extras.stationery = JSON {bug, state, proxy, anims, mute_rotation_bones: [Neck, Head]}) with
  skinned meshes: body (hero object rigid on Spine2 + wire limbs + map-pin hands + cap-eraser shoes + mouth), eye_L/eye_R (googly
  white disc + clear dome, rigid Spine2), pupil_L/pupil_R (black disc, 100% LeftEye/RightEye), extras per bug below, fault_* (drawer).
- MUST: drop Neck + Head rotation tracks for all five (no neck; head motion would pull eyes/antennae/handles off the rigid body:
  measured up to 3.6 eye radii). Gaze/googly roll = rotate LeftEye/RightEye: roll about the bone's own axis (+Z, forward) spins the
  pupil round the eye; yaw/pitch slides it.
- Wire limbs: Arm/ForeArm/Hand and UpLeg/Leg/Foot chains, cross-faded over 3-10 cm at each joint (noodle bends); leg wire top and
  arm wire root sit inside the body on Spine2/Shoulder. Hands: map pin ball + steel stub on Hand. Shoes: pink pencil-cap eraser
  (open sleeve at the heel, wedge toe), soles at y = 0, Foot/ToeBase.
- Spring_ chains used: Clip handle_L/handle_R on Spring_AntennaL1/L2 & R1/R2 (base stays on Spine2 so the wire flexes);
  Nib antennae on Spring_Antenna*, shaving wings on Spring_Wing*1/2; Bulb paper wings on Spring_Wing*1, cable tail on Spring_Tail1/2.
  Pin and Link use none (their Spring/Lag bones stay unweighted).
- Bulb: material "lamp" = filament (emissive 40 befriended, 0 drawer), "lamp_glow" = alpha emissive core (befriended only),
  KHR point light "LampLight" parented to Spine2 at the globe centre (4 W befriended; 0 W drawer, for a flicker driver).
  Glass = alpha BLEND + high specular (Godot does not import KHR_materials_transmission), "bulb_glass".
- Drawer state = same material names, graphite-dusted values (desaturated, greyed, rougher, metal x0.45, emission 0) + faults:
  Pin fault_dot_slid + fault_dot_trail + fault_reinforcement_ring; Clip handles jammed crossed (27 deg) + fault_rubber_band
  (50/50 on Spring_AntennaL1/R1); Nib snapped top (in body) + fault_splinters + fault_lead_fragment, wings limp; Link plain steel +
  fault_clip_hook_0/1 (Spine2), fault_clip_shinL/shinR/ankleL (Leg bones), fault_clip_tangle (spans both shins, halves on
  LeftLeg/RightLeg: stretches when the legs split); Bulb fault_loose_bulb (bulb + its face tilted 13 deg, lifted 14 mm),
  fault_frayed_copper (Spring_Tail2), pupils rolled apart in every drawer glb.
- 23:55 Godot 4.7.2 headless import check (out/godot_check/, no GPU): bulb/clip_drawer/link_seg_1 import with 75/75/10 skeleton bones; BLEND materials come in as transparency=ALPHA_DEPTH_PRE_PASS with their alpha (bulb_glass 0.30, googly_dome 0.30, tracing_paper 0.45); 'lamp' emission on; LampLight imports as OmniLight energy 217 (exporter W->cd), shadow off (proxy firefly had the same pattern at 3 W) - scale it down in the scene. EEVEE render queued on the GPU lock (queue ~7 deep: jade_r12 Godot, hair, desk, drawn...).
- 00:00 Mouths enlarged ~1.3x; rebuilt; skeleton ALL PASS again; anim_check re-run (muted: shear 0.0036 mm, pupil 0.0003 R, foot 0.69 mm, wire edge dl 10.2 mm; raw pupils 3.1 R). Link side view (out/render_cpu/link_side_friend.png) reads as a hooked chain. LICENCES.md written (no library model used; Poly Haven candidates rejected for printed text). Waiting on the GPU lock for the EEVEE batch.
- 00:03 EEVEE hold 1 done (11 min incl. queue). Found: cap-eraser shoes were inside-out (recalc_face_normals fails on the sleeve) -> dark backfaces in EEVEE (would also cull wrong in Godot). Fix: new_obj flips any closed manifold mesh with negative signed volume. Rebuilt, skeleton ALL PASS. Hold 2 (final) queued.
- 00:13 DONE. EEVEE hold 2 (final): out/render/ (lineup_{friend,drawer}_{front,34}.png, close_<bug>.png befriended|drawer, turntable_lineup.mp4 4 s, dance_{clip,nib}_00..09.png with Neck/Head muted) + contact sheet out/stationery_sheet.jpg (build/sheet.py). Hold 1 (inside-out shoes) kept in out/render_hold1/. Known issues: see handback (head-track mute required; LampLight energy; fault_clip_tangle stretches; Clip sides open/hollow by design; spring bones untested in Godot sim; no per-surface dust mask, dust is a material swap).
