# PixelLab character rebuild (started 2026-11-23)
Goal: rebuild Jade / Charlie / Max (ex-Ricky) as PixelLab v3 characters, 88px (2 gens each), side view, high detail.
Trial: 40 gens, 1 concurrent job. Sources: inputs/*_anime.png; Jade canon in memory jade-character-rules.
Characters (PixelLab ids):
- Max: 91c08b63-cedd-4bb1-9625-eaa598af85da done, downloaded to assets/sprites/pixellab/max
- Charlie: 173eff39-2bbe-454a-a7f6-28359b055e22 (done, downloaded)
- Jade: (pending)
Next: review base rotations, then 1-2 animations each (idle/strum, run).
2026-11-23: plan upgraded to Tier 1 (2000 gens to 2026-12-23, concurrent jobs OK).
- Jade: 660905c5-039e-4e66-9bf1-f9a51ef3c321 (queued)
- Charlie v2 (beige cap fix): 68b2c111-d8f4-41c3-8ce7-034eb4020f14 (queued)
- Max v2 (natural-wood guitar fix): c8ea80d2-a412-4a4e-9878-fee1d1404ac6 (queued)
Review: Max v1 good but sunburst guitar -> v2 queued. Charlie v2 = beige cap, KEEP (assets: charlie_v2/). Charlie v1 = grey cap (reject).
Jade v1 (jade/) REJECT: headphones on ears, pencils unreadable, loose strands + bun. Retries: v2a 28b9b22e-98d0-47b5-b4a9-6f02812b5649, v2b 08ea4d38-7c36-496f-8776-2a483060160b.
Animation targets (from existing strips): idle, run, jump, back, back_run, hang, read, victory; Max: strum, power_chord, sustain, dangle(_play); Charlie: jam, hat_throw etc; Jade: sing, drum, draw, erase.
PICKS: Max v2 c8ea80d2-a412-4a4e-9878-fee1d1404ac6 (max_v2/), Charlie v2 68b2c111-d8f4-41c3-8ce7-034eb4020f14 (charlie_v2/), Jade v2a 28b9b22e-98d0-47b5-b4a9-6f02812b5649 (jade_v2a/). Jade v2b = chibi, reject.
Jade v2a todo: headphones around neck not visible; jacket back missing pale-blue dot + RARE EARTH (pixel fix via workbench).
Anims queued: Max idle(E,W,S,N) group 77290a02..., Max run(E,W,N) group 0891d5f4...; Charlie idle group 09891fbc...; next: Charlie run, Jade idle+run.
Anims done (all 3): idle E/W/S/N, run E/W/N. Previews in previews/. Review: Max run+idle good; Charlie run east = guitar missing in frames 0-1 (redo); Jade run = pencils merge into one yellow stick (pixel fix). Waiting on Jade (user) review.
2026-11-23: Jade back fix (Jade's note: back = no stripe, pale-blue dot only; RARE EARTH illegible at 88px, omitted). tools/sprites/jade_back_fix.py applied in place to north/NE/NW rotations + idle/run north; originals in jade_v2a/_orig_back/. RUN IT on every new Jade animation's north/NE/NW frames (PixelLab regenerates the stripe).
Name-check sentences removed (docs/decisions.md, decisions.html, review pages): Max was always the real guitarist.
Jade (user): likes Max v2; Charlie v1/v2 proportions don't match Max. Fix: edit_image_pro_flash on Max v2 south -> Charlie (charlie_v3_src/seed1.png picked), then v3 ref character Charlie v3 53f6328f-fce8-43e2-91aa-6869b2e160f4 (queued). Then redo Charlie idle+run on v3.
Charlie v3 DONE (53f6328f..., charlie_v3/): matches Max proportions. idle E/W/S/N + run E/W/N downloaded; template run drops guitar body frames 0-1 (same as v2). Trying custom run east: v3 group bf510b8b..., pixminimax group affada51...
Charlie run = v3 custom group bf510b8b... (E/W/N, 6f, 120px canvas): guitar stays visible. Template run + pixminimax rejected. Generations used so far ~60/2000.

## 2026-11-23 Jade v3 hi canon pass (256 px, design target for the 3D model)
Source: 4dac98b4-8cc0-4c22-b18a-67d6ba7c0303 "Jade v3 hi-res (3D ref)" (jade_v3_hi/, untouched). Balance at start: 1935 gens left (65 used).
Plan: exact pixel fixes of south + north (scripts in tools/sprites/jade_hi_canon/, work images in jade_v3_hi_canon/_work/),
then create_character v3 with south as reference + north in direction_images (8 gens), audit, pixel-fix leftovers, re-import all 8 (0.25).
Note: the session scratchpad is shared with other agents (a lib.py there got overwritten), so scripts live in tools/sprites/jade_hi_canon/.
- south_fix.png done (tools/sprites/jade_hi_canon/edit_south.py): pencils redrawn (yellow, pink cap image-left, blue image-right, lower ends removed), collar white, headphone cups w/ orange rims, round chest dot, patches removed + orange arm bands + 8 px b/w patch on her LEFT arm, white ribbed hem/cuffs, chain removed. 0 gens.
- north_fix.png done (edit_north.py): pencils (blue image-left, pink image-right), white band collar, black headphone band across the nape + cup backs with orange rim beside the collar, back stripe removed, 16 px pale-blue dot, RARE EARTH in real 3x5 navy letters (legible), orange arm bands, right-silhouette patch remnant removed, white ribbed hem/cuffs. 0 gens.
- Uploaded south_fix (upload:11ccab23-0bbe-4846-9fa3-0ebe9522242b) + north_fix (upload:2a6528f0-d62c-4ee1-bdf4-3426f312c3ea), 3-day expiry.
- create_character v3 ref + direction_images{north}, view side, 8 gens each, two takes queued:
  take a 4df8e3bb-7b88-4fb2-9404-ae095cec52be "Jade v3 hi canon"; take b 1409f9a2-c518-48fe-a398-3370486bcbbe "Jade v3 hi canon (take b)". (16 gens so far)
- Both takes done + downloaded to jade_v3_hi_canon/_work/gen_a, gen_b (south/north returned byte-identical to my fixes). Generator carried over white collar/hem/cuffs, neck headphones, arm bands, left-arm patch, dot. Leftovers in the 6 generated views: pencils drawn with graphite tips showing / single long pencil in E and W / cap colours swapped in places; RARE EARTH garbled in NE/NW. PICK = take a (cleaner faces in W/SW); take b = reject.
- Next: pixel-fix the 6 generated directions of take a (edit_<dir>.py), then re-import all 8 as the final character.
- Pixel fixes of take a's 6 generated views scripted: tools/sprites/jade_hi_canon/fix_generated.py (+ pencils.py) -> jade_v3_hi_canon/_work/final/*.png.
  Pencils erased and redrawn in all 6 from ONE 3D model (pink cap = (-20.5,+16,+5), blue = (+20.5,+16,-5) px from the bun centre, X=her left, Z=her front; both pass through the bun centre; near pencil drawn over the bun, far one behind it). NE/NW: garbled RARE EARTH replaced by tidy 2x5 letter-like marks (back is foreshortened, real letters do not fit; N has real letters). W: far cup recoloured from brown to dim orange rim. SE: far-side chest dot rounded.
- Next: save_to_asset the 6 fixed rotations into 4df8e3bb (free, in place), download ZIP into jade_v3_hi_canon/, previews, audit.
- DONE. Final character = 4df8e3bb-7b88-4fb2-9404-ae095cec52be "Jade v3 hi canon" (take a; all 8 rotations replaced in place with the pixel-fixed files via save_to_asset, free). Downloaded ZIP verified pixel-identical to local; installed at jade_v3_hi_canon/Idle/rotations + metadata.json. Take b 1409f9a2-c518-48fe-a398-3370486bcbbe renamed "(take b, reject)", not deleted.
- Generations: 16 total (2 x 8 for the two v3 reference takes); balance 1935 -> 1919. Pixel edits, save_to_asset, uploads: free.
- Rebuild: .venv/bin/python tools/sprites/jade_hi_canon/edit_south.py S.png; edit_north.py N.png; fix_generated.py jade_v3_hi_canon/_work/gen_a S.png N.png <out_dir>; sheets.py for previews (previews/jade_v3_hi_canon_*).
- _work/ keeps: gen_a (raw take a), gen_b (raw reject), south_fix.png / north_fix.png, final/.
- RARE EARTH: real 3x5 letters in north; 2x5 letter-like marks (not legible) in NE/NW. Not committed.
