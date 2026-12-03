# native_drop_a2_cast: unit CAST of the act-3 drop build (smooth band 88.05-94.204). Started 2026-12-02 18:09.
Parent plan: engine/checkpoints/native_drop_a2.md. Route: engine dump -> retarget (interim, swappable per segment). No commits, $0.

## 18:09 start: reading plan, tools, cast configs.

## 18:17 dump + plan
- skel/drop_a2.json = engine dump 87.9-94.3 @120 Hz (769 samples, 4 s). dump_skel.mjs fix: a hero the scene HIDES (Jade in the LZ insert
  89.3-90.1) now falls back to the hidden posed figure nearest her last position (before: frozen last frame + 687-unit pop).
- Engine glitches seen in the dump: Jade pelvis height STEPS of 4-8 units (9-17 cm) in one 1/120 s sample at 88.75, 89.15, 92.53, 92.86
  (engine pelvis-drop layer engaging) -> new root acceleration despike in skel2take. Charlie's glide launch at 88.30: +15 units in one
  sample (glideY ~ sqrt(u)) -> same despike. Charlie variants: charlie_nohat 88.067-89.025 (hat in hand + canopy), max plugs 89.06 clip.
- Ground: engine heroes stand on deckYA5 (causeway 0, plank slope z 64..242, mesa LY=10 u = 0.225 m). retarget --place world scaled
  heights about ONE ground (Max s=1.21 -> +4.6 cm float on the mesa; feet IK flat_y fixed at 0) -> per-frame per-foot ground track.
- Plan (generic in playthru): skel2take ground track + root-acc despike; retarget world ground track; PlaythruCharacter multi-segment
  clips (blend at joins) + per-foot ground track + anchors API + reach layer (hand IK to world / instrument / bone points, windows) +
  detachable worn prop (Charlie's cap: off-head windows, tip lift). Vibesong: make_cast.py segments config, strum table from the dump.
- Coordination: JADE unit owns the hand-held pencil grip layer for Jade -> I leave Jade's hands = clip and will plug its config fragment.
  FX reads anchors (documented below when built).

## 18:22 NOTE /tmp: 97% full (561 MB), 12 GB of it is /tmp/claude-1000/-home-jade-Documents-proof (another project's session scratch) -> coordinator/Jade, not mine to delete. My commands' output got lost once (disk full).

## 18:32 BUILT (generic in playthru, vibesong data); QA drop_c4/c5
- playthru motion/skel2take.py: optional skel "ground" {L, R} per frame (per-foot terrain) -> contacts per foot + take ground_track;
  --max-acc (root step despike: rigid shift onto a smoothed root path), --contact-ankle (toe pivots are not flat contacts).
- playthru motion/retarget.py: --place world + take ground_track: heights scale about the LOCAL ground, planted ankles per-foot ground;
  FIX foot-lock run choice (nearest run by interval, not midpoint: a frame after a long run grabbed the NEXT run's lock -> 55 cm hips drop).
- playthru character.gd: clips.segments (multi-clip per character, Blend2 chain, per-segment from/blend_s), timemap ground_track
  (per-foot ground in the feet IK + planted refs), config "hidden" windows, config "layers" (reach / worn_prop), ANCHORS.
  NEW character/reach.gd (hand IK to world / instrument / bone / track points, press along an axis, wrist limit, finger curls,
  windows applied in start order) and character/worn_prop.gd (Charlie's cap: off / held in hand / external (FX) / tip lift).
- vibesong: tools/dump_skel.mjs (hidden-hero fallback), r10_skel.py (deckA5 ground per foot, joints common to all variants),
  tools/build_seg.sh <seg> [to] (one segment), tools/build_cast.sh [tag] (configs + QA), tools/make_cast.py (segments, merged timemaps,
  Max strum table + reach windows + fret hold, Charlie worn_prop + carry, Jade hidden in the LZ insert, motion_sources.json overrides,
  <hero>_extra.json fragments from other units).
- Segments: drop_a1 (dump 86.392-88.05) + drop_a2 (dump 87.9-94.3, take cut at 93.0: the engine draws no 3D from 93.0 -> figures frozen
  in the dump; 93.0-94.233 = the dance.s1 video insert), a2 fades in 87.95-88.03.

### ANCHORS for FX (PlaythruCharacter.anchor(name) -> Node3D; nodes <character>/anchors/<name>, top_level, set at the end of pose_at)
- every hero: hand_r, hand_l = PALM frame (origin palm centre between wrist and knuckles; x = fingers, y = palm normal out of the palm,
  z = x cross y), head (Head bone frame, +8 cm up = top of the skull centre).
- max: strum (instrument empty "strum" on the strat: the cable start), plug_r (the jack-plug tip held in the right fist: palm + 9 cm
  along the fingers; at LZ.plug 89.69 it sits at the amp jack, world m = engine jack / 44.375 = [15.1307, 0.8338, 0.1777]).
- charlie: cap = the cap's transform (worn_prop: on the head, in his right hand 88.06-88.30, during the canopy 88.30-89.025 it is the
  rest-on-head transform and the cast HIDES the cap (state "external": FX owns the canopy/cap there), lifted at the tip 93.85).
  The cast's own cap mesh: character.layers[0].prop_node() (MeshInstance3D, top_level) if FX wants the same geometry.

## 18:36 QA iterations (headless 120 Hz dump 86.392-93.0, playthru qa/run.py; tools/cast_contacts.py for hand-object numbers)
- reach lean (reach.gd pre_pose: upper body leans toward out-of-reach points before the instrument follows): Max's plug tip 5.9 -> 0.9 cm
  from the jack at 89.69 (his arm was fully stretched, 0.55 m, the jack 0.69 m from the shoulder).
- plug reach = FIXED world point (the engine's own hand path snaps 30 u in 0.04 s at 89.46 as its press IK engages: 56 cm pop).
- Max stroke windows: slam 0.085 s onto the strings for the power chord (89.945); free (engine arm) for the wind-up and the fling.
- skel2take --contact-ankle 0.12 (toe-offs with the heel 20-30 cm up were flagged contacts -> retarget flattened them -> 55 cm hips drop);
  0.05 was too strict (A1 slides grew to 2.2 cm).
- Per-hero despike: DESPIKE_max=600 for drop_a2. Root sigma 0.1 for Charlie's glide launch made it WORSE (pre-raise fights the planted
  feet: hips drop 27 cm, toe pop) -> kept 0.04.
- QA drop_c8: feet charlie 0.25 PASS / jade 3.02 WARN / max 0.93 PASS cm; pops charlie FAIL (hips acc 127 m/s2 at the glide launch 88.29:
  the engine glideY ~ sqrt(u) launch), jade WARN (acc 73), max WARN 3 (strokes / wind-up 8 cm/sample).

## 18:40 feet: feet_ik.release_lift_m (playthru, new, default 0): the released foot clears the ground by up to 3 cm (sine over the
  release blend) -> Jade's A1F shuffle at 87.9 reads as a step: QA feet charlie 0.09 / jade 0.56 / max 0.93 cm ALL PASS (drop_c10).
- JADE unit fragment (act3_jade/jade_cast_fragment.json: jade_down.glb hair down + hand_prop pencils) now merged by make_cast.py
  (NO_FRAGMENT=1 skips it). QA drop_c11 unchanged.
- native_main.gd: --drop_heroes default -> smooth (# (smooth) marked, lines 65-70 + _ready). --drop_heroes oracle keeps the voxel replay.
  First-half identity check + stills pending (GPU queue: ~9 jobs waiting on the lock).

## 18:45 QA drop_c15 (86.392-93.0): feet 0.09 / 0.56 / 0.93 cm PASS; pops charlie FAIL (glide launch hips acc 127), jade WARN (acc 73),
  max WARN 4 (strokes); Max strat placement cy 0.12 -> 0.14 (thighs 5.5 -> 4.3 cm WARN 2 frames; 0.16 cleared thighs but popped the
  strum forearm pushes); Jade offset 15 cm away from Max at GLAM (playthru character 'offsets' windows, eased while hidden / sprinting):
  guitar_max vs jade.body FAIL 8.9 cm -> WARN 3.3 cm 1 frame. Contacts: Max rest palm 2.5 cm (joint centre) over the strat top, 100 %
  inside the body outline; plug tip -> jack 0.9 cm at 89.69; fret palm -> grip_neck 8.1 cm constant (static vB2 chord).
