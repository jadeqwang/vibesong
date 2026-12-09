# Charlie turnaround · Astra C4

**Selected build ac4z** combines the blind-winning ac4y body and the separate ac4f rear-curl color tag. All four drawing views use the same GLB. The delivered pose file changes leg joints in front, three-quarter and back, and retains the oc02 profile pose. Camera positions, framing and scale are inherited from Opus. Two fresh readers chose the delivered build over oc02 in every view (8 wins, 0 losses, 0 ties) and both identified the identical pair. [Final blind results](tmp/astra_c4/blind_final/results.json)

[Drawing and final sheet](tmp/astra_c4/ac_jade_sheet.jpg) · [Dressed GLB](tmp/astra_c4/build/ac4z.glb) · [Four turnaround poses and cameras](tmp/astra_c4/build/ac4z_body4.json) · [Body-only rollback](tmp/astra_c4/build/ac4y.glb) · [Bare ROM body](tmp/astra_c4/build/ac4y_bare.glb)

## Drawing / oc02 / delivered build

| Target | Drawing | oc02 | ac4z |
|---|---:|---:|---:|
| Front sole lower-edge mean absolute error, px | 0 | 4.76 | 1.2 |
| Front inner heel bottom rows, left / right | 927 / 928 | 948 / 945 | 923 / 927 |
| Front boot area, px² | 9715 | 9732 | 12218 |
| Three-quarter sole lower-edge error, px | 0 | 4.73 | 2.69 |
| Three-quarter boot area, px² | 11534 | 12043 | 13113 |
| Rear heel step across two columns, left / right, px | 1 / 2 | 4 / 5 | 1 / 2 |
| Front tee center row | 502 | 501 | 496 |
| Three-quarter tee center row | 502 | 508 | 505 |
| Three-quarter continuous hem error, px | 0 | 7.25 | 2.42 |
| Profile tee rear-edge error, rows 405–483, px | 0 | 9.61 | 1.03 |
| Profile jeans rear-edge error, rows 503–622, px | 0 | 9.47 | 0.72 |
| Profile tee rear x at row 440 | 176 | 188 | 178 |
| Profile seat rear x at row 520 | 180 | 191 | 181 |
| Back curl lightness, L* | 11.3 | 7.6 | 9.8 |
| Profile curl lightness, L* | 12.1 | 7.7 | 8.5 |
| Forward reach visible proxy, px | No drawn reach pose | 43 | 0 |

## Which changes won

Readers saw A | drawing | B crops. The two readers in each packet were fresh, every genuine pair swapped sides between them, and each packet included an identical-pair control. All readers identified their controls. W/L/S below count the new version's wins, losses and “same” votes.

| Tag compared with oc02 | W/L/S | Decision |
|---|---:|---|
| ac40 low boot shape | 5/2/1 | Kept. Both readers preferred the new front and three-quarter boots. Both preferred oc02 from the rear, even though the measured heel step improved. |
| ac48 foot and lower-leg pose | 4/0/4 | Kept the front and three-quarter poses. Both readers tied profile and rear. |
| ac4u alternate pose, three-quarter / rear | 3/1/0 | Kept the rear only. In direct comparisons with ac48, both readers chose ac48 in three-quarter and ac4u in rear. The three-quarter alternate reduced apparent boot area but changed the denim silhouette. |
| ac41 tee, body and jeans seat | 4/0/0 | Kept. One continuous depth adjustment through the bare body, denim and tee removed the flare evident at the lower back. |
| ac42 hem height and binding | 4/2/0 | Replaced. The three-quarter median landed exactly on row 502, yet both readers preferred oc02 in that view. The new hem still sloped across the waist. |
| ac4h folded, stitched 17 mm hem | 8/0/0 | Kept in all views. Three-quarter contour error improved. The front center sits 6 px higher than drawn. |
| ac43 sleeve facing, local arm weights and clearance | 4/0/0 | Kept. Both readers picked it in the natural reach close-up and the separate proxy diagnostic. The central drawing supplies the sleeve construction reference in a different pose. |
| ac47 tee cuff stitching | 8/0/0 | Kept. The three-quarter cuff ridge rose to 1.73 L* above the local cloth, against 2.39 drawn and −0.09 on oc02. The profile stitch remains faint. |
| ac4v lower denim cuff and tucked boot tongue | 0/6/2 | Dropped. It also scored 0/6/2 when added to ac4y. It reduced merged front boot area to 10,962 px² and three-quarter to 11,485 px², and removed all tested boot/denim intersections. Readers preferred the visible laces and tongue on the earlier boots in front, three-quarter and profile. |
| ac4z final body and curls | 8/0/0 | Both final readers picked ac4z over oc02 in front, three-quarter, profile and back. |
| ac4y combined body | 8/0/0 | Both readers preferred the combined figure in all four views. |

[First isolated comparisons](tmp/astra_c4/blind_body/results.json) · [Reach and stance](tmp/astra_c4/blind_motion/results.json) · [Hem follow-up](tmp/astra_c4/blind_hem/results.json) · [Pose alternatives](tmp/astra_c4/blind_pose/results.json) · [Cuff alternatives](tmp/astra_c4/blind_cuff/results.json) · [Combined figure](tmp/astra_c4/blind_union/results.json)

## Motion and remaining mismatches

The final body produced **zero visible proxy pixels in all eight poses**, down from 43 in forward reach and 1 with arms raised. The largest reach patch was 16 px on oc02. The drawing has no forward-reach pose. Jolt's outward rays measure coverage even where a camera cannot see the body. In forward reach the missed tee rays fell from 200 to 194 of 2,071. Rear seat and hem clearance changed the leg result from 444 to 445 of 3,191 there. [Fresh oc02 ROM](tmp/astra_c4/sleeve/rom_oc02) · [Final motion sheet](tmp/astra_c4/view/ac4y_rom.jpg) · [Visible counts](tmp/astra_c4/ac4y_rom_visible.json) · [Jolt results](tmp/astra_c4/rom/ac4y/jolt.json)

Jolt found **zero opposing-boot edge hits** in the four turnaround poses and eight motion poses. The retained denim and boot do still intersect at their opening. The independent two-way mesh check found 211 boot edges crossing denim and 56 denim edges crossing boot in three-quarter. Readers rejected the trial that removed these intersections. The front boot area increased from 9,732 to 12,218 px² against 9,715 drawn. Front silhouette overlap (intersection over union) consequently fell from 0.797 to 0.751. Across the back soles as a whole, mean edge error rose from 1.06 to 2.23 px despite the closer heel step. Lace definition and the high front hem also remain visible gaps. The motion set contains an approximate guitar pose. A matched guitar-and-instrument performance render was outside this round's tests. [Boot-pair checks](tmp/astra_c4/rom/ac4y/boot_pairs/jolt_pairs.json) · [Cuff contacts](tmp/astra_c4/shoes/ac4v_contacts.json)

Measurements use the registered 1,024 px-high panels. Sole error averages the absolute row difference over columns occupied by both boot masks. Heel step is the largest change over two columns in the middle 70% of each rear foot. Hem contour error traces continuous cloth before the jeans, avoiding dark denim markings in the drawing segmentation. The bare ROM mesh and dressed mesh share the same 688 unique moved body positions. [Boot measurements](tmp/astra_c4/shoes/measurements.json) · [Hem measurement](tmp/astra_c4/torso/measure.py) · [Body proof](tmp/astra_c4/ac4y_torso.log)

## Separate rear-curl tag

**ac4f** lifted the existing Charlie_Ringlets albedo on the back of the physical curls. Both readers preferred ac4f to oc02 in the profile crop, rear turnaround crop and dedicated rear portrait, **6 wins, 0 losses, 0 same**. In a later direct comparison ac4f beat the stronger, more sharply highlighted ac4i **3–1**, including both votes at portrait scale. Both sets of identical-pair controls passed. Back L* on oc02 is **7.6** with Opus's original classifier. The **7.7** in the brief is its profile value. [Hair votes](tmp/astra_c4/blind_f/results.json) · [Finalist votes](tmp/astra_c4/blind_head_final/results.json) · [Color measurements](tmp/astra_c4/ac4z_hair.json)

Some closer numerical matches failed. The broad lift reached 12.4, the lower-gain version 11.2, and the central nape trial 11.6 against 11.3 drawn. The nape trial changed 133 protected face pixels over the 14 comparisons. Guarding the corresponding texture regions reduced this to six on ac4b. The conservative ac4c passed the face gate but earned one preference and three ties. The ac4k trial reached 11.4 but changed 15 portrait face pixels, so it was dropped. For the selected ac4f, per-view diagnostic renders identified the original ringlet texels seen in mixed hair/skin boundary pixels. Those areas retain the conservative color. [Conservative trial votes](tmp/astra_c4/blind_hair/results.json) · [Diagnostics and trial history](tmp/astra_c4/LOG.md)

The final GLB retains every byte of ac4y's existing binary payload and appends one replacement ringlet image. Its face geometry, rig, expressions, eyes, brows, nose, mouth, skin and light freckle speckle are inherited. The pixel proof checks the face as rendered, including ears and filled feature regions. The final 1,024 px rear portrait has 58,803 changed pixels against oc02 across the whole frame, with zero changed among 89,469 detected skin pixels, including exposed ears and neck. [Material proof](tmp/astra_c4/ac4z.material.json) · [Rear portrait proof](tmp/astra_c4/ac4z_back_face.json)

### Locked-head checks

All isolated body tags that reached reader review (ac40, ac41, ac42, ac43, ac47, ac4h and ac4v), and the merged ac4y, cleared **39/39 unmasked and 39/39 garment-masked**. Every one had **zero changed pixels above the collar** against oc02 across the 13 scored portraits. The additional neutral blink is checked separately. The scoring cache reuses oc02 results only when all 26 normal/ID rasters, both camera lists and the scorer mesh are identical. ac4y received a fresh scorer run. [ac4y head scores](tmp/astra_c4/ac4y.score.log) · [ac4y pixel proof](tmp/astra_c4/ac4y.pixel.log)

The separate ac4f tag and the actual merged ac4z each scored **39/39 unmasked and 39/39 garment-masked** on fresh runs. On ac4z the curl change affects 43,582 above-collar pixels across the 13 scored portraits and 201 in the extra neutral blink. Zero changed pixels fall inside the protected face in any portrait. In the four turnaround panels, the above-collar counts are 20 front, 95 three-quarter, 1,023 profile and 3,284 back, all outside detected skin. Subtracting the selected body render from the final produces exactly the isolated curl change in all four views.

The table gives changed RGB pixels against oc02 above the original collar. The 13 scored portraits are followed by the additional neutral blink where applicable. The face mask includes the filled facial features and the union of skin from both renders. Each white pixel in the lossless difference maps is a changed pixel at its original coordinates. [PNG difference masks](tmp/astra_c4/view/ac4z_above_collar) · [Portrait counts](tmp/astra_c4/metric/out/ac4z/faceproof.json) · [Four body-camera checks](tmp/astra_c4/ac4z_turn_face.json) · [GLB material proof](tmp/astra_c4/ac4z.material.json)

| Portrait | Collar row | Body vs oc02 | Final vs oc02 | Final in face |
|---|---:|---:|---:|---:|
| head_front | 722 | 0 | 209 | 0 |
| head_front_blink | 752 | 0 | 137 | 0 |
| head_front_sing | 750 | 0 | 246 | 0 |
| head_front_smile | 733 | 0 | 226 | 0 |
| head_high_front | 722 | 0 | 26 | 0 |
| head_profile_l | 697 | 0 | 13,250 | 0 |
| head_profile_r | 711 | 0 | 23,633 | 0 |
| head_q34_high | 698 | 0 | 856 | 0 |
| head_q34_l | 720 | 0 | 1,198 | 0 |
| head_q34_low | 757 | 0 | 1,059 | 0 |
| head_q34_r | 725 | 0 | 1,031 | 0 |
| head_q34_sing | 707 | 0 | 714 | 0 |
| head_q34_smile | 700 | 0 | 997 | 0 |
| zz_neutral_blink | 752 | 0 | 201 | 0 |

[Canonical scores](tmp/astra_c4/ac4z.score.log) · [Independent tag gates](tmp/astra_c4/head_gates.json) · [Exact merge check](tmp/astra_c4/ac4z_union.json) · [Build recipe](tmp/astra_c4/release.sh) · [Render and gate log](tmp/astra_c4/LOG.md)
