# native_stage_cast: unit CAST of the native_stage port (smooth band, s1-s2 + s75-s159 = 109.633-112.433). Started 2026-12-03 08:40.
Parent log: engine/checkpoints/native_stage.md. Template: native_verse2_cast.md (dump -> retarget, swappable segments). $0, no commits.

## 08:43 start
- Read COMMON_BRIEF, native_verse2_cast.md, make_cast.py / v2_cast.py / tools, cast_fix_mc2.md, motion_natural_drop.md, motion canon (stage + rap).
- v2_roomB take covers 101.0-107.2 (dump to 107.2 incl.) -> s1-s2 (107.1667, 107.2) covered (verify in QA).
- Dumps queued on the GPU lock (behind W's world_st export): skel/st_band.json 109.55-110.47, skel/st_t1.json 110.43-112.5
  (logs bakeoff/act3_cast/out/st/dump_*.log).

## 08:47 coordinator relay noted
- Motion-swap unit (motion_swap_act3.md) owns v2 entries in motion_sources.json; I touch only st_* entries. Route here: interim dump->retarget
  for st_band / st_t1 (no motion_sources.json entries yet). Stage = groove section; T1 non-stage walking (Charlie's 2-3 steps 112.1-112.32)
  = candidate for the swap unit's recipe later.
- tools: st_cast.py NEW (stage windows), st_contacts.py NEW (contact QA); make_cast.py / r10_skel.py / dump_skel.mjs edits marked (st).
  dump_skel.mjs (st): skips samples with no 3D draw (the card 05 window crashed the first band dump at 109.55). Backups out/st/*.pre_st, cast_pre/.

## 08:57 segments built (interim dump -> retarget)
- skel/st_band.json: dump 109.55-110.47, first 3D sample 109.625 (card before), trimmed < 110.449 (the engine teleports the band to the
  battle line at the 110.45 sample); skel/st_t1.json trimmed to >= 110.45 (raw copies out/st/st_*_raw.json).
- CONTH=0.04 tools/build_seg.sh st_band / st_t1 (2 cm default found no contacts: Jade's ENTER lunge (111.7-112.0) dips the voxel soles 3 cm
  under the standing level and sets skel2take's 5th-percentile ground; band: Charlie's chord-frame toggle lifts a foot 2-3 cm).
- make_cast.py: 6 segments Jade / Charlie, Max 10 (swap unit's ms_* overrides from motion_sources.json kept as they are). Hard switches
  109.6 + 110.45. Charlie: acoustic carry slung [.., 109.6] + [110.45, ..], hands on the instrument in the band, fret_hold A5 static chord ON,
  strum table on the 8ths (frame e8 % 2), amplitude 5 cm; Max: strum on the 8ths in the band (opposite phase), rest-on-body reach + free
  clip arm from 110.45. solve_range pinned to [t0, 107.2] (so the drop / v2 placement + hinge + carry solves can't move).
- Config regression: diff against a no-stage build (cast_nost/) = only windows cut at 109.6 / appended after, segment list, active_range,
  Charlie fret_hold / strum_amplitude (used only while cw < 1 = the band) -> drop + verse 2 identical by construction (pose diff pending).
- Treadmill: band = all three planted, pelvis travel 0 (Max pelvis y range 0.0 cm: NO groove at all); T1 Jade / Max planted; Charlie
  bounces both feet on every beat 110.48-112.04 (v2_gait counts it as 291 spm "TREADMILL": it is a hop-in-place, not locomotion) then
  112.04-112.33 travels 1.04 m to R5_C_T2 with BOTH FEET AIRBORNE (no step: a 3.6 m/s glide/hop) -> flag.

## 09:20 QA st1 + fixes
- st1 (headless 107.1333-112.4333): guitar_charlie vs charlie.torso FAIL 8.4 cm (band): his playing placement was solved on drop / v2
  poses only -> playthru instrument.gd NEW option place_solve_times (extra times for the PLAYING placement only; torso dims / carry /
  hinge keep solve_range; README row) + st_cast Charlie 8 band times. Pencil-mic: pink pencil end 27 cm from the mouth (retargeted voxel
  hand) -> st_mic reach layer (Head bone frame, tip 4 cm in front of the lips, palm medial, mic hold) in the band + RAP_FACE after ENTER.
  Feet (v2_feet, 109.63-112.43): slide <= 0.1 cm, sink -2.4 (Max 109.66), hover 2.2 (Charlie 112.37). Pops: Charlie 112.29 toe 7.8 cm
  (the airborne glide to the firefly), Max 110.25 forearm 5.5 cm (strum stroke). Jade LeftKnee "hyperext" 50 @111.92 = ENTER lunge.
- RACE: the motion-swap unit runs make_cast.py into cast/ concurrently (their ms_* sources) -> regression builds now go to separate dirs
  (make_cast.py (st) CAST_OUT env) from the same motion sources: out/st/regress.sh <from> <to> <tag> (cast_rg_st vs cast_rg_nost).

## 10:40 regression finding + fix
- regress (cast_rg_st vs cast_rg_nost, same motion sources): drop legs 2.5-4.5 cm, v2 2.3 cm different (repeat-run noise of the SAME config
  = 0.15 cm). Cause: playthru character.gd measures the feet's rest / planted ankle references CLIP-WIDE (_ankle_ref min over the clip
  range, _planted_ref median over all contact windows) -> appending st_* (ENTER lunge dip, new contacts) moved every earlier foot.
  Fix: playthru feet_ik.ref_range [t0, t1 | "end_before:<segment id>"] (README row); st_cast sets [-1e9, "end_before:st_band"].
  (Same trap for anyone appending segments, incl. the swap unit.) Re-run: out/st/rg_drop2.out, rg_v2b.out; QA st3; stills cs1.

## 11:05 FINAL (QA st3 = final configs; stills cs1 = bakeoff/act3_cast/out/cs1_sheet.jpg, renders godot_native/out/cs1_st/)
SEGMENTS (cast/*.json clips.segments; source = engine dump retarget, swappable via motion_sources.json st_* entries, none set yet):
  st_band from 109.6 (hard, under card 05) takes/st_band_<hero>.json (dump 109.625-110.442) | st_t1 from 110.45 (hard, T1 cut) takes/st_t1_<hero>.json
  (dump 110.45-112.5). v2_roomB (to 107.2) covers s1-s2 (107.167 / 107.2): verified in st3 (poses present, no pops there).
REGRESSION (out/st/regress.sh; same motion sources, stage vs no-stage builds): body joints drop 86.39-88.0 Jade / Charlie 0.00 cm, Max 0.10;
  v2 104.5-107.2 Jade / Charlie 0.00, Max 1.89 cm in 2 single frames (104.675, 105.18 right forearm; p99 0.09). Hair springs differ
  (Jade HairBack 5.6 cm after the FP window) = run-to-run spring noise (same-config repeat 0.15 cm, chaotic after resets). Guitars <= 0.06 cm.
QA st3 (109.633-112.433): feet slide <= 0.1 cm (0 runs > 2), sink -0.3, hover 2.2 (Charlie 112.37, landing of the glide); pops: Charlie
  112.29 toe 7.8 cm (glide to the firefly, RAP_FACE, visible but behind Jade), Max 110.25 forearm 5.5 cm (strum stroke). No pair contacts
  (min hips 0.56 m). Guitars: guitar_charlie vs charlie.torso capsule FAIL 8.4 cm @110.408 (31 frames, band) although the skin-based
  placement solve (incl. 8 band poses) needs no more clearance and the stills show no clipping -> open; everything else PASS.
  Contacts (tools/st_contacts.py): Max strum palm->strum pt 6.5/7.6/9.5 cm, fret 8.1 (static A5 vB2), 22 direction changes; Charlie strum
  5.3/6.9/9.0, fret 11.1 (static A5; QA fret_gap WARN 4.2 cm), guitar on his back in T1/face (origin 34 cm behind Spine2); Jade pencils
  rigid in the drummer grip (grip pt -> palm 3.0 R / 3.2 L cm, all windows); pencil at the lips in the band (stills; my mouth estimate
  reads 8-21 cm, approximate); typing 111.24-111.705: R 6 strokes 29 cm, L 5 strokes 40 cm (engine 'drum' keyed frames: big).
  Angles: Jade LeftKnee "hyperext" 50 @111.92 (ENTER lunge), RightElbow_backward 143-146 WARN Max / Charlie (strum IK).
TREADMILL (tools/v2_gait.py st_band st_t1 + pelvis travel):
  | seg | hero | t0 | t1 | strikes | cadence spm | root m/s | step m | natural step m | flag |
  | st_band | all three | 109.63 | 110.44 | 0 | - | 0.00 | - | - | planted (no groove: Max pelvis y range 0.0 cm, Jade 0.9, Charlie 0.5) |
  | st_t1 | jade | 110.45 | 112.5 | 0 | - | 0.00 | - | - | planted (ENTER lunge 111.7-112.0 on the spot) |
  | st_t1 | max | 110.45 | 112.5 | 0 | - | 0.00 | - | - | planted |
  | st_t1 | charlie | 110.48 | 112.04 | 10 (both feet together) | 291 (gait tool) | 0.0 | - | - | beat bounce in place (2 u hop on every beat), not walking |
  | st_t1 | charlie | 112.04 | 112.33 | 0 | - | 3.6 | 1.04 m in one airborne glide | 2 jog steps | GLIDE (no step) |
SWAP LIST: in the header of tools/st_cast.py (stage = canon idle + groove layer + sing/strum layers; T1 = battle idle + groove + rap /
  typing layers; Charlie 112.1-112.32 = canon run, 2 strikes).
ANCHORS for FX: hand_r, hand_l, head (all); Jade pencil_tip_r (graphite tip, palm frame) + nodes hand_prop_pencil_pink_R / hand_prop_pencil_blue_L
  (origin = tip); Max strum, plug_r; Charlie cap (worn on the head through the window). Strum value: timemap strum (tm_drop_<hero>.json).
