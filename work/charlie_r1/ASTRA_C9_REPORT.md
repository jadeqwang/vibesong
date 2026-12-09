# Charlie c9 body — one standing pose

**Delivered `tmp/astra_c9/build/ac9_final.glb` and `ac9_final_views.json`** (tested tag `ac9x8`). Select the embedded `Charlie_Standing` clip for the drawn stance. Its left knee bends 2.56° and its right knee 3.68°. Both boot meshes touch the same floor at y = 0 in all four views. The eight-angle strip in [the review sheet](tmp/astra_c9/ac_jade_sheet.jpg) holds the arms, legs, lens, pitch and target fixed.

Four fresh blind readers preferred ac9 in **11 of 16 whole-figure comparisons** and oc7 in **11 of 16 leg close-ups**. Overall the vote was 16–16, with all eight identical-pair controls recognized.

## Why oc7 needed different knees

The drawing supports a shared leg length. The crotch sits 44.3–45.2% of the way up the dressed figure across the four readings. There is no comparable 40° change in the drawn knees. Front and back give particularly reliable crotch landmarks at the same row, 554. The drawn near and far soles in three-quarter are about 17 px apart vertically. The trouser creases and the hidden ankle joints are less certain than the soles.

Two separate errors appear when the hips and head stay in place. With the original **unposed** oc7 mesh in its four original cameras, the lowest boot rows are 963.5 / 950.8 / 941.9 / 962.1. The drawing reads 944 / 950 / 949 / 944. Front and back overshoot by 18–20 px while profile undershoots by 7 px. A uniform leg shortening alone would move all four projections in the same direction. Applying the fitted common leg rotations to the original proportions and viewing them through the **new** cameras still puts the lowest sole at 962.5 / 968.9 / 965.7 / 961.0. Relative to the fixed head and pelvis, the original straighter leg chains reach too far.

The old front camera looked up 9.2°. Its orthographic projection applied that angle to shoes and face alike. The first common-stance orthographic fit improved the three-quarter legs, but lost all eight whole-figure comparisons with two readers. A perspective fit can see the upper face from below and the boots from above in one exposure. It recovered the three-quarter tee IoU from .847 on that orthographic candidate to .923. These are fitted camera parameters. The drawing supplies no lens metadata, and the hidden joint heights do not uniquely determine a focal length or bone length.

The 2–6 cm lifts reported for oc7 describe **ankle pivots**. They do not measure outsole elevation. For example, the front ankle pivots were at 130 and 134 mm, while the actual lowest sole vertices were at −25 and −17 mm. Separate per-view foot counter-rotations had masked that difference.

## Drawing and body proportions

Native 1024-pixel rows increase downwards. Each cell gives **drawing / oc7 / ac9**. Cap top includes the button. Head bottom uses the chin in the first three views and the visible mid-nape hairline in back. The model crotch is the projected bottom center inseam. Jeans can overlap below the actual seam, especially in the three-quarter view. Knee and ankle rows are joint projections, averaged bilaterally in front and back and taken on the near leg in three-quarter and profile.

| View | Cap top | Chin or nape | Crotch | Knee | Ankle | Lowest sole |
|---|---|---|---|---|---|---|
| Front | 64 / 64 / 65 | 215 / 205 / 207 | 554 / 560 / 560 | 698 / 692 / 696 | 890 / 880 / 878 | 944 / 946 / 947 |
| Three-quarter | 71 / 69 / 71 | 212 / 217 / 210 | 553 / 570 / 560 | 699 / 703 / 698 | 897 / 884 / 883 | 950 / 953 / 953 |
| Profile | 71 / 71 / 71 | 208 / 216 / 218 | ~555 / 571 / 564 | 700 / 698 / 703 | 901 / 886 / 892 | 949 / 949 / 950 |
| Back | 67 / 65 / 67 | 209 / 207 / 210 | 554 / 564 / 565 | 684 / 694 / 704 | 899 / 888 / 889 | 944 / 944 / 946 |

The independent drawing read estimates ±1 px for cap top, ±1–3 px for chin/nape, ±2 px for soles, ±12–14 px for knees and ankles. The crotch uncertainty is ±2 px in front/back, ±8 in three-quarter and ±20 in the occluded profile. The three-quarter far ankle and sole read 883 and 933. The automated drawing mask includes a few extra edge pixels compared with the visual sole landmarks.

The ratios below use the cap-to-lowest-sole span in the preceding table, calculated before rounding the model projections. Head height is the cap-to-chin/nape span. The other heights are measured upwards from the sole. Values are percentages, again **drawing / oc7 / ac9**.

| View | Head height | Crotch height | Knee height | Ankle height |
|---|---|---|---|---|
| Front | 17.2 / 15.9 / 16.1 | 44.3 / 43.8 / 43.9 | 28.0 / 28.8 / 28.5 | 6.1 / 7.5 / 7.8 |
| Three-quarter | 16.0 / 16.8 / 15.8 | 45.2 / 43.3 / 44.6 | 28.6 / 28.3 / 29.0 | 6.0 / 7.8 / 7.9 |
| Profile | 15.6 / 16.5 / 16.7 | 44.9 / 43.1 / 43.9 | 28.4 / 28.6 / 28.1 | 5.5 / 7.1 / 6.6 |
| Back | 16.2 / 16.2 / 16.2 | 44.5 / 43.3 / 43.4 | 29.6 / 28.4 / 27.5 | 5.1 / 6.4 / 6.5 |

## Rig, neutral stance and body registration

Actual joint-to-joint thigh length went from 371.1 to 360.3 mm. Shin length went from 364.5 to 348.4 mm. The hip socket remains at 812.3 mm and the pelvis pivot at 864.2 mm. Jeans, boots and the covered body follow the changed segments. Two trial builds established the bind choice. Baking the narrower drawn stance directly into the bind caused boot intersections when the existing sit and guitar poses rotated the hips inward again. The delivered wider bind retains the shared standing pose as an ordinary glTF clip and an explicit rotation set in the body views. The wider bind itself has about 3.4° of knee bend. Loading the embedded clip versus applying the JSON rotations reproduces all boot vertices within 0.000004 mm.

| View | oc7 knee L / R | ac9 knee L / R | oc7 ankle y L / R, mm | ac9 ankle y L / R, mm |
|---|---|---|---|---|
| Front | 43.17° / 42.94° | 2.56° / 3.68° | 130 / 134 | 105 / 104 |
| Three-quarter | 25.27° / 28.85° | 2.56° / 3.68° | 98 / 120 | 105 / 104 |
| Profile | 4.22° / 1.57° | 2.56° / 3.68° | 78 / 81 | 105 / 104 |
| Back | 15.89° / 21.18° | 2.56° / 3.68° | 95 / 98 | 105 / 104 |

All 12 full-body, ID and boot-close shots have identical lower-body rotations. The four registered views retain oc7’s corresponding arm and hand poses. The separate turntable uses the front arm and hand pose for all eight angles.

| View | oc7 yaw / pitch / ortho height | ac9 yaw / pitch | ac9 distance / vertical FOV | ac9 target xyz, m |
|---|---|---|---|---|
| Front | −0.0° / −9.2° / 1.900 m | −1.2° / −0.0° | 5.136 m / 21.43° | −.0031, .8030, −.0034 |
| Three-quarter | 30.0° / 0.8° / 1.950 m | 33.8° / −1.2° | 4.143 m / 26.58° | .0002, .8053, −.0000 |
| Profile | 96.1° / 0.2° / 1.98 m | 91.2° / −2.0° | 6.105 m / 18.07° | .0042, .8124, .0364 |
| Back | 182.4° / 4.8° / 1.92 m | 178.0° / 4.4° | 22.148 m / 4.98° | −.0006, .8156, −.0010 |

**Body-view head-pixel proof.** Above the first tee row (226 / 227 / 226 / 227), comparing original oc7 with registered ac9 changes 16,039 / 16,976 / 18,037 / 15,892 beauty pixels. The corresponding ID counts are 16,039 / 16,975 / 18,037 / 15,892. I rendered the oc7 GLB again in the four new cameras with its original poses. Against that camera-only control, ac9 changes **0 beauty pixels and 0 ID pixels above the collar in every view**. [Per-view audit](tmp/astra_c9/build/ac9_final_audit.json)

## Shape and image measurements

The boot correction narrows the inner heel, with a maximum boot displacement of 9.74 mm. Cuff correction is at most 1.93 mm. The tee and its covered body were drawn in through a narrow chest band. Transferring the original knitted-shirt normals across that band removes a dark horizontal shading line. The belly retains oc7’s projection within 1–2 px at profile row 380. At row 320 the profile chest width is **112 / 121 / 113 px**. Its two edges in ac9 are each 2–3 px to the right of the drawing. Back boot IoU is **.858**, up from oc7’s .832 and above the earlier oc5u .846.

| Measure, drawing / oc7 / ac9 | Front | Three-quarter | Profile | Back |
|---|---|---|---|---|
| Legs + boots IoU from row 600 | 1 / .900 / .896 | 1 / .898 / .928 | 1 / .909 / .895 | 1 / .897 / .908 |
| Jeans IoU from row 600 | 1 / .895 / .892 | 1 / .885 / .922 | 1 / .893 / .894 | 1 / .889 / .908 |
| Boot IoU | 1 / .868 / .870 | 1 / .879 / .876 | 1 / .863 / .874 | 1 / .832 / .858 |
| Boot area, px² | 9715 / 9922 / 10073 | 11534 / 11574 / 12227 | 8320 / 7992 / 8199 | 7264 / 7595 / 7463 |
| Mean absolute sole-edge error, px | 0 / 1.73 / 2.99 | 0 / 1.18 / 1.91 | 0 / 1.54 / 2.08 | 0 / 1.88 / 2.01 |
| Tee IoU | 1 / .894 / .920 | 1 / .900 / .923 | 1 / .811 / .892 | 1 / .921 / .925 |
| Jeans width at row 740, px | 64,68 / 68,66 / 62,60 | 64,66 / 61,70 / 65,72 | 75 / 82 / 86 | 67,66 / 65,65 / 61,63 |

The actual lowest segmented soles, in screen left-to-right order, are 946,947 / 937,953 / 950 / 946,946 in ac9. The drawing mask gives 945,946 / 935,953 / 949 / 944,945. The contact landmarks therefore land within 2 px of the mask, while the full sole contours deviate by up to 2.99 px on average. The profile jeans are 11 px wider than drawn at row 740. In back, the knee center projects 20 px lower than the reader’s estimate. [Native measurements](tmp/astra_c9/build/ac9_final_measurements.json)

## Blind readers

The drawing was in the middle of every trial. Each pair of readers saw opposite candidate sides, randomized trial order, four whole figures and four leg close-ups. Each packet had two additional, byte-identical controls. The earlier orthographic build scored 5 wins and 11 losses, including 0–8 at figure scale, with all four controls passing. Four fresh readers judged the delivered perspective build. The counts below are ac9 wins / oc7 wins / ties.

| View | Whole figure | Legs close-up |
|---|---|---|
| Front | 3 / 1 / 0 | 0 / 4 / 0 |
| Three-quarter | 2 / 2 / 0 | 0 / 4 / 0 |
| Profile | 4 / 0 / 0 | 2 / 2 / 0 |
| Back | 2 / 2 / 0 | 3 / 1 / 0 |
| **Total** | **11 / 5 / 0** | **5 / 11 / 0** |

All eight final controls returned Same. The most consistent remaining objection is the front toe direction and cuff break. Readers preferred oc7’s outward-facing boots in front and the near-cuff overlap in three-quarter. All four preferred ac9’s planted profile at figure scale. [Decoded votes](tmp/astra_c9/judge_final/votes.json)

## Validation and c8 handoff

- Canonical head scores are **39/39 unmasked and 39/39 garment-masked**. The scorer’s 39 are scored cells. The underlying 13 portrait/expression PNGs plus three warmups, each in beauty and ID, are **32/32 byte-identical** to oc7f, with zero changed pixels. [Gate results](tmp/astra_c9/proof/runs/ac9x8/summary.json)
- Zero visible charcoal-proxy pixels in all eight standard ROM poses, including sit and guitar, and all four additional sampled walk-strum poses. A 2.99 mm maximum inset on 27 concealed waistband vertices resolved a six-pixel leak in the 1.95 s strum sample. Jolt found **0 opposing-boot hits in 426,012 edge tests over 16 poses**. The 0.65 s cross-step produced 1,300 hits on oc7 and zero on ac9. These tests sample poses and visible coverage. They do not certify every point of an animation or every hidden garment surface.
- The production A5 and C finger rotations were authored on another Charlie hand bind. The shipping fret code reproduces oc7’s 205–234 mm error when those original sidecars are used directly on this rig. Two compatible [A5](tmp/astra_c9/proof/guitar/pose_charlie_acoustic_A5.json) and [C](tmp/astra_c9/proof/guitar/pose_charlie_acoustic_C.json) sidecars are supplied. Across 82 recorded shoulder poses, the worst pressing finger’s p95 contact error is **3.41 mm / 1.55 mm**, within the project’s 4 mm threshold. The native hand’s corresponding figures were 8.38 / 7.32 mm. Estimated maximum hand penetration into the guitar neck at the fitted pose is 0.99 / 0.20 mm. Full-scene instrument placement, strap motion and picking-hand contact remain untested. [Runtime measurements](tmp/astra_c9/proof/guitar/runtime_ac9x8.json)
- I ran c8’s own `combine.py` and `ac8_head_delta.npz` on the final body into a temporary proof copy. Its source hash checks passed. The merged copy contains the new nape mesh and retains the exact body geometry, inverse binds, and standing clip. The delivered GLB contains the oc7 head. The combined look was not judged in this body round. [Merge proof](tmp/astra_c9/build/ac9x8_c8_compat.json)

## Files and reproduction

- [Body GLB](tmp/astra_c9/build/ac9_final.glb) · [body and boot cameras](tmp/astra_c9/build/ac9_final_views.json) · [fixed-pose turntable cameras](tmp/astra_c9/build/ac9_final_turn.json) · [drawing, outlines and turntable](tmp/astra_c9/ac_jade_sheet.jpg)
- Final GLB SHA-256 `a4f1f038efb314d52f8c53b2a64e9739a36162a55828307d351e79c9d94a9181`. Views SHA-256 `9b26e3924c07e8beacabfe960ee3b7b9eebdbc82a9b283ab90f4142f11f6f876`.
- `tmp/astra_c9/scripts/replay.sh` rebuilds the candidate from oc7, the saved numerical fit and the camera file, and compares all three outputs byte-for-byte. For a new work folder, run `scripts/prepare_viewers.sh` to recreate the private no-focus viewer from oc7. The local beauty renders are in `tmp/astra_c9/r_ac9x8/`; the eight neutral angles are in `r_turn8/`. The numeric gate runner, chord sidecars and their reproduction instructions are under `proof/`. The JPEG and GLBs are local deliverables. The commit contains text only.
