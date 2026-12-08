# Max playing guitar · ag13

Two fresh blind judges scored ag13 **8.2/10 and 7.7/10** against the turnaround. Both preferred it to xmgf14. Each could see the pick, the thumb over the neck, individual fretting fingers and the fastener at the horn in both views. The picking elbow sits closer to the ribs than in the drawing, and the chord fingers still spread wider.

[Drawing and ag13, front and three-quarter](tmp/astra_guitar/audit/ag13_jade_sheet.jpg) · [Rigged GLB](tmp/astra_guitar/build/ag13.glb) · [Transferable pose](tmp/astra_guitar/ag_pose.json). In a GLB viewer, select the animation **Max Guitar Hold** for the static playing pose and gaze.

## Blind scores

Each judge compared each render against the same drawing in both views. The second judge saw the models in reverse order, with the drawing on the opposite side. A third judge saw two identical copies of ag13.

| Presentation order | xmgf14 | ag13 | Judgment |
|---|---:|---:|---|
| xmgf14 → ag13 | 6.8 | 8.2 | ag13 materially closer |
| ag13 → xmgf14 | 7.0 | 7.7 | ag13 materially closer |
| Identical ag13 control | — | 7.8 and 7.8 | Tie |

The paired means were **6.90 and 7.95**, a gain of **1.05 points**. In the preceding round ag12 scored 7.7 from both readers, but the pick intersected the undeformed index pad by up to 3.85 mm. The ag13 correction reshaped 27 thumb and index vertices by more than one micron, then the grips were rendered and judged again. [Final scores](tmp/astra_guitar/judge/ag13_scores.json) · [Earlier round](tmp/astra_guitar/judge/ag_scores.json)

The sheet retains the earlier four-panel full-figure row and four-panel torso row. I changed the three-quarter camera to 16° on the picking side to match the face, shoe and neck projection in the drawing. Both competitors used that camera. The original 24° fretting-side angle is also available. [Judge sheets](tmp/astra_guitar/judge/ag13_round/) · [ag13 at the historical camera](tmp/astra_guitar/audit/out/ag13/ag13_match/mt_q24_fret_side.png)

## Pose and physical checks

- **Picking hand.** I turned the forearm, moved the elbow and rebuilt the thumb–index pinch around a small dark teardrop pick. The forearm rests within 0.49 mm of the lower bout. The pick tip sits 1.34 mm above the strings. I shaped the thumb and index pads against the blade. Each pad has 0.005 mm minimum geometric clearance and hundreds of surface samples within 0.5 mm of its pick face. In a two-second Rapier gravity release, thumb and index retained the pick with 0.24 mm displacement. A separate surface check found zero finger samples more than 0.5 mm below the instrument face across 17,568 samples. The pose reads slightly closer to the bridge than the drawing, and the picking elbow sits closer to the ribs. [Surface measurements](tmp/astra_guitar/audit/ag13_surfaces.json) · [Pick-to-skin clearance](tmp/astra_guitar/audit/ag13_pick_surfaces.json) · [Pick release](tmp/astra_guitar/phys/ag13_pick_hold.json)
- **Fretting hand.** Max holds D major with index on G2, middle on high E2 and ring on B3. Their sampled pad distances from the respective string centrelines are 0.21, 0.11 and 0.17 mm. The wrist drops under the neck and the thumb clears the bass edge by 15.6 mm. No sampled skin vertex entered the fingerboard. Wrist flexion is 35° picking and 40° fretting. [Contact and wrist measurements](tmp/astra_guitar/audit/ag13_quality.json) · [Finger silhouettes](tmp/astra_guitar/audit/ag13_digits.jpg)
- **Strap and guitar.** The 44 mm matte navy strap follows the shirt over the shoulder, with leather tabs at both buttons, a slide and a rear hip section. Median chest clearance is 5.46 mm, with zero ribbon vertices inside the shirt. At the historical three-quarter angle the median sampled strap RGB changed from (110, 112, 119) to (32, 46, 66). The 3.6 kg guitar settled in Rapier with its neck unpinned. Over six seconds the body origin moved 2.69 mm, the headstock moved 3.37 mm and final speed reached zero. Collision geometry matters here. Omitting the strings and frets from the unpinned simulation allowed 106 mm of headstock movement. [Colour samples](tmp/astra_guitar/audit/ag13_strap_rgb.json) · [String-aware release](tmp/astra_guitar/phys/ag13_string_release.json) · [Smooth-neck comparison](tmp/astra_guitar/phys/ag13_unpinned.json)
- **Cuffs, shoulders and stance.** I rebuilt the rolled bands around each forearm cross-section, added a lined return around the skin edge, and gave the sleeve caps more volume. I lifted the clavicles slightly, widened the stance and turned the toes outward. Guitar scale, placement and the deliberately slight head tilt match xmgf14. One paired judge preferred this shoulder slope. The other paired judge and the control reader found it squarer than the drawing. The rolls still look thin in close-up, and the rear tab is easiest to see from the back. [Hands, cuffs and rear strap](tmp/astra_guitar/audit/ag13_hand_review.jpg)

## Head gates

Ag13 passed **39/39 unmasked and 39/39 masked**. All 13 scored head views were pixel-identical to the approved bare xmn10 reference above their respective collar lines. [Head proof log](tmp/astra_guitar/audit/ag13_proof.log) · [Per-view pixel differences](tmp/astra_guitar/audit/ag13_headproof_pixels.json)

## Apply to a new Max base

Run from the repository root. Use a fresh tag and an unposed GLB. The recipe stores named-bone rotations, anatomical rest frames, finger and forearm landmarks in guitar space, a pick attachment in the index fingertip frame, guitar placement, strap settings and the 160-point fitted strap path. The script rebuilds and settles the strap on the new shirt and repeats the hand-contact checks.

```bash
cd work/max_r1/tmp/astra_guitar
source ag_env.sh
./ag_reapply.sh /absolute/path/to/new_base.glb ag_next extended
"$PY" ag_make_look.py /absolute/path/to/new_base_look.json ag_next_look.json
./ag_render.sh ag_next match ag_next_look.json
./ag_proof.sh ag_next >audit/ag_next_proof.log 2>&1
```

Use `extended` for mid-forearm rolled sleeves, `raw` for the stock short xmc90 sleeve, or `finished` to keep an already finished cuff. The renderer can use the supplied ag13 look for the original base. The look helper adds the two strap materials to the new base's calibrated look. The proof command uses the current xmn10 head reference and xmc identity masks. Set `AG_HEAD_REFERENCE`, `AG_HEAD_LOOK` and `AG_HEAD_ID_LOOK` to the merged base’s approved head renders and calibrated material configurations when those change.

A replay on xmc90L6 reproduced the posed shirt, guitar body, strap, leather and pick with **0.0 mm** maximum vertex displacement. I also exercised retargeting on a read-only xmm8 merge preview whose rest landmarks differ by up to 122 mm. The recipe reseated the guitar in depth, solved the wrist and fingers to the new neck, and routed the strap over the new collar. On that preview the three string-centre distances were 0.26, 0.04 and 0.16 mm, the ribbon cleared the shirt, and the unpinned headstock moved 2.32 mm. The blind scores and head gates apply to ag13. [Replay comparison](tmp/astra_guitar/audit/ag13_replay_diff_mm.json) · [Merged-base contact check](tmp/astra_guitar/audit/ag13merge_quality.json) · [Clip verification](tmp/astra_guitar/audit/ag13_clip.json)

## Round 2 (ag14 on ah10c)

**Ag14 retained ag13’s playing-pose fidelity on canonical Max.** The fresh paired scores averaged **7.35 for ag14 and 7.25 for ag13**. Both readers called the difference a visual tie. These are same-round comparisons. The 7.95 above is ag13’s mean from a different pair of readers. [Newest drawing and ag14 sheet](tmp/astra_guitar/ag_jade_sheet.jpg) · [Ag14 GLB, with the Max Guitar Hold clip](tmp/astra_guitar/build/ag14.glb)

| Blind presentation order | ag13 | ag14 | Judgment |
|---|---:|---:|---|
| ag13 → ag14 | 7.2 | 7.4 | Effectively tied. Ag14’s sleeve shows the picking elbow more clearly. |
| ag14 → ag13 | 7.3 | 7.3 | Tie. Ag14’s shoulder slope and ag13’s narrower stance each had a slight advantage. |
| Identical ag14 pair, visual inspection only | — | 7.3 and 7.3 | Tie. |

A separate reader scored the identical pair 7.2 and 7.2 and identified the files as byte-identical. The visual-only control above used a fresh reader. The paired readers still saw a flatter picking hand and a wider chord shape than in the drawing, particularly at three-quarter view. [Blind plates](tmp/astra_guitar/judge/ag14_round/) · [Scores and observations](tmp/astra_guitar/judge/ag14_scores.json)

**Head.** Ag14 passed **39/39 unmasked and 39/39 masked**, with **zero changed pixels above the collar in all 13 views**. I checked both the ag14 and the approved ah10c collar lines. The hair session archived the scored renders under `ah02c` and rebuilt those exact GLB bytes as `ah10c`. Ag14 used that session’s hair renderer, cameras, dressed look and garment-ID look. The playing sheet adds the two ag13 strap-material settings. [Head proof](tmp/astra_guitar/audit/ag14_proof.log) · [Approved collar-line comparison](tmp/astra_guitar/audit/ag14_ref_collar_pixels.json) · [Hair build identity](tmp/astra_hair/ah_selected.py)

**Collar and cuffs.** The strap clears the left collar leaf by **6.24 mm** at the nearest sampled point. An exact triangle intersection test found **zero crossings** against both the collar and the full shirt. All 576 original collar vertices retained their rest positions. Median strap clearance over the chest is 5.56 mm. I used `extended` because ah10c’s sleeve already ends on the forearm. Both rebuilt rolls span 52 mm along the forearm, with their distal rims perpendicular to the forearm axis. The lined rims meet the skin in the close-ups. The rolls still look narrow, and there is a small skin-coloured sliver higher up at the picking-side underarm in the oblique view. [Garment measurements](tmp/astra_guitar/audit/ag14_garments.json) · [Shoulder, cuffs and hands in close-up](tmp/astra_guitar/audit/ag14_details.jpg)

**Hands and guitar.** The first elbow trial moved the elbow 6.94 mm outward but left 5.02 mm of daylight above the lower bout. I prioritized forearm support. The final elbow is within 1 mm laterally of the unadjusted transfer, and the forearm rests within **0.56 mm** of the bout. Bringing the relaxed little finger toward the ring finger reduced their tip spacing from **19.64 to 16.26 mm**. The D-major index, middle and ring pads lie **0.26, 0.04 and 0.16 mm** from their string centrelines. No fretting skin vertices entered the board. The thumb clears the bass edge by 15.4 mm. Guitar scale and angles match ag13. The recipe reseated it against the canonical shirt in depth. [Pose measurements](tmp/astra_guitar/audit/ag14_pose_change.json) · [Wrist and contact checks](tmp/astra_guitar/audit/ag14_quality.json) · [Finger silhouettes](tmp/astra_guitar/audit/ag14_digits.jpg)

The pick sits **1.09 mm above the strings**. Both pads have **0.005 mm** minimum clearance to their respective pick faces. Both stayed in contact through a two-second Rapier release, with **0.25 mm** of pick travel. None of 17,568 picking-hand samples passed more than 0.5 mm below the instrument face. In the six-second unpinned, string-aware release, the 3.6 kg guitar moved **1.02 mm** at its origin and **0.88 mm** at the headstock. The smooth-neck control moved **65.62 mm** at the headstock. [Pick surfaces](tmp/astra_guitar/audit/ag14_pick_surfaces.json) · [Pick release](tmp/astra_guitar/phys/ag14_pick_hold.json) · [Instrument surface check](tmp/astra_guitar/audit/ag14_surfaces.json) · [Unpinned guitar release](tmp/astra_guitar/phys/ag14_string_release.json)

To reproduce ag14 in a fresh local tag, run the following from the repository root. A fresh replay produced a byte-identical GLB. The environment selects the ag14 hand targets, forearm support fit and ah10c render settings. [Round 2 recipe](tmp/astra_guitar/ag14_recipe.json) · [Calibrated environment](tmp/astra_guitar/ag14_env.sh)

```bash
cd work/max_r1/tmp/astra_guitar
source ag14_env.sh
./ag_reapply.sh ../astra_hair/build/ah10c.glb ag14copy extended
./ag_render.sh ag14copy match ag14_look.json
```
