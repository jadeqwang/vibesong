# v48_open checkpoint (2026-10-21)
Brief: docs/v48_brief.md A1 + A6. Cap $3. Backups engine/out/bak_v48/v48_open/. Clips engine/out/review/v48/v48_open/.
## STATE
- started; reading cold_open.js. Nothing edited, nothing spent.
- A1 BUILT: cold_open.js OPEN_V48 = 'title' (null = v4.7), PT layout const below it; pageTitle() at the end of the file; pageAt48 path in setup.
  Backup engine/out/bak_v48/v48_open/cold_open.js.v47 (restore: cp it back). Test render out/review/v48/v48_open/t2.mp4 + t2_sheet.jpg looked right
  (no dedication; slate = caption under the floor line at y 978; title top-centre, Jade lands 一 b2 / 笔 b3 / 一 b4 / 画 note 4). $0.
- next: A6 textures (page01 eraser + aging + crossed-out lyric; spread left page eraser + aging; page11 pink eraser).
- A6 BUILT ($0.54: 4 NBP crop edits, tags v48_open_c_*): tools/cutscenes/pb_open48_pages.py -> media/act5/tex/{page01_v48{,_half}.jpg, arm01_v48.png,
  hole01_v48.png, spread_{full,half}_spreadR_v48.jpg, hole46_v48.png, page11_v48{,_half}.jpg} (originals untouched). Work files media/act5/_work/v48/.
  Switches: cold_open.js AGE_V48 = 'aged' (null = v4.7 textures); spread.js LIVES.v48 (LIVE = LIVES.v48; LIVES.v47 = v4.7), uses LIVE.age for page11 + hole46.
  Backup spread.js: engine/out/bak_v48/v48_open/spread.js.v47.
- next: renders 0-8 (v47 vs new) and 186-201 (v47 vs new), still sheet.
- DONE (18:25). Spend $0.54 (4 x nano-banana-pro $0.1344). Live switches: cold_open.js OPEN_V48 = 'title', AGE_V48 = 'aged'; spread.js LIVE = LIVES.v48
  (VID_FS ages the Veo spreadF layer from spread_age_v48.png; spread_eraser_v48.png patch over it at renderOrder 1.5). Restore all: OPEN_V48 = null,
  AGE_V48 = null, LIVE = LIVES.v47 (or cp engine/out/bak_v48/v48_open/{cold_open,spread}.js.v47 back).
  Clips engine/out/review/v48/v48_open/: open_v47_0-8.mp4 vs open_v48_0-8.mp4; outro_v47_186-201.mp4 vs outro_v48_186-201.mp4; keys_3x2.jpg;
  outro_sheet{,_v47}.jpg; o_cmp.jpg (193 / 195.2 new vs v4.7 195.2). New files ~20 MB total.
  Open points: frame 0 is no longer the approved still (no dedication, aged page, lyric draft, slate as bottom caption); the lyric draft is small
  (easter egg, ~15 px at 1080); after the wipe, level Jade drops onto the big title again (she already ran the page title).
- r2 (coordinator notes) DONE 18:45. Spend now $0.94 (+3 NBP for larger erasers, nbp_a6b.py; desk pastes are diff-gated, gate=16/12).
  MATCH CUT (cold_open.js): no second run. Page title uses the level's TITLE geometry; after the last stroke (t1) it rides above the wipe band and
  eases (t1+0.02 -> W1-0.034) into the level framing (world = f(1-z) + z*screen, undoing the page push-in); level title + level Jade appear on W1
  (pixel-identical: frames 99 vs 101 match), Jade's victory clock shared (holds start at A4), hop lands on the 3.763 hit; pinyin from W1+0.04.
  Page Jade starts above the frame (y TITLE.y0+150). PAINT IT hand-off (4.21) untouched. Backup of the r1 file: engine/out/bak_v48/v48_open/cold_open.js.r1.
  Erasers ~1.7x larger, readable at 540p (outro_stills.jpg). spread.js eraser patch rect now [1622,1540,138,78].
  Deliverables: open_v48_0-8.mp4, keys_3x2.jpg, match_strip.jpg (2.6-4.0 s at 10 fps), outro_v48_186-201.mp4, outro_stills.jpg (+ v4.7 refs).
