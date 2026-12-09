# Charlie head C8

**Hold the c8 head. Keep the oc5u head on the c7 body.** C8 brings the rear hair within one pixel of the drawn width and puts the cap at the drawn rear extent. Both readers preferred its back and profile to oc5u. Both preferred oc5c in the direct profile comparison. C8 fails the protected facial-feature and below-collar pixel gates. The requested final GLB contains the third trial, ac8c, for review. [Four-view sheet](tmp/astra_c8/ac_jade_sheet.jpg) · [Final trial on oc5u](tmp/astra_c8/build/ac8_final.glb) · [Face-pixel overlay](tmp/astra_c8/view/ac8_final_face_overlay.png)

## Shape and silhouette

All distances refer to the original turnaround pixels. IoU uses the non-background outline above the collar. The rear x measures the cap or hair, whichever projects farthest.

| Measure | Drawing | oc5u | ac8c |
|---|---:|---:|---:|
| Profile cap lower-edge slope | 23.5° | 9.9° | 20.0° |
| Profile rear x | 193 | 198 | 193 |
| Profile rear-low cap row | 146 | 146 | 146 |
| Profile outline IoU | 1 | .8449 | .8568 |
| Profile cap-and-hair IoU | 1 | .6467 | .6896 |
| Back hair width | 130 | 139 | 131 |
| Back bare-nape rows | 20.1 | 21.6 | 20.6 |
| Back hair lightness, L* | 11.3 | 9.7 | 10.5 |
| Back outline IoU | 1 | .9190 | .9221 |
| Front outline IoU | 1 | .9065 | .9014 |
| Three-quarter outline IoU | 1 | .9250 | .9302 |
| Isolated dark speck at x150–152, y137–139 on rear cap | 0 px | 7 px | 0 px |

The oc5c comparison measures .8727 profile outline IoU, rear x191 and 14.4° slope. Its longer bill and small curl behind the cap read closer to the drawing in the blind profile panel. C8 still has a small skin-colored gap under the front brim. [All four views and trials](tmp/astra_c8/measures.json) · [Rear-rim detail](tmp/astra_c8/view/ac8_speck.png)

| Trial | Focus | Profile IoU / slope | Back width / nape | Gate result |
|---|---|---|---|---|
| ac8a | Start with oc5c. Refit ac62’s 16 locks to that groom, bring the side tips inward, and rotate the cap around the rear band using the ac61 tilt. Tuck the upper hair at the rim. | .8744 / 21.0° | 128 / 20.2 | Visible strip of scalp behind the band. Up to 425 triangle contacts in the initial 52-state test. |
| ac8b | Restore the rear seam and seat the contacting ringlets beneath the bill. Preserve source caster bounds to reduce distant shadow differences. | .8659 / 20.8° | 131 / 20.2 | Clear in neutral. Up to 83 contacts under morph or spring motion. |
| ac8c | Keep the front band seated, constrain the groom against both camera-driven hair morphs and curl-bone motion, and retain the original skinned bounds. | .8568 / 20.0° | 131 / 20.6 | Clear in 76 seated-cap states. Protected pixels, full-figure lighting and cap stow still fail. |

All three builds passed the canonical head scorer **39/39 unmasked and 39/39 garment-masked**. The final GLB passed again on the split neutral/expression replay. FCL detected zero cap/hair triangle contacts across the eight body poses, turnaround and portrait samples, head turns and ±15° curl-bone tests with the cap seated. During the separate legacy `HatOff` stow, weights 0, .25, .5, .75 and 1 gave **0, 0, 417, 573 and 214** contacts. Oc5u gave 593, 531, 965, 637 and 522. These are sampled poses. [Per-build gate totals](tmp/astra_c8/gates.json) · [Seated-cap ROM](tmp/astra_c8/ac8c_rom.json) · [Stow samples](tmp/astra_c8/cap_stow.json)

## Blind readers

Two fresh readers independently reviewed side-swapped, lossless A / drawing / B panels. Both identified both byte-identical controls. Cells give c8 wins–losses–ties. Close-ups cropped from the turnaround use its drawing. The three portrait close-ups use the corresponding head drawings.

| Comparison against oc5u | Front | Three-quarter | Profile | Back |
|---|---:|---:|---:|---:|
| Full figure | 1–0–1 | 2–0–0 | 2–0–0 | 2–0–0 |
| Turnaround head detail | 1–1–0 | 2–0–0 | 2–0–0 | 2–0–0 |
| Portrait close-up | 1–1–0 | 2–0–0 | 2–0–0 | — |

Total against oc5u was **19–2–1**. Against oc5c in profile, c8 lost **0–2**. The readers pointed to the shorter projection behind the ear and less uniform nape curls. One reader preferred oc5u in both front close-ups for the continuous fringe beneath its brim. Modeling stopped at the third trial. [Votes and side assignments](tmp/astra_c8/judge/votes.json) · [Reader notes](tmp/astra_c8/judge/reader_notes.md)

## Face and expression pixels

The canonical mask is the union of the filled skin masks in the oc5u and candidate portraits, clipped above the oc5u collar. Any nonzero change in decoded RGB counts. Visible hair was rendered in cyan and cap fabric in magenta in separate material passes. A hair-contact pixel may touch hair in either version, including a two-pixel antialiasing margin. Ear centres and lower-lobe rows subdivide the eligible edge. Eye, brow, nose and mouth guards take priority over hair contact. The profile eye and brow were traced at native size because the projected landmarks misplaced the upper-lid crease.

Of **24,629 changed face-mask pixels**, **24,380** were on the permitted edge and **249** were in strict regions. The full-frame feature test also checks pixels outside the canonical mask, where a dark eyebrow can join the hair. It found **13 eye/upper-lid pixels, 399 brow-guard pixels, 0 nose and 0 mouth**. Those full-frame counts overlap the table. Some brow-guard changes are curl tips overlapping the guard. The 12 remaining strict pixels did not meet the hair-contact test. The cap-only column is zero throughout the final trial.

| Portrait | Hairline | Temple / sideburn | Ear | Jaw outline | Nape | Eye / lid | Brow guard | Other interior |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| front | 1,710 | 24 | 418 | 8 | 6 | 0 | 18 | 0 |
| front blink | 1,538 | 2 | 381 | 13 | 12 | 0 | 16 | 0 |
| front sing | 2,094 | 31 | 444 | 15 | 10 | 0 | 50 | 0 |
| front smile | 1,963 | 127 | 349 | 19 | 7 | 0 | 49 | 0 |
| high front | 884 | 996 | 267 | 10 | 5 | 0 | 0 | 0 |
| profile l | 0 | 64 | 153 | 1 | 17 | 13 | 0 | 3 |
| profile r | 33 | 316 | 261 | 6 | 25 | 0 | 0 | 1 |
| q34 high | 1,668 | 216 | 148 | 5 | 4 | 0 | 2 | 0 |
| q34 l | 1,482 | 99 | 156 | 41 | 6 | 0 | 5 | 0 |
| q34 low | 1,815 | 77 | 199 | 34 | 4 | 0 | 9 | 0 |
| q34 r | 349 | 107 | 178 | 9 | 10 | 0 | 0 | 0 |
| q34 sing | 1,392 | 155 | 143 | 17 | 6 | 0 | 56 | 8 |
| q34 smile | 1,543 | 172 | 72 | 9 | 4 | 0 | 3 | 0 |
| zz neutral blink | 1,641 | 11 | 386 | 5 | 8 | 0 | 16 | 0 |
| **Total** | 18,112 | 2,397 | 3,555 | 192 | 124 | 13 | 224 | 12 |

Blink, sing and smile all retain the original expression geometry but fail the strict interior image check. For example, frontal blink changes 16 brow-guard pixels, frontal sing 50 and frontal smile 49. An unchanged oc5u replay matched the archived baseline in all 14 decoded portraits. The final comparison uses separate neutral and expression launches in the canonical order. [Every changed mask coordinate, grouped by region and inclusive x-run](tmp/astra_c8/ac8_final_pixel_runs.json) · [Native overlays and region-ID maps for each portrait](tmp/astra_c8/view/ac8_final_regions/) · [Feature guards beyond the canonical mask](tmp/astra_c8/ac8_final_features_unmasked.json) · [Protected-feature close-ups](tmp/astra_c8/view/ac8_final_strict_pixels.png)

## Body isolation and handoff

All 14 final portraits matched oc5u below the collar. With the stock lighting, the full-figure views changed **120 front, 207 three-quarter, 90 profile and 0 back** below the collar. Peak channel differences were 10, 12, 14 and 0 out of 255. The c7 integration yielded **168, 192, 70 and 0** in c7’s own four turnaround poses. A paired shadow-disabled diagnostic on ac8b produced zero below-collar changes in all four views. The stock-lit counts decide the gate. In the separate native-scale turnaround skin masks, all 375 changed pixels touched hair, split 147 / 111 / 23 / 94 across the four views. [Every changed below-collar coordinate](tmp/astra_c8/body_pixels.json) · [Supplemental native turnaround face overlays](tmp/astra_c8/view/ac8_turn_face_overlay.png) · [Turnaround face coordinates](tmp/astra_c8/turn_face_pixels.json)

The delta replaces only cap and curl attributes, retains original bounds with zero-area triangles, and appends the 16 skinned nape locks. `combine.py` checks the head topology, source attributes and joint ordering before writing a separate output. It was exercised on both oc5u and the delivered oc7_final. On each source, all **272,834,775** original buffer bytes outside the permitted head ranges matched. The original body meshes, original material records, rig and animations matched as well. [Delta](tmp/astra_c8/build/ac8_head_delta.npz) · [Combine script](tmp/astra_c8/combine.py) · [Review merge on c7](tmp/astra_c8/build/ac8_on_oc7.glb) · [Verification](tmp/astra_c8/delta_verification.json)

Run the tested handoff command from `work/charlie_r1/tmp/astra_c8`.

```bash
source env.sh
"$P" combine.py ../opus_c7/build/oc7_final.glb build/ac8_on_oc7.glb
```

For rebuilding the local delta and evidence, see the [round log](tmp/astra_c8/LOG.md).
