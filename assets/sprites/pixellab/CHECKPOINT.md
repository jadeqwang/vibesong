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
