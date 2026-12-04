# jade_turn_r1 checkpoint (concept turnaround views of half-2 Jade for the r13b modeller) — DONE 2026-12-04
- Out: assets/concepts/jade_turn_r1/ (16 final PNGs + sheet.jpg + README.md; raw/ = every take; refs/ = inputs; ledger.json = every call + cost).
- Tool: work/jade_turn_r1/gen.py, prompts in work/jade_turn_r1/prompts/. Run with .venv/bin/python, FAL_KEY from ~/.config/fal/env.
- Model: openai/gpt-image-2/edit (medium heads, high body sheet). Rejected after a front-view test: nano-banana-pro, nano-banana-2 (Memoji drift), seedream 4.5 (different girl).
- refs/master_front.png (= head_front) is the first ref for every view; keep using it for any new angle.
- Head views normalised by eye (raw/_normalise.txt): hair top y=30, chin ~665; good to ~3-5%.
- Cost: 20 calls, ~$2.01 logged (gpt-image-2 prices are estimates; token-billed, key cannot read usage).
- Page: docs/pages/jade_turn_local/index.html, version jade-turn-2026-12-04a, one open decision card. Not committed.
- Open: Jade's answer. If she wants changes: regenerate from master_front with the same prompts; bump the page version.

## Round 2 (started 2026-12-04, after Jade approved r1: "These are all really good!")
- Part 1: assets/concepts/jade_turn_r2/ = same views + head_front_surprised; fixes: band collar + snap throat-tab + snap epaulets (described in text; inputs/jacket-base.png is a PHOTO of a person, so it is NOT sent), patch centred on left sleeve band, forehead slightly taller.
- Part 2: assets/concepts/max_turn_r1/, charlie_turn_r1/ = same view list; refs = concept crops (refs/ref_*_head_4x.png, ref_chart_body.png) + drawn sheet. Never send inputs/rna_band*.png or charlie_youtube_interview.png.
- gen.py now takes TURN_DIR=<dir under assets/concepts>; each dir has its own ledger.json. Budget ~$8 total (stop at $10); r1 spent ~$2.01.
- Page to make: jade-turn-2026-12-04b (Jade r2 card with r1/r2 flip, Max card, Charlie card).
- 13:23 masters chosen (raw/head_front_b.png -> refs/master_front.png in all three dirs); batch of 42 head views generated (raw/*_a.png). Spend so far ~$6.64 incl. r1. Next: eyeball, body turns (3) + instrument views (2), normalise, sheets, READMEs, page b.
- 13:25 NEW from Jade: earlobes (lobule) slightly larger, clearly defined, free-hanging, textbook ear; regenerate every Jade r2 view that shows ears (all but back) as *_e takes: profile_l first, then use it as ear ref. body sheets + guitar sheets running (batch3).
- 13:28 all generation done (~$9.68 total incl. r1; NO budget left for retries). Finals normalised (eye line y=404, chin ~665; raw/_normalise.txt). Left: sheets, READMEs, page b.
- Round 2 DONE: finals + sheet.jpg + README.md in assets/concepts/jade_turn_r2/, max_turn_r1/, charlie_turn_r1/. Spend: r1 $2.01 + jade r2 $3.19 + max $2.24 + charlie $2.24 = ~$9.68 (estimates; over the ~$8 aim because of the earlobe pass, under the $10 stop). No budget left: any further generation needs Jade's OK.
- Not done for lack of budget: Jade r2 body_turn was made before the earlobe note; throat tab varies between views.
- Stray empty lock files (.lock, .lock2) sit in each assets/concepts/*_turn_* dir; harmless, delete by hand.
- Page: docs/pages/jade_turn_local/index.html version jade-turn-2026-12-04b (Jade r2 card with r1/r2 flip, Max card, Charlie card; r1 decision under "Decided"). Not committed.
