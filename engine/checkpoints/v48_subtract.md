# v48_subtract checkpoint (2026-10-21)
Brief: docs/v48_brief.md A7 (minus act4 HUD + BUG→FEATURE), A8, A10. $0. Backups engine/out/bak_v48/v48_subtract/. Clips engine/out/review/v48/v48_subtract/.
## STATE
- DONE (10-22). All switches live; clips in engine/out/review/v48/v48_subtract/ (before_N / after_N, 540p + audio; after_6_106-111 = 舞台 box check). Raw renders deleted.
- 18:10 switches in: kaizo.js GAGS_V48 (nve/shing cut), hud5.js HUD5_V48 'off', world5.js GLYPH_CLOSE_V48 'paper' (A10: the pink surface = stroke-0 red hatching of the first 一 glyph top, full-frame up close), subtitles.js SUBS_V48 'cartridge_pixel' (24/27/35 -> standard box; beats.js gloss off; couplet.js glosses -> dark chips). Backups *.v47 in bak dir. Next: renders.

## UI audit of full_v4.7 (1 fps sheets; times approx.) — owner in brackets
| t (s) | layer | section | verdict |
|---|---|---|---|
| 0.0-3.5 | dedication + "a song about product management (2011)" | cold open | open unit (A1 moves it to the end) |
| 3.5-4.2 | pinyin + "stroke by stroke: how every kid learns…" gloss | intro | keep (the teaching line) |
| 4.2-7.0 | PAINT/RUN/SHIP IT + 画出来/跑起来/上线 + P1/P2/P3 name tags + SHIPPED | intro chant | keep (Jade asked for the tags) |
| 7.2-10.6 | SAVE FILE FOUND 2011→2025 / CONTINUE? / NEW GAME | intro | keep (the frame story) |
| 11-13 | START button | 一笔 一画 | keep |
| 13.5-14 | level card The Vibe Coding Song (一笔一画) | → verse 1 | keep |
| 17.46-17.85 | SHING! | verse 1 stop | **CUT** (GAGS_V48.shing) |
| 17.70-18.30 | *blink* | verse 1 | keep (it is the reaction) |
| 17.72-18.70 | NOT VERY EFFECTIVE... banner | verse 1 | **CUT** (GAGS_V48.nve) |
| ~19.5, ~26, ~33 | BOING! x3 | verse 1 | kept (candidate: keep only the first) |
| 21.5, 34.9 | ? / ... | verse 1 | keep (tiny, character) |
| 28.3-31.0 | SQUEAK! bursts | verse 1 | keep (the colour payoff) |
| ~29-31.5 | TIP: COLOR IS HARD TO ERASE | verse 1 | keep (pays off on the Eraser's cheek) |
| 34-37 | // say it out loud, // and it exists (code comments) | pre-chorus | keep (in-world translation, editor look); candidate for the pixel box |
| 41-55 | prompt chips [spec][字帖][tab], // what do I need?, > level up reality, ENTER, ✓ on it | chorus 1 | keep (the prompt gag is the story); chorus unit |
| 67.8-79.9 | REALITY LV1→LV2 % bar, EXIT 1/3, EXIT OPEN | the build (after chorus 1) | OK by v4 design: show/build_bar.js:50 `visible = t >= build && t < impact` (build = 67.778); chorus.js:777 only drives pct. (Audit correction: it does NOT show 61-67.8.) |
| 79.9-80.8 | 100% LOADING + shatter | the turn's silence | keep (the turn's one motion) |
| 111 | > let… ENTER prompt | rap | act3 unit |
| 112-121 | BUG→FEATURE tags (doubled ~118.3) | rap | act3 unit |
| 121.4-121.8 | RECRUIT? YES/NO sign | rap | keep (in-world) |
| 129-134 | RICKY + BUGS LIGHT BRAID, THE ERASER uses RUB OUT! | bridge | act4 unit (BOSS 'coverage' drops them) |
| 147-149 | > you are my friend ENTER | final chorus | keep (story beat) |
| 149.2-150.6 | PARTY 8→9 strip with portraits | final chorus | **CUT** (show/battle_ui.js PARTY_V48 'off', :35 / :678) |
| 161-173.0 | REALITY LV2→LV3 % bar | final build + montage + 一笔一画 slam | **violates (the slam)**; act4 unit (hud2d.js) |
| 173.0-175.2 | 100% LOADING + shatter | drop-2 setup + impact | **CUT** (hud5.js HUD5_V48 'off') |
| 199-201 | credits | outro | keep |
Further cut candidates (not cut): BOING! #2/#3; the REALITY LV1→LV2 bar inside chorus 1 (61-67.8); PARTY 8→9 (150-152); EXIT 1/3 / EXIT OPEN labels.

- (10-22) coordinator: the 18:2x background renders never ran (no logs; the wait loop died). PARTY_V48 'off' added in show/battle_ui.js (backup battle_ui.js.pre_v48sub). Re-running a2-a5 (+147-153 for PARTY). after_1 trimmed; raw_a1 deleted.
## Switches (null = v4.7)
- scenes/act1/kaizo.js GAGS_V48 = { nve: false, shing: false, boing: true, squeak: true } (NOT VERY EFFECTIVE + SHING! cut)
- scenes/act5/hud5.js HUD5_V48 = 'off' (no bar / LOADING / shatter 173.02-175.2)
- show/battle_ui.js PARTY_V48 = 'off' (:35; no PARTY 8→9 strip 149.2-150.6)
- show/subtitles.js SUBS_V48 = 'cartridge_pixel' (lines 24/27/35 -> standard box; type/beats.js glosses off; type/couplet.js glosses -> dark chips). 'all' not built (2D UI is on the 320x180 grid).
- scenes/act5/world5.js GLYPH_CLOSE_V48 = 'paper' (A10: the "tablecloth" = stroke-0 red hatching of the first 一 glyph, full frame up close; now cream paper up close, colour fades in with distance)
Backups: engine/out/bak_v48/v48_subtract/{kaizo,hud5,world5,subtitles,beats,couplet}.js.v47, battle_ui.js.pre_v48sub.
Verified frames: 17.6/18.1 (gags gone), 95/98 (box replaces the floating gloss, 绽 kept), 124 (couplet chip), 127 (答 card: box replaces the gloss), 109.6 (舞台 box), 173.3 (paper + rainbow line, no HUD), 174.6 (no shatter), 149.8 (no PARTY strip). All renders exit 0.
Known: the 2:06 bridge-card box sits over the bottom of the drawing she holds; portrait sizing of the box is the same pre-existing issue as every SmoothSubs line (launch.md), now also on 24/27/35.
