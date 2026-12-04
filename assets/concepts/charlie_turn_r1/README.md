# charlie_turn_r1: Charlie turnaround (for the 3D modeller)

Charlie as he looks in the half-2 concept art (size_chart, battle_stationery_before / _sync): dark curls under a beige newsboy cap, charcoal T-shirt, jeans, brown boots, acoustic guitar; gentle, soft half-smile.
References sent: concept crops (refs/ref_chart_head_4x.png, ref_sync_head_4x.png, ref_before_head_4x.png, ref_chart_body.png), the drawn sheet
(refs/ref_drawn_sheet.png = work/concepts/refs/charlie_sheet.png), and Jade's approved views as style / pose / framing guides.
NOT sent: inputs/rna_band*.png, inputs/charlie_youtube_interview.png or any other photograph.
Stylisation was pushed slightly toward Jade's set (eyes a little larger than in the size-chart concept) so the three read as one cast.

Model: `openai/gpt-image-2/edit` on fal.ai (medium 1024x1024 heads, high 1536x1024 body sheets). Only drawings/renders were sent as references, never photographs.
Naming: `_l` = nose points to image-left (camera sees the character's LEFT side), `_r` = nose to image-right.
Head views are 1024x1024, light-grey background, even light. After generation each was scaled/shifted so the eye line sits at y=404 and the chin near y=665
(same anchors as jade_turn_r1, so sets overlay across characters); done by eye, good to about 3-5% (`raw/_normalise.txt`). `head_high_front` is not normalised.
gpt-image-2 on fal is token-billed and the key cannot read the usage API, so per-call prices in `ledger.json` are estimates; the exact figure is on the fal dashboard.
Tool: work/jade_turn_r1/gen.py (TURN_DIR=<this dir>), prompts in work/jade_turn_r1/prompts/.

| file | what | notes |
|---|---|---|
| head_front.png | front, neutral | master (take b) |
| head_q34_l / head_q34_r | three-quarter | |
| head_profile_l / head_profile_r | profile | |
| head_back.png | back | |
| head_q34_high / head_q34_low | 3/4 from slightly above / below | approximate angles |
| head_high_front.png | front from above | cap panels, button and brim; only a mild high angle |
| head_front_nocap.png | front WITHOUT the cap | invented hair under the cap, for the hair modeller only; he wears the cap in every shot |
| head_front_blink.png | eyes closed | |
| head_front_smile / head_q34_smile | smile | |
| head_front_sing / head_q34_sing | singing "ah" | |
| body_turn.png | full body front / 3-4 / side / back, A-pose, no instrument | |
| body_guitar.png | playing the guitar, two views | the two views are nearly the same angle (the second is only slightly turned); the face is a little more realistic (smaller eyes) than the head views |
| sheet.jpg | contact sheet | |

Cost: 18 calls, about $2.24 (2 master takes, 14 head views, body sheet, guitar sheet).
