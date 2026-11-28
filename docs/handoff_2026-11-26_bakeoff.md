# Handoff 2026-11-26: Godot bake-off → guitar-hands + Jade-thigh fix list

Follows docs/handoff_2026-11-26_r15.md. Nothing committed. Review pages LOCAL only, never publish.

## Where we are
- Arms diagnosis (engine/checkpoints/arms_r16.md): stray arms on Max/Charlie were in the r10 ASSETS (old arms fused into
  torso/pelvis/guitar by the voxel segmentation), not the animation code.
- Godot test (engine/checkpoints/bakeoff_godot.md; page docs/pages/bakeoff_local/index.html): rebuilt skinned glTF cast
  (bakeoff/common/characters), Blender retarget (bakeoff/common/tools), Godot 4.7.2 scene (bakeoff/godot, scripts/hero.gd),
  automatic uncanny-motion QA usable on any render (bakeoff/qa, check.py, run_engine.sh). fal $1.24.
- Coordinator recommendation (not yet decided by Jade): keep our engine for the look; import the glTF cast + retarget + QA.
  Full Godot port of the second half estimated ~30-55 agent-days.

## Jade's verdict on the Godot test (2026-11-26)
- Walking and gravity are "a lot better". Jade's movements pretty good.
- Jade: part of her THIGH IS SEE-THROUGH.
- Max and Charlie walk decently, BUT Max's arms CLIP THROUGH the guitar, and Charlie's hands STICK OUT STRAIGHT in front of
  him with no relationship to the guitar.
- She asked for the work list only; DON'T BUILD YET.

## Likely causes (from hero.gd / bakeoff_godot.md; confirm with step 0)
- Jade thigh: her source mesh had the hands fused into the trouser pockets. rig.py cuts the arm free and DELETES the faces bridging
  arm and body, which leaves open holes in the trousers that show when the arms swing.
- Guitar hands: hero.gd `_guitar_and_hands` only moves the WRIST (TwoBoneIK3D end = Hand bone) to the guitar grip point.
  - The palm/fingers are not aimed at the neck or strings, and the finger bones are never posed (mittens).
  - The elbow poles are generic, and nothing stops a forearm from passing through the guitar body.
  - The guitar is placed from a fixed chest offset (neck tilted 25-30 deg forward), not hung from a strap against the body,
    so the grip points can sit out of reach. That would give Charlie's straight arms: TwoBoneIK3D at full extension.
  - Charlie's source take has the fretting hand hanging at the hip, so for him the IK has to do all the work.

## Work items (in order)
0. **QA first, so this never needs eyeballing again.** Add guitar checks to bakeoff/qa/check.py, flagged per frame:
   - hand-on-grip distance (fretting palm to neck, strumming palm to the strum zone);
   - forearm/hand capsule vs guitar capsule penetration;
   - arm fully straight (IK out of reach);
   - palm orientation vs the strings.
   Run it on the current Godot v2 to confirm the causes above.
1. **Hang the guitar like a real player.** Strap from the left shoulder to the strap button. Body resting against the belly and
   right hip, neck at about 10-20 deg up, top facing out. Solve the placement against the torso surface (no penetration) and
   follow the torso with the existing lag spring. Add a visible strap mesh.
2. **Fix the hand targets and orientation.**
   - The IK target is the palm/grip contact, not the wrist: offset by the hand length along the hand's axis.
   - Set the hand ROTATION each frame:
     - fretting palm wraps under the neck, thumb behind it;
     - strumming hand above the strings with the wrist relaxed.
   - Keep the wrists inside the existing QA angle limits.
3. **Elbow poles and clearance.**
   - Fretting elbow down and slightly back.
   - The strumming FOREARM RESTS ON THE UPPER BOUT (over the top edge of the body), elbow above and behind it. That
     removes Max's clip.
   - If the capsule check still hits, nudge the pole/elbow until it clears. Push the elbow, never the hand off its grip.
4. **Fingers.**
   - Pose the 30 finger bones: a chord shape on the neck (shifting on chord changes) and a loose pick grip.
   - Fix the mitten meshes so fingers separate, at least the thumb and the finger block; full fingers if the remesh allows.
   - Check the hands at the close-up camera.
5. **Strum motion.**
   - The strum comes from the forearm rotating and the wrist flicking, timed to the clip's strum rhythm
     (engine/out/dev/walk_mix/takes/strum.json).
   - The whole arm should not translate.
   - The fretting hand slides along the neck only on chord changes.
6. **Charlie's hat throw (84.68-85.32).** The cap actually leaves his head, the strumming hand comes off the guitar and goes back,
   blended with IK weight. This item depends on 2.
7. **Jade's thigh.** Close the holes left by the pocket cut in Blender: fill or bridge the boundary loops, smooth, give the
   patch trouser weights (UpLeg/Hips), and project the trouser texture over it. Same check for any other cut seams on all
   three (Max/Charlie elbows and sides). Add a QA check for open mesh boundaries / see-through faces after skinning.
8. **Likeness (open, separate).** The Max/Charlie faces changed in the rebuild. Project the approved r10 faces onto the new
   heads, as texfix_jade.py did for Jade.
9. Re-render (bakeoff/godot/render.sh), run QA, and add a v2 column to the local page (abswitch, cache-bust, version label).

Items 0-5 and 7 carry over unchanged if we keep our engine and import the glTF cast: the guitar logic would move from hero.gd
into our engine's figure code, and the same QA judges both.

## Not yet decided by Jade
- Godot port vs keep our engine + import the glTF cast (coordinator recommends the latter).
- Unity/Unreal deferred. Jade has a new hard drive to install later (Unreal needs ~60-100 GB; ~77 GB free now).
