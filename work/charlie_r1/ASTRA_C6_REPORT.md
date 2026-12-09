# Charlie turnaround · Astra C6

**Retain oc5u.** Both blind readers preferred the new rear locks in ac62 from the back. Both preferred oc5u in profile, and ac62 changed 120 protected pixels. The two rear-groom approaches and the independent cap trial are held back. The sheet shows the drawing and the newest trial, ac62, at oc5u’s four turnaround cameras. [Jade sheet](tmp/astra_c6/ac_jade_sheet.jpg) · [Retained oc5u](tmp/opus_c5/head/build/oc5u.glb) · [Held-back ac62](tmp/astra_c6/build/ac62.glb)

## What changed

| Trial | Change | Result against oc5u |
|---|---|---|
| ac60 rear sculpt | Reshaped three rows of existing rear ringlet clusters, turning lateral tips inward and staggering the nape. | Bare-neck rows moved from 21.6 to 19.6 against 20.1 drawn. Skin showed through beneath the cap. Back outline IoU fell from .9190 to .9101. Both readers preferred oc5u from the back and ac60 in profile. |
| ac61 cap | Rotated the cap 7° about a transverse axis at the front brim and tucked upper rear hair. | Profile rim slope improved from 9.9° to 16.2° against 23.5° drawn. The rear edge fell from the correct row 146 to 157. The pivot held its axis fixed, but the front band moved and the crown read too low from the front. Both readers saw curls crossing the cap in profile. |
| ac62 new rear locks | Built 16 tapered, round-section locks with 4,800 skinned vertices. Their paths follow the drawn rear curls. Hair-only drawing samples supply their color. The new mesh uses weights sampled from the rear groom. | Back hair lightened from L* 9.7 to 10.3 against 11.3 drawn. Nape coverage and back outline improved. Back width stayed 139 px against 130 drawn. The profile reached x 200 against 193 drawn and 198 before. |

For ac62, all original mesh records, skinning, materials, images, animations and 274,871,512 original binary-buffer bytes are identical to oc5u. The new rear geometry changes what is visible around the ears and neck in the front and oblique views. [Geometry verification](tmp/astra_c6/ac62_geometry.json) · [Changed-pixel close-ups](tmp/astra_c6/view/ac62_face_edges.jpg)

## Turnaround measurements

Each cell gives **drawing / oc5u / ac62**. Distances and rows are native turnaround pixels. The outline uses Opus’s non-background head region above the collar. The cap-and-hair IoU uses the separate material-color masks.

| Measure | Front | Three-quarter | Profile | Back |
|---|---|---|---|---|
| Head outline IoU | 1 / .9065 / .9082 | 1 / .9250 / .9255 | 1 / .8449 / .8419 | 1 / .9190 / .9205 |
| Cap-and-hair IoU | 1 / .5703 / .5716 | 1 / .7397 / .7414 | 1 / .6467 / .6426 | 1 / .8225 / .8291 |
| Rightmost cap or hair x | 271 / 271 / 271 | 242 / 248 / 248 | 193 / 198 / 200 | 263 / 266 / 266 |
| Lowest hair row | 205 / 202 / 203 | 210 / 205 / 205 | 208 / 208 / 208 | 209 / 208 / 208 |
| Hair width | 137 / 141 / 141 | 132 / 149 / 149 | 128 / 140 / 142 | 130 / 139 / 139 |
| Visible bare-neck rows | 42 / 48 / 48 | 47 / 45 / 45 | 23.6 / 26.0 / 26.0 | 20.1 / 21.6 / 20.5 |
| Projected lower-rim slope | 0.8° / 3.7° / 3.7° | 11.5° / 2.3° / 2.3° | 23.5° / 9.9° / 9.9° | 2.5° / −5.9° / −5.9° |
| Mean hair L* | 12.4 / 10.4 / 10.4 | 12.8 / 10.3 / 10.3 | 12.1 / 8.4 / 8.7 | 11.3 / 9.7 / 10.3 |

Rightmost x is the anatomical rear extent in profile. Front and three-quarter neck spans use the chin shadow to the shirt across five central neck columns. Profile uses hair above the rear neck at x 144–150. Back uses Opus’s original 25-column nape measure. Rim angle is an image-space fit to the lower edge over 35–95% of cap width in profile and three-quarter and 10–90% in front and back. The latter two describe lateral slope. Opus’s masks and profile metric are unchanged. [All five measurements per view, including ac60 and ac61](tmp/astra_c6/measures.json)

## Blind comparisons

Two fresh readers saw the drawing in the middle, opposite A/B assignments and one identical-pair control each. Counts are trial wins, losses and ties against oc5u.

| Trial | Front | Three-quarter | Profile | Back | Total W–L–tie |
|---|---|---|---|---|---|
| ac60 rear sculpt | — | — | 2–0 | 0–2 | 2–2–0 |
| ac61 cap | 0–2 | 1–1 | 2–0 | 2–0 | 5–3–0 |
| ac62 new rear locks | — | — | 0–2 | 2–0 | 2–2–0 |

Both controls were called identical. The readers singled out the overlapping turns and irregular nape in ac62. In profile they preferred oc5u’s shorter projection and scalloped edge. [Reader notes](tmp/astra_c6/judge/reader_notes.md) · [Side assignments](tmp/astra_c6/judge/key.json) · [Votes](tmp/astra_c6/judge/votes.json)

## Gates and failure locations

The protected mask is the union of the baseline and candidate face masks, clipped above the baseline collar, across the 13 portraits and neutral blink. Every pixel with a nonzero RGB difference counts. The cap was also inspected across all 14 head images and the four turnaround views. [Cap portraits](tmp/astra_c6/view/ac61_all_portraits.jpg)

| Trial | Changed above collar | Inside protected face | Where |
|---|---:|---:|---|
| ac60 | 192,606 | 802 | Hair against the ears, jaw and neck. The profiles account for 143 left and 141 right. |
| ac61 | 1,456,800 | 300 | Primarily exposed forehead at the front band in high and three-quarter views, plus ear and temple edge pixels. |
| ac62 | 33,032 | 120 | Underside of the earlobe in front and blink, edge below the ear toward the jaw in three-quarter, and five neck-edge pixels in right three-quarter. Both profiles had zero protected changes. |

For ac62 the nonzero counts were front 9, front sing 15, front smile 12, high front 13, high three-quarter 11, low three-quarter 18, right three-quarter 5, three-quarter sing 22, three-quarter smile 9 and neutral blink 6. Each coordinate file lists every affected protected pixel as zero-based (x, y). Lossless above-collar maps for all 14 views use gray for any change and white for a protected change. [ac60 coordinates](tmp/astra_c6/ac60_face_pixels.json) · [ac61 coordinates](tmp/astra_c6/ac61_face_pixels.json) · [ac62 coordinates](tmp/astra_c6/ac62_face_pixels.json) · [Pixel maps](tmp/astra_c6/view/changed_pixels)

All three trials scored **39/39 unmasked and 39/39 garment-masked**. Each had **0 visible proxy pixels in all eight motion poses** and **0 opposing-boot hits in all 12 Jolt tests**. The retained oc5u already passed the same gates in C5. The protected face-pixel requirement disqualified all three C6 trials. In the ac62 turnaround, five profile pixels below row 230 differed from oc5u (rows 752–831, maximum channel difference 7/255). Their cause was unverified. The other three views matched below that row. [Per-tag gate results](tmp/astra_c6/gates.json)

## Remaining gaps

The back still fans sideways below the rim, the small dark speck persists at the left rear cap edge, and the profile needs more tilt at the existing rear-low row. The stop rule was reached after the two independent rear grooms. Boots were untouched. Opus measured front boot area at 9,715 px² drawn and 10,544 px² in oc5u. The 36/38 versus 39/45 toe-cap heights in the C5 report are from the three-quarter view. [Opus C5 measurements](OPUS_C5_REPORT.md)
