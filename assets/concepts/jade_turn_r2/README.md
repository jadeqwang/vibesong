# jade_turn_r2: Jade turnaround, round 2

Same views as jade_turn_r1 (approved by Jade 2026-12-04) with her four adjustments:
1. Jacket: stand-up band collar with a snap throat tab, snap epaulets on both shoulders (was a zip jacket with a turned-down collar).
   inputs/jacket-base.png is a PHOTOGRAPH of a person, so it was NOT sent to the model; the jacket was described in words.
2. 1420 MHz patch centred on the orange band of her LEFT sleeve (body_turn, clearest in the side view).
3. Forehead slightly taller, full hair volume; head_front_surprised shows what is left of it with the eyebrows raised.
4. Earlobes: clearly defined, free-hanging, slightly larger (textbook ear). Applied as a second pass (takes `*_e`) to every head view that shows an ear.

Model: `openai/gpt-image-2/edit` on fal.ai (medium 1024x1024 heads, high 1536x1024 body sheets). Only drawings/renders were sent as references, never photographs.
Naming: `_l` = nose points to image-left (camera sees the character's LEFT side), `_r` = nose to image-right.
Head views are 1024x1024, light-grey background, even light. After generation each was scaled/shifted so the eye line sits at y=404 and the chin near y=665
(same anchors as jade_turn_r1, so sets overlay across characters); done by eye, good to about 3-5% (`raw/_normalise.txt`). `head_high_front` is not normalised.
gpt-image-2 on fal is token-billed and the key cannot read the usage API, so per-call prices in `ledger.json` are estimates; the exact figure is on the fal dashboard.
Tool: work/jade_turn_r1/gen.py (TURN_DIR=<this dir>), prompts in work/jade_turn_r1/prompts/.

| file | what | notes |
|---|---|---|
| head_front.png | front, neutral | r2 master |
| head_q34_l / head_q34_r | three-quarter | |
| head_profile_l / head_profile_r | profile | best views of the new earlobe and the epaulet |
| head_back.png | back | band collar and both epaulets; not re-done for ears (none visible) |
| head_q34_high / head_q34_low | 3/4 from slightly above / below | approximate angles, as in r1 |
| head_high_front.png | front from above | parting, hairline |
| head_front_blink.png | eyes closed | |
| head_front_smile / head_q34_smile | closed smile | |
| head_front_sing / head_q34_sing | singing "ah" | |
| head_front_surprised.png | NEW: surprised, brows raised | forehead demonstration |
| head_front_smile_headphones.png | smile with canon headphones | headphones cover part of the collar |
| body_turn.png | full body front / 3-4 / side / back | collar, epaulets, patch and forehead fixed; made BEFORE the earlobe note (ears are a few pixels here) |
| sheet.jpg | contact sheet | |

Known inconsistencies: the throat tab is not identical between views (one snap or two, tab on her left or right, a second small tab on the
other collar end in the front views); the modeller should take ONE tab with two snaps, as in the profile views. The r2 face is drawn a little narrower than r1.
Cost: 33 calls, about $3.19 (2 master takes, 16 head views, 15 earlobe re-takes, 1 body sheet).
