# Charlie body and clothes study

## Round 2

**Candidate ac18.** Both fresh readers chose ac18 over ac09 in front, three-quarter, profile and back. Both recognized their identical-pair controls. The profile sole now lands at the drawn row 949. The rear boots occupy 7,457 px² against 7,264 px² drawn, down from 8,617 px² on ac09. [Four-view sheet and outlines](tmp/astra_body/ac_jade_sheet.jpg) · [Dressed GLB](tmp/astra_body/build/ac18.glb) · [Bare GLB](tmp/astra_body/build/ac18_bare.glb)

### Boot fit, hands and stance

The drawing shows the toe leather and welt from the front and a distinct heel block in profile. I narrowed the rear of the library upper, rebuilt the sole around its footprint with a defined heel and a raised instep, thinned the crossed laces and brought out worn leather at the toe and counter. The denim cuff breaks lower over the boot. Its hem, the laces and the new sole are skinned geometry. The boot finish combines the JMDavis scan with the approved drawing mapped onto its UVs. All views use the same dressed GLB. [Boot crops, drawing / ac09 / ac18](tmp/astra_body/view/ac18_boots.jpg) · [Model credits](../../docs/credits_models.md)

The profile stance needed its own correction. In ac09, the far boot passed through the near one. I brought the far leg back to its own side and adjusted the knees, ankles and toes in the existing turnaround poses. The four cameras retain their original position, orientation, crop and scale. On the fixed poses, Jolt found 388 boot-edge intersections in the ac09 profile and zero in the ac18 profile. It also found zero in the other three ac18 views. [Turnaround poses and cameras](tmp/astra_body/build/ac18_body4.json) · [Jolt boot-pair checks](tmp/astra_body/rom/ac18/boot_pairs/jolt_pairs.json)

I gave each finger its own bend, relaxed the thumb away from the palm and refitted its tip using the four drawings. I updated the 30 finger-joint rest transforms and inverse binds in both assets so the fingers articulate around the new shape. Both wrists retain their ac09 transforms and inverse binds. Every body vertex with zero finger weight retains its ac09 position. [Hand crops, drawing / ac09 / ac18](tmp/astra_body/view/ac18_hands.jpg) · [Geometry checks](tmp/astra_body/ac18_validation.json)

The three-quarter tee hem moved up 5 px. I kept the ac09 high shoulders after a test adjustment altered one antialiased collar-edge pixel in the singing portrait.

### Four-view measurements

Each cell gives **drawing / ac09 / ac18** in the original 1,024 px panels. IoU measures the intersection of the drawing and model masks divided by their union.

| Measure | Front | Three-quarter | Profile | Back |
|---|---:|---:|---:|---:|
| Boot silhouette IoU | 1.000 / 0.689 / 0.798 | 1.000 / 0.721 / 0.814 | 1.000 / 0.467 / 0.843 | 1.000 / 0.664 / 0.850 |
| Visible boot area (px²) | 9,715 / 8,986 / 9,726 | 11,534 / 12,070 / 12,043 | 8,320 / 7,361 / 8,492 | 7,264 / 8,617 / 7,457 |
| Lowest boot row (px) | 946 / 949 / 948 | 953 / 947 / 953 | 949 / 931 / 949 | 945 / 950 / 946 |
| Dark pixels in the lowest 16 boot rows (%) | 17.8 / 71.6 / 21.9 | 13.5 / 23.5 / 16.6 | 10.8 / 18.8 / 14.2 | 7.2 / 53.5 / 35.0 |
| Finger silhouette IoU, aligned at wrist | 1.000 / 0.572 / 0.681 | 1.000 / 0.425 / 0.505 | 1.000 / 0.358 / 0.553 | 1.000 / 0.599 / 0.715 |
| Distal finger envelope (px) | 32.5 / 25.0 / 25.0 | 39.0 / 29.0 / 37.0 | 46.0 / 47.0 / 49.0 | 31.5 / 25.5 / 29.0 |
| Inner knee gap, row 670 (px) | 35 / 36 / 37 | 20 / 22 / 21 | — | 37 / 37 / 36 |
| Inner ankle gap, row 860 (px) | 67 / 69 / 68 | 46 / 50 / 47 | — | 65 / 72 / 64 |
| Center tee hem row (px) | 502 / 502 / 501 | 502 / 513 / 508 | 568 / 494 / 493 | 501 / 501 / 499 |
| High shoulder span, row 268 (px) | 197 / 201 / 201 | 173 / 174 / 174 | 87 / 86 / 86 | 192 / 199 / 199 |

For the dark-sole measure, I counted visible boot pixels below 47 in 8-bit Lab lightness in the lowest 16 rows of each connected boot. It captures how much dark outsole reads at the bottom edge. For each visible hand I aligned its wrist center at row 510, measured skin-silhouette overlap from row 553 downward, then averaged across hands. The finger envelope is the median distance between the outer skin pixels at rows 555–575. [Raw measurements](tmp/astra_body/ac18_measures.json)

Boot overlap improves in every view. The front boot area is within 11 px² of the drawing, the profile is 2.1% larger and the rear is 2.7% larger. The front rim still reads squarer and more even in thickness than the drawing. The three-quarter boot area is 4.4% high. The front knee gap widens 1 px relative to ac09. The three-quarter knee gap and rear ankle gap each move closer to the drawing. The three-quarter tee hem is still 6 px low and the high shoulders still look flatter than drawn.

### Head, motion and blind checks

The canonical scorer passed **39/39 unmasked and 39/39 garment-masked**. All 13 dressed portraits match ac09 pixel for pixel above their independently rendered collar rows. The collar row and count for each view match xcc25 and xcc29, including the original 177 total against bare. The bare head likewise matches the original bare reference above every collar row. I reused the verified bare portraits after confirming the final bare GLB was byte-identical to the one rendered. [Pixel counts and model hashes](tmp/astra_body/ac18_validation.json) · [Score log](tmp/astra_body/ac18_scores.log)

Jolt reran all eight established ROM poses, including the approximate guitar pose. Tee miss counts exactly matched ac09 in every pose. On guitar the foot-and-denim proxy fell from 570 missed rays to 444. In the duplicate proxy-tinted renders, seven poses showed zero exposed shirt-proxy pixels, including guitar and sit. Forward reach showed 43 pixels near the sleeves against 38 in ac09, with a largest patch of 16 px at 600 × 760. I also tested the edges of each boot against the opposite boot’s double-sided triangles. None intersected in the eight poses. [Motion sheet](tmp/astra_body/view/ac18_rom.jpg) · [Jolt garment results](tmp/astra_body/rom/ac18/jolt.json) · [Visible proxy counts](tmp/astra_body/ac18_rom_visible.json)

Two fresh readers independently judged the anonymous A–drawing–B panels at 590 px figure-panel height. Candidate sides were reversed between readers for all four real pairs. Both selected ac18 in every view. They cited the smaller strip of dark front outsole, the outward turn of the rear boot and the relaxed fingers in profile and three-quarter. Both identified the duplicate as indistinguishable. [Blind packets and key](tmp/astra_body/blind_r2/) · [Votes, confidence and reasons](tmp/astra_body/blind_r2/results.json)

## Round 1

**Candidate ac09.** The bare and dressed models use Max’s MPFB body at the inherited 0.9286 scale under Charlie’s p29x1 head. The review sheet pairs the drawing with ac09 in each view. The second row overlays the drawing first with xcc29 and then with ac09. [Turnaround sheet](tmp/astra_body/view/ac09_jade_sheet.jpg) · [Dressed GLB](tmp/astra_body/build/ac09.glb) · [Bare GLB](tmp/astra_body/build/ac09_bare.glb)

At whole-figure scale the larger forearms, softer sleeve and waist folds, and more substantial boots bring the outfit closer to the drawing. Both blind readers picked ac09 in all four views. The largest remaining mismatch is the boot fit in profile and back.

### Model and fit

- **Build and stance.** The drawing’s forearms stay full below the elbow. I enlarged the forearms around the forearm bones, tapered into the wrists, shaped the deltoids, and brought the high shoulder inward and down. Xcc29 was already too wide at that height. The lower sleeve spreads more than the high shoulder. The 1.5° leg roll remains. The inner calf and knee lines move slightly inward. One bilateral correction to the shoulder-to-wrist pose brings the elbow farther back in profile and relaxes the hand. All four cameras retain the inherited crop, position, orientation and scale. [Four fitted poses and cameras](tmp/astra_body/build/ac_body4_shots.json)
- **Tee.** The CC0 male_casualsuit04 mesh gains room below the arm, a pitched sleeve opening, a fuller chest in depth, and small folds just above the hem. The charcoal albedo carries heather, a set-in sleeve seam, a knit-band treatment and registered waist folds from the turnaround. The low-angle side panels blend into a quieter cotton texture. The inherited top collar edge retains its original sampling. Torso triangles previously assigned to arm skin return to the concealed shirt proxy.
- **Jeans.** The existing denim mesh gains a more regular cuff ring with an inward fabric return, a slight break above the boot and hem stitching. The denim UVs carry the drawing’s wear, fly and side seams. Twin topstitch lines define the rear patch pockets. Belt-loop details are mainly under the tee. Waistband, pocket and loop treatments are textured.
- **Boots.** The fitted JMDavis WorkBoot retains its library upper. The fit adjusts toe spring, heel counter, instep, sole width and toe-out. Added skinned cords cross the tongue, and tread blocks and a layered welt distinguish the sole from the brown leather. The boots use a rougher, low-specular material. [Model credits](../../docs/credits_models.md)
- **Bare asset and look.** “Bare” follows the handoff convention of the skinned body with its underlying MakeHuman proxy surfaces. It has the same skeletal hierarchy, arm sculpt and arm skin treatment as the dressed candidate. The turnarounds use Charlie’s project viewer, its garment-hide patch and this material look. [Look](tmp/astra_body/ac_look.json) · [Viewer patch](tmp/astra_body/patch/viewer_xcc_hide.py)

The interrupted intermediates were excluded. Before sculpting I reran the full xcc29 recipe inside the Astra folder. The rebuilt GLB and xcc29 had identical SHA-256 hashes of `12eeba7eb33cb924efd78b21f11b0109795bc03c38e0dfe9d397d0c08f0945aa`. The regenerated pre-dress garment NPZ also matched the saved xcc29 NPZ byte for byte. All candidate and scoring outputs live in the Astra folder.

A bind-pose section through the middle of the upper arm measures 24.5 cm around on xcc29 and 25.9 cm on ac09. At 36% of the elbow-to-wrist distance, the forearm grows from 20.8 to 24.6 cm. These convex-section perimeters measure the actual body independently of the cameras and shirt. [Mesh sections](tmp/astra_body/ac_girth.json)

### Four-view measurements

Each cell gives **drawing / xcc29 / ac09**. Rows refer to native 1,024 px turnaround panels. The camera, crop and vertical scale are identical between candidates. The same material-ID thresholds are used for both renders. Values at a named row are medians across seven rows. Each arm width averages the visible horizontal skin runs, so a profile width describes the near arm. The shoulder and sleeve measures span the tee at that height.

| Measure | Front | Three-quarter | Profile | Back |
|---|---:|---:|---:|---:|
| High shoulder span, row 268 (px) | 197 / 214 / 201 | 173 / 185 / 174 | 87 / 84 / 86 | 192 / 211 / 199 |
| Outer sleeve span, row 330 (px) | 250 / 241 / 241 | 215 / 209 / 211 | 112 / 114 / 121 | 245 / 237 / 238 |
| Exposed upper arm, row 373 (px) | 41 / 42 / 42.5 | 37.5 / 35.5 / 30 | 43 / 43 / 43 | 41 / 41.5 / 41.5 |
| Forearm, row 423 (px) | 45.5 / 38.5 / 45 | 43.5 / 37.5 / 42.5 | 43 / 35 / 43 | 45.5 / 38.5 / 44.5 |
| Tee span, rows 375–381 (px) | 135 / 158 / 158 | 130 / 144 / 147 | 113 / 103 / 111 | 133 / 155 / 157 |
| Tee waist span, row 460 (px) | 153 / 148 / 151 | 138 / 143 / 149 | 118 / 122 / 124 | 152 / 146 / 150 |
| Tee hem row across central 40% (px) | 502 / 502 / 502 | 502 / 513 / 513 | 499 / 495 / 495 | 501 / 501 / 501 |
| Inner knee gap, row 670 (px) | 35 / 46 / 36 | 20 / 30 / 22 | — | 37 / 47 / 37 |
| Inner ankle gap, row 860 (px) | 67 / 64 / 69 | 46 / 50 / 50 | — | 65 / 66 / 72 |
| Visible boot area (px²) | 9,715 / 7,082 / 8,986 | 11,534 / 10,004 / 12,070 | 8,320 / 6,792 / 7,361 | 7,264 / 7,000 / 8,617 |
| Lowest boot row (px) | 946 / 950 / 949 | 953 / 952 / 947 | 949 / 929 / 931 | 945 / 947 / 950 |

| Measure | Front | Three-quarter | Profile | Back |
|---|---:|---:|---:|---:|
| Tee silhouette IoU | 1 / .892 / .907 | 1 / .869 / .869 | 1 / .656 / .763 | 1 / .912 / .917 |
| Jeans silhouette IoU | 1 / .904 / .886 | 1 / .814 / .825 | 1 / .708 / .725 | 1 / .902 / .882 |
| Boot silhouette IoU | 1 / .595 / .689 | 1 / .535 / .721 | 1 / .387 / .467 | 1 / .586 / .664 |
| Interior tee contrast (L channel RMS) | 5.7 / 3.7 / 4.5 | 6 / 3.8 / 4.3 | 9 / 7 / 8 | 6.1 / 4 / 5 |
| Cuff edge irregularity (px RMS) | 1.2 / 1.7 / .460 | 1.1 / .870 / .360 | 1.4 / 1.1 / .400 | .310 / .560 / .240 |

IoU compares visible material pixels with the drawing’s supplied segmentation in the original crop. A shifted boot loses overlap even when its size matches. The contrast measure uses the difference between 1 px and 7 px Gaussian blurs of 8-bit Lab lightness, inside the eroded tee from rows 275–485. It captures both folds and texture. Cuff irregularity measures the denim edge immediately over a boot, subtracts a 4 px Gaussian-smoothed hem curve and reports the RMS residual over contiguous runs. [Raw measurements](tmp/astra_body/ac_measures.json)

### Motion and head verification

Jolt used double-sided triangle surfaces skinned from the exported GLBs in each established pose. From each of 2,071 shirt-proxy vertices, it cast along the posed surface normal, from 1 mm inside the body to 60 mm outside. The table counts rays with no garment hit. Repeating the test on the rebuilt xcc29 reproduced its recorded eight counts exactly. The legs use a hidden full-foot denim proxy. Its raw counts and the tee counts are preserved in the Jolt output. The renders are the check for visible openings. [Jolt output](tmp/astra_body/rom/ac09/jolt.json) · [Eight rendered poses](tmp/astra_body/view/ac09_rom.jpg)

| Pose | xcc29 | ac09 |
|---|---:|---:|
| apose_drawing | 205 | 218 |
| arms_down | 236 | 244 |
| arms_up45 | 182 | 172 |
| guitar_approx | 208 | 213 |
| reach_fwd | 194 | 202 |
| rest_T | 172 | 172 |
| sit | 255 | 257 |
| stride | 208 | 215 |

At rest, all 172 missed rays on ac09 originate beyond the fitted shirt openings (134 beyond the sleeves and 38 below the waist). With raised arms the split is the same. The guitar pose has 52 misses inside the nominal shirt region against 48 on xcc29, and sitting has 96 against 90. This bind-space classification uses the local height or arm-axis distance of the nearest rim angles. A ray miss measures clearance in one direction. [Misses by region](tmp/astra_body/ac_rom_regions.json)

At 600 × 760 px, a separate posed-triangle visibility test found 35 skin-coloured side-torso pixels in the T-pose and 46 with raised arms on the earlier ac08 fit. After returning 222 mistakenly assigned torso triangles to their original proxy material, ac09 has zero skin-coloured torso pixels in that region in all eight poses. [Visibility check](tmp/astra_body/ac_rom_skin.json)

The duplicate renders tint the underlying proxy green. At 600 × 760 px, the highest visible count below row 145 was 38 pixels in reach fwd. The exposed patches are around the sleeves. The largest is 19 pixels. Seven poses, including the guitar pose, showed zero. At whole-figure scale, the shirt bunches at the shoulders with the arms raised and the jeans stay over the boot tops when seated. [Per-pose proxy counts](tmp/astra_body/ac_rom_visible.json)

The canonical head scorer passed **39/39 unmasked and 39/39 garment-masked**. All 13 collar rows and per-view changed counts match xcc25 and xcc29. The sum against the official bare reference is 177. Above those rows, the dressed render differs from xcc29 in **0 RGB pixels** across all views. The new bare render differs from the original bare in **0 RGB pixels** in the same region. [Pixel comparisons and GLB hashes](tmp/astra_body/ac_validation.json) · [Score log](tmp/astra_body/ac09_scores.log)

The two GLBs also passed accessor-length, index-bound and skin-weight checks. Direct comparison verified the original skeleton nodes and skin, 840 inherited mesh accessor references (including morphs) and 27 inherited base-colour textures in each asset. [Binary head-asset check](tmp/astra_body/ac_head_data.json)

### Blind whole-figure reading

Two fresh readers saw independently shuffled, anonymous A–drawing–B panels at 590 px per panel. Every real pair was side-swapped between readers. Each packet included a duplicate-image control. The readers returned their choices before the key was decoded. [Packets and key](tmp/astra_body/blind/) · [Votes and observations](tmp/astra_body/blind/results.json)

| Drawing view | Maple packet | Cedar packet |
|---|---|---|
| Front | ac09 | ac09 |
| Three-quarter | ac09 | ac09 |
| Profile | ac09 | ac09 |
| Back | ac09 | ac09 |
| Identical control | Indistinguishable | Indistinguishable |

### Remaining differences

Both readers rated the profile comparison at 4/5 confidence. They rated the other three comparisons at 5/5.

The front forearm is now 45 px across against 45.5 px drawn. In profile the chest-depth span moves from 103 to 111 px against 113 px drawn, and the near forearm’s median horizontal offset falls from 21.8 to 8.5 px. The three-quarter exposed upper arm still measures narrow near the sleeve. The high shoulders remain flatter in front and back, and the hands read more open than the drawing.

Boot silhouette overlap improves in all four views. The back boot area is around 19% above the drawing and the profile area around 12% below. The profile sole ends at row 931 against 949 drawn, and the front still shows more underside. Jeans acquire more readable construction and a closer knee gap, while their front and back material-outline IoUs fall slightly. The three-quarter tee hem is still 11 px low. The rebuilt cuff has less fine variation than the drawing in front and profile. The tee’s interior contrast improves in every view and remains below the drawing.
