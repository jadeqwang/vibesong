# jade_turn_r1 checkpoint (concept turnaround views of half-2 Jade for the r13b modeller) — DONE 2026-12-04
- Out: assets/concepts/jade_turn_r1/ (16 final PNGs + sheet.jpg + README.md; raw/ = every take; refs/ = inputs; ledger.json = every call + cost).
- Tool: work/jade_turn_r1/gen.py, prompts in work/jade_turn_r1/prompts/. Run with .venv/bin/python, FAL_KEY from ~/.config/fal/env.
- Model: openai/gpt-image-2/edit (medium heads, high body sheet). Rejected after a front-view test: nano-banana-pro, nano-banana-2 (Memoji drift), seedream 4.5 (different girl).
- refs/master_front.png (= head_front) is the first ref for every view; keep using it for any new angle.
- Head views normalised by eye (raw/_normalise.txt): hair top y=30, chin ~665; good to ~3-5%.
- Cost: 20 calls, ~$2.01 logged (gpt-image-2 prices are estimates; token-billed, key cannot read usage).
- Page: docs/pages/jade_turn_local/index.html, version jade-turn-2026-12-04a, one open decision card. Not committed.
- Open: Jade's answer. If she wants changes: regenerate from master_front with the same prompts; bump the page version.
