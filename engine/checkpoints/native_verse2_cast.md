# native_verse2_cast: unit CAST of the verse-2 native port (smooth band 94.2333-107.15). Started 2026-12-02 21:22.
Parent log: engine/checkpoints/native_verse2.md. Route (Jade-approved interim): engine final-skeleton dump -> retarget, new segments
after drop_a2, swappable per segment (cast/motion_sources.json). $0, no commits. Don't touch character assets / motion_canon / hand_prop.gd.

## 21:22 start: read parent log, native_drop_a2_cast.md, smooth_cast_act3.md, native_drop_a2_jade.md, round-8 handoff, motion canon doc, decisions.

## 21:25 survey
- Engine times (talos_plan.js R2 / R2_5 / RB5, verse2_r5.js): vault 94.42-94.889; Charlie throw 94.97 / hatDown 95.06 / on 95.16 / boing
  95.255 / land 95.6 / caught 95.8 (hatless figure charlieNH while 94.82-95.8); Max stomp on the lift 95.831, lift jerks 95.9-96.18,
  free 96.26, hop off 96.613; poke reach 96.02 / hit 96.2 / done 96.34 (press on the housing cog top, fist); Max e-test 100.2-100.62,
  step 100.66; Charlie ducks 100.72-101.0. Room B: plug press tHit 101.28 (amp on 101.36), nod 102.8, Charlie points 102.78-103.06 then
  walks to the plate (on it 103.45), pickup = jade clip 'pickup' t0+0.22, carry until the plant, PLANT 104.7 (RB5.T.plant; verified
  in master frames f0311-f0316: the tripod comes down at ~104.6-104.7; the "beat 248 103.988" in the brief / scene comment is stale),
  right hand on the tripod leg to 105.7, left to plant+0.32; cap pull 105.2 (+0.06), spare cap on the plate 105.52, tip 105.68;
  crossing from 105.75 (Max 105.8, Charlie 106.25).
- Master FP (f0283-f0316): Jade's voxel fists hold the pencils WHILE carrying (left fist + blue pencil in the lower third, the tripod
  head dark/close at right) -> keep the pencils in the fists during the carry (decision below).
- dump_skel.mjs (v2cast): + room props per sample (tripod legs/feet, amp jack, housing cog). r10_skel.py (v2cast): per-foot ground by
  sample time: deckA5 < 94.2 (drop unchanged), groundR2 (terrace 44, lift pad 11.6 + liftY(t)) to 101.0, groundB (bridge lane 11.5) after.
- Dumps queued on the GPU lock (12 jobs ahead): skel/v2_room2.json 94.204-100.996, skel/v2_roomB.json 101.0-107.2.

## 21:32 built (waiting on the Room B dump in the GPU-lock queue)
- skel/v2_room2.json done (815 samples, 5 s; Charlie: charlie 698 / charlie_nohat 117 samples = the hatless window). takes + anim
  v2_room2_* built (tools/build_seg.sh v2_room2, default despike). Retarget hips drop max: jade 9.6 / max 6.8 / charlie 15.5 cm (check QA).
- tools/v2_cast.py (NEW): verse-2 layers/windows/anchors + the CANONICAL-LOCOMOTION SWAP LIST in its header; make_cast.py (v2cast):
  SEGS default + v2_room2 (hard switch inside dance.s1) + v2_roomB (from 101.0, the C4->F cut); drop windows that ran to 999 stop at
  93.6 (inside the insert: t < 93.0 unchanged); Max strokes + Room B playing window 101.30-105.78.
- playthru (generic): character/hide_bones.gd NEW (first-person body hiding: skin binds of listed bones scaled to ~0 in windows, own
  Skin copy; arms/hands/props stay); 1 marked line in character.gd "# (hide_bones)"; reach.gd "(track_frame)": track targets may carry
  per-sample d / n (a hand on a moving object: the carried tripod leg).
- godot_native/tools/act3_cast_dump.gd (v2cast): --props_out = hand-held prop holders (tip end) + reach palm frames per sample.
- tools/v2_tip.py: graphite tip in the right palm frame -> cast/v2_poke_tip.json (the poke aims the PALM so the TIP lands on the cog).
- Drop-identity baseline: cast_base/ (= pre-v2 configs, temporary) QA run qa_v2base (current playthru) to compare after the v2 merge.
- COORDINATION (W / FX): the tripod is placed by W from the engine (hero_tracks s.tp, the engine tripod hangs off the ENGINE eye in the
  carry); Jade's hands reach the same engine leg points (my skel dump props == W's), so hands and tripod agree. Free caps (FX): Room 2
  Charlie's cap is in his right hand 94.82-94.97 (worn_prop held), FX owns it 94.97-95.8 (external: hidden by the cast), caught in his
  right hand 95.8 (FX lands it on anchor hand_r), cast shows it held 95.8-96.02, back on his head 96.02. Room B: the worn cap stays on
  the head (cast); the SPARE cap (cap2) is FX's from 105.24 (on anchor hand_r) to the plate (105.52, palm presses it down there).

## 21:36 Room B dump + all segments; coordinator add-ons (treadmill table, gaze)
- skel/v2_roomB.json (745 samples, props amp + tripod); takes/anim v2_roomB_* (hips drop max jade 7.7 / max 9.3 / charlie 6.6 cm).
- make_cast.py -> cast/*.json: 4 segments per hero (drop_a1, drop_a2, v2_room2 from 94.208, v2_roomB from 101.0), active to 107.2.
  Jade layers: reach R (poke, carry, plant), reach L (carry, plant), hide_bones (FP), hand_prop (fragment), prop_pin R/L (pencils
  pinned along the tripod legs, playthru character/prop_pin.gd NEW, 1 marked line in character.gd "# (prop_pin)").
- PENCILS DURING THE TRIPOD CARRY (decision): they stay in her fists (as the master's voxel fists, f0283-f0310), each lying ALONG the
  leg that hand grips (right = pink/graphite on leg 1, left = blue on leg 2), between palm and leg, cap up; fingers close round
  leg + pencil (prop_pin overrides hand_prop's placement + curls 103.24-104.66 carry, plant: right to 105.7, left to 105.02).
- TREADMILL TABLE (tools/v2_gait.py on the v2 takes; strikes = contact starts; natural step = rough walk/run step at that cadence):
  | seg | hero | t0 | t1 | strikes | cadence spm | root m/s | step m | natural step m | foot/root | flag |
  |---|---|---|---|---|---|---|---|---|---|---|
  | v2_room2 | jade | 96.87 | 100.62 | 9 | 128 | 1.38 | 0.65 | 0.78 | 5.0 | ok (foot-speed spikes) |
  | v2_room2 | max | 94.82 | 95.83 | 5 | 238 | 0.97 | 0.24 | 1.74 | 7.1 | TREADMILL |
  | v2_room2 | max | 96.69 | 100.68 | 13 | 181 | 0.87 | 0.29 | 1.23 | 8.6 | TREADMILL |
  | v2_room2 | charlie | 94.49 | 95.61 | 6 | 269 | 2.03 | 0.45 | 2.02 | 3.9 | TREADMILL |
  | v2_room2 | charlie | 97.22 | 100.82 | 10 | 150 | 1.37 | 0.55 | 0.95 | 5.2 | short |
  | v2_roomB | jade | 104.48 | 104.97 | 3 | 244 | 0.5 | 0.12 | 1.8 | 6.0 | TREADMILL |
  | v2_roomB | jade | 106.14 | 107.11 | 4 | 186 | 3.21 | 1.04 | 1.28 | 3.0 | ok |
  | v2_roomB | max | 101.44 | 102.41 | 4 | 186 | 0.61 | 0.2 | 1.28 | 5.5 | TREADMILL |
  | v2_roomB | max | 106.22 | 106.96 | 3 | 164 | 2.81 | 1.03 | 1.07 | 2.7 | ok |
  | v2_roomB | charlie | 103.39 | 103.98 | 4 | 309 | 0.65 | 0.13 | 2.38 | 8.2 | TREADMILL |
  Reading: Max's jog to the lift (238 spm, 0.24 m steps) and his Room-2 terrace walk (181 spm, 0.29 m), Charlie's jog to the cap
  (269 spm), Jade's carry-walk steps (244 spm, 0.12 m, in FIRST PERSON: legs mostly off-frame), Max's re-positioning at the amp
  (101.44-102.41) and Charlie's walk to the plate (309 spm, 0.13 m) are the engine dump's "running in place" -> exactly the windows the
  canonical locomotion swap (v2_cast.py header) replaces. Jade's terrace walk (128 spm, 0.65 m) and the bridge runs are near natural.
- GAZE: the engine's verse2_r5 'looks' are already baked into the dumped heads (MotionFigure look-at layer before the dump): head
  yaw vs target median 8-16 deg where measurable (Max->lift 8, Jade->stack 9, Jade->receiver 11, Charlie->cap spot 15, Charlie->plate
  16, Max->stack 24). Not applying take_gaze on top (would re-aim heads already aimed; several targets move: Charlie's head, moth,
  beetle, tripod). It is cheap to add as a swappable per-segment step on the canonical-locomotion takes, where the gaze is lost.

## 21:58 QA iterations c1-c3 (tools/qa_v2.sh <tag>: headless dump 94.2333-107.15 + playthru qa + props)
- playthru qa/run.py's feet check is blind on verse 2 (one flat ground_y = 0; the mesa is 0.225 m, the terrace 0.99 m -> "PASS 0.0,
  None"): NEW tools/v2_feet.py = slide / sink / hover per contact run against the cast's own per-foot ground track.
- c1 bugs found + fixed: (1) contact runs joined across the 101.0 room change (feet locked in Room 2 for Room B frames: 0.66-0.86 m
  hover at 101.03, slide 4.8 m) -> make_cast never joins / cuts runs at hard switches; (2) Max's lift ride: lock held while the pad
  rises (sink 22.6 cm, knee hyperext 125-131 deg, leg pops 95.99-96.43) -> no contact frames where that foot's ground moves > 3 cm/s
  (the clip rides the lift); (3) Charlie walks through Max at the because gate (hips 10 cm, guitars 10-11 cm into bodies 99.4-100.7):
  offsets Charlie +0.30 m x / Max -0.12 m x, snapped in at 97.9 inside the C2 cutaway (no heroes in frame), out at the 101.0 cut;
  (4) Charlie's spare-cap place target unreachable (the engine's own hand never got below ~0.6 m either): he now lets the cap DROP
  from ~0.4 m over the plate, release 105.40 (FX: spare cap falls from anchor hand_r 105.40 onto the plate by 105.52); (5) reach
  leans raised (plug 45, poke 50, carry/plant 30, place 55).
- 21:41 cast-fix landed Jade's new MakeHuman hands + drummer grip (fragment: cap_side pinky, thumb along) -> the graphite tip offset
  changed (tip_in_palm d 0.128 / n 0.016 / a 0.127 m); the poke now builds the hand frame from the measured offset (tip 70 deg down
  toward the housing) instead of a fixed ice-pick frame.

## 22:29 stills v2s1 (tools/v2_stills.sh: W's world_v2a/b exports + native bhv + the smooth cast; sheet act3_cast/out/v2s1_sheet.jpg)
- Blocking matches the master in all 13 checked frames (C1 vault/bounce/lift, C3 gate walk, F front-on Jade with pencils, B2 acting,
  K cap trick + crossing). Charlie + Max overlap at the gate in C3 (100.5; offsets raised to +0.40 / -0.18 m x after this render).
- FIRST PERSON: hands are barely in frame (bottom-right corner): projected with W's eye camera, the ENGINE's own voxel fists sit at
  NDC y -0.8..-1.2 too (the master shows them only because the voxel fists + upright pencils are huge). Grip raised to the top of the
  legs (CARRY_Y R 38 / L 37 u of 40) so the fists + pencils come up into the lower third. NOTE W: the tripod head shows mid-right in
  the master FP frames (103.9) but only at the bottom-right corner in Godot (W's tripod pose in FP?).
- c3 drop regression (86.392-93.0, playthru qa): charlie 0.09 / jade 0.56 / max 1.07 cm slide (baseline 0.09 / 0.56 / 0.93), pops
  identical (1 / 0 / 4, same times). Max 0.93 -> 1.07: his instrument solve_range now spans to 107.2 (global strap/placement solve).

## 22:31 QA c4 (94.2333-107.15) + fixes queued (c5 + stills v2s2 running)
- v2_feet.py (variable ground): slide jade 1.1 / max 1.0 / charlie 1.7 cm worst, 0 runs > 2 cm; sink -1.1 / -0.9 / -1.4 cm; hover
  2.3 / 1.6 / 1.5 cm. Gate: guitar_max vs charlie body 3.1 cm WARN (was 11 FAIL), charlie-max min hips 0.68 m at the gate.
- Pops left: 97.908 (the gate-offset snap, inside the C2 cutaway: hidden), 104.667 Jade head 21 cm (carry->plant lean switch, head
  hidden in FP; carry now cross-fades into the plant over 0.12 s), 105.275 Charlie's hand 12 cm (cap pull -> drop gesture, fast by
  design), 106.008-106.06 Max's right knee flips (foot kicked up to knee height at the run start while the hips stand still: the
  treadmill run-start; foot-IK release pole flip, 3 frames, K shot wide) -> known issue.
- playthru scan.py: 237 files, 0 findings.

## 23:23 FIRST PERSON fix
- v2s2 stills: FP hands out of frame + at the plant (104.667) her own head/shoulders seen from above: W's FP camera = the ENGINE eye rig
  (voxel head + 10 u up) floats 0.26-0.36 m above the smooth Jade's head and, at the plant dip, in front of it. Fix (mine): during
  the FP shot only (hard cuts both sides) Jade is placed so her eyes are at the camera: offset = median(camera - smooth eye)
  103.6-104.79 = [-0.147, +0.265, -0.058] m (tools/v2_fp_offset.py -> cast/v2_fp_offset.json; p10-p90 spread y 0.23-0.31). Hands still
  hold the engine tripod legs (reach targets are world points); hide_bones no longer collapses the clavicles (the collapsed shoulder
  seam crumpled into view at the dip). Stills v2s3 + QA c6 running.

## 23:34 FP: upper arms hidden too (hide_bones + LeftArm/RightArm: FPS viewmodel = forearms + hands); Jade not drawn
  104.58 -> 104.803 (the plant dip swings her forearms through the lens; the master shows only the tripod there); feet contacts
  split at the FP offset snaps; carry lean 45. NOTE W/coordinator: in Godot the FP tripod sits at the right edge and the hands at the
  bottom edge, while the master (v4.8b) shows the pencil fist centre-right + tripod hub mid-right: the CURRENT engine eye rig / tripod
  (W's parity source, my hand targets) frame them lower-right than the master did -> if W re-frames the FP to the master, the hand
  targets must follow W's tripod (hero_tracks s.tpLegs; v2_cast.tripod_tracks reads my dump's identical engine legs today).
  Also seen: no amp beam in Godot FP stills v2s4 (103.9-104.5) -> FX.

## CANONICAL-LOCOMOTION SWAP LIST (also in tools/v2_cast.py header; make_cast.py points to it)
    Jade    94.204-94.42 idle, 94.42-94.889 VAULT FLIP (special, keep dump) | 94.889-95.92 WALK to the poke spot [688,352] (recover 0.45 s
            then walk; canon walk) | 95.92-96.64 poke (layer over idle) | 96.64-98.6 WALK brisk along the terrace (canon walk) |
            98.6-100.1 WALK to the gate + through (canon walk) | 100.1-101.0 idle at the gate.
            Room B: 101.0-102.8 idle | 102.8-103.22 nod (layer 'yes') | 103.22-103.58 pickup (special/clip) | 103.58-104.54 CARRY-WALK
            to the socket (canon walk + two-hand carry layer; FIRST PERSON 103.581-104.803, legs barely seen) | 104.54-105.75 idle, hand on
            the tripod | 105.75-107.15 RUN across the bridge (canon run, strike every beat).
    Max     94.204-95.3 JOG to the lift (canon run) | 95.3-95.831 hop onto the lift (special, heavy) | 95.831-96.613 ride + hop off (special)
            | 96.613-100.12 WALK brisk along the terrace (canon walk; brief: right hand on the strat body, not playing) | 100.2-100.62
            tests the e with his foot (special, keep dump) | 100.66-101.0 WALK through. Room B: 101.0-101.3 WALK to the amp (canon walk,
            2 steps) | 101.3-105.8 idle at the amp, plug-in (layer) + playing (strum layer) | 105.8-107.15 JOG -> RUN across (canon run).
    Charlie 94.204-94.95 JOG to the cap spot (canon run) | 94.95-95.6 throw / step onto the cap / bounce (specials) | 95.6-96.7 land + idle
            (catch = layer) | 96.7-99.9 WALK to the gate (canon walk) | 100.42-101.3 duck through the gate (fast walk + additive duck layer).
            Room B: 101.0-103.06 idle + point (layer) | 103.06-103.45 WALK to the plate (canon walk, ~3 steps) | 103.45-106.25 idle on
            the plate, pickup clip at 105.24 (special), cap pull / place / tip (layers) | 106.25-107.15 WALK -> RUN across (canon).
  Swap = cast/motion_sources.json override (or an added segment) per stretch; actions layered back from the dump (take_layer.py).

## ANCHORS for FX (PlaythruCharacter.anchor(name); nodes <character>/anchors/<name>)
- all: hand_r, hand_l (palm frame: x fingers, y palm normal), head. Jade: pencil_tip_r (graphite tip, palm-frame offset from the measured
  grip; the poke tip reaches 5 cm over the cog top at 96.2). Hand-held pencil nodes: jade/hand_prop_pencil_pink_R, hand_prop_pencil_blue_L
  (origin = tip). Max: strum, plug_r (Room B jack plug tip, at the amp jack 101.28: 2.4 cm). Charlie: cap (worn_prop: held R
  94.82-94.97, EXTERNAL 94.97-95.8 (FX flies it), held R 95.8-96.02 (catch on hand_r), on the head from 96.02; tip lift 105.68).
  Spare cap (FX): on hand_r 105.24-105.40, released palm-down ~0.4 m over the plate at 105.40, lands on the plate by 105.52.

## 23:45 cast-fix pick-up + FINAL QA (c8 = final configs in act3_cast/cast)
- Picked up: jade.glb / jade_down.glb (real hands, cuffs, eyes) by path; drummer grip via the fragment merge (thumb_mode along, graphite
  R / blue L, 1.3x); Charlie re-retargeted all 4 segments with charlie.glb's playthru_retarget calibration (drop_a1/a2 changed; v2 already
  had it; takes reproduce bit-exact, pre copies out/anim_charlie_pre_up/); Max taut strap + right elbow_hinge axis (from
  motion_canon/cast/max_proud_fix.json) in make_cast for drop + v2.
- Verse 2 (94.2333-107.15), v2_feet.py: slide jade 1.1 / max 1.0 / charlie 1.7 cm (0 runs > 2 cm); sink -1.2 / -0.9 / -1.4; hover
  28.7 (Jade, FP offset, legs out of frame) / 1.6 / 1.5. Pops: 97.908 gate-offset snap (C2 cutaway), 103.583 Jade FP snap (cut),
  105.275 Charlie hand 12 cm (cap-drop flick), 106.008 Max knee flip (known). Guitars: max vs charlie body 3.1 cm WARN (gate),
  max thighs 5.2 WARN (as drop), charlie-max arms 8.9 cm at the bridge run 106.6. Strap taut rest gap 3.1 cm FAIL = the playthru strap
  QA one-frame lag (cast_fix_mc2_max.md). Angles: Jade spine bend 93 / twist 65 in FP (torso hidden), Max "knee hyperext" 131-141
  = QA misreading his deep crouch on the lift.
- Contacts: Max plug tip->jack 2.4 cm @101.28, rest palm 2.5 cm over the strat top 100 % inside (Room 2 + crossing), fret 8.1 cm
  (static chord); Jade graphite tip 5.3 cm from the cog-top target (5.6 cm high) @96.2; Jade palms on the tripod legs carry med
  7.2 R / 8.9 L cm, plant 4.8 R / 1.2 L cm; Charlie palm on cap 0.0-0.4 cm (put back / pull / tip), spare-cap release 10.7 cm off the
  aim point (drop from ~0.5 m), catch palm speed 6.6 m/s.
- Drop 86.392-93.0 after everything: feet 0.09 / 0.56 / 1.07 cm (baseline 0.09 / 0.56 / 0.93), pops 1 / 0 / 5 (baseline 1/0/4: Max
  +1 WARN from the taut strap / hinge), cast_contacts identical (plug 0.9 cm, rest 2.5 cm 100 %, fret 8.1, strums 6.3-11.9).
- Temporary cast_base/ removed. No commits.
