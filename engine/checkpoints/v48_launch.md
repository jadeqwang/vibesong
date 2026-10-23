# v48_launch: refresh launch deliverables from full_v4.8_1080p (2026-10-22)
Method: checkpoints/launch.md + v46_launch.md (seg/render_all.sh, seg/assemble.py, pancheck.py). Backup of the v4.6 set: out/bak_v48/launch_v46/ (251 MB, incl. seg scripts).
Dance-insert note: v48_dance may add inserts at ~88-93 s (outside all cuts: cut 2 ends 86.4) and/or ~181-183 s (INSIDE cut 3, 169.668-186.66, the graphite-terraces pan 181.13-183.3) -> if an insert lands in 181-183, re-render c3_wide and re-assemble cut 3.
## State
- started; backed up out/launch -> out/bak_v48/launch_v46/. assemble.py MASTER -> full_v4.8_1080p.mp4. Running seg/render_all.sh (6 renders, workers 1) -> seg/render_all.log.
- Renders (6 segs, exit 0) done. assemble.py cut2 pan re-tuned for WALK_V48 'twirl' (keys in assemble.py; v4.6 keys in its comment): Jade's body + all 3 faces in; outer hand / Ricky headstock trimmed in the close-up (as v4.6). Cut 1 + cut 3 unchanged windows/pans, checked in frames.
- Stills s140.6 / s179.5 / s183.733 re-rendered from v4.8; new s3.0 (opening) -> thumb D. B terraces kept at 179.5 (tried 178.0-178.4: no frame has all four chars; 179.5 has 笔一画 whole). make_thumbs.py (+D; v4.6 copy .v46), sheet.py (4 thumbs, B [recommended]; .v46 copy). launch_sheet.jpg rebuilt.
- Known: cut 1 insert pill shows a faint 1420 MHz patch through the translucent subtitle box (same as the master).
- Review page source docs/pages/v48_launch/ (index.html + v/: 3 cuts 540x960 + 8 thumbs + sheet, 11 MB). Not published.
## DONE 2026-10-22

## Round 2 (coordinator: Jade "the 9:16 cuts are squished") -- DONE 2026-10-22
- Cause: native --res 1080x1920 renders stretch the 320x180 2D game grid non-uniformly (sprites tall/thin, pixel font condensed) in cut 1 (41.03-59.43 except the paper card) and cut 2 (71.11-80.81). 3D native portrait is uniform (checked 81.6 vs master: same proportions). launch.md corrected.
- Measured the master: 2D action spans 70-100% of the width (subtitles 15-85%, prompt box 5-95%, FIXTURES from 3.7%, 出发 to the right edge); a 1080 crop of a 1920-tall frame is 32% -> no pan crop fits any 2D moment with its text.
- Fix (seg/assemble.py band(); r1 copy assemble.py.v48r1): 2D = the master frame, uniformly scaled, over a blurred/darkened (bright -0.30, sat 0.7) cover-scaled copy of the same frame:
  cut 1 41.028-48.594 and 50.667-59.434: 1766 px of the master width centred at 0.48 (2-94%) -> 1080x660 (scale 0.611); paper card 48.594-50.667 unchanged (full-bleed, uniform crop 883x1570 -> 1080x1920).
  cut 2 71.109-80.809: full master width -> 1080x608 (0.5625); 80.811-82.706 native portrait 3D (full-bleed, opens up on the impact); 82.706-86.4 wide pan.
  Downscale = lanczos (pixel art is scaled DOWN here, so nearest would alias). No stretch anywhere (band aspect error <0.1%).
- Compromise: the 2D sits in a horizontal band, so pixel subtitles are ~13 px tall on a 1080-wide frame (= watching the 16:9 video on a phone); a 4:5 crop can't hold the subtitles or the prompt box.
- Thumbnails (Jade: not A; partial to B and D; "something like D from the last cards, all of us"; "an anime version of the band singing"). New, from clean source frames (no subtitles):
  E1 = outro bench, Veo layer media/act5/frames/spreadR_v47/1080/f_00060.jpg (= 188.30; Jade mid-note, all eyes open; copy seg/stills/e1_bench_188.30.jpg). Canon: X pencils blue+pink caps up, headphones on neck, patch 1420 MHz on the band, Charlie in cap.
  E2 = 2026 end page texture media/act5/tex/page11_v48.jpg (copy seg/stills/e2_endpage.jpg; eyes closed/down for all three).
  F = card 05 t1 media/cutscenes/paper_0147/paper_0147_v48.mp4 at 2.625 s (= 109.8; copy seg/stills/f_stage_109.8.png). Canon: X pencils caps up, patch reads 1420 MHz (faint ghost of the old label inside), Charlie in cap. Note: a pencil tip shows by her right cheek (as in the approved card).
  make_thumbs.py: E1/E2/F added (A still generated, dropped from page + sheet). sheet.py: B [current pick], D, E1, E2, F, C.
- Page docs/pages/v48_launch/ updated (cut1/cut2 clips re-encoded, thumbs B D E1 E2 F C, A files removed from v/). On republish: pass index.html + v/*; null v/thumb_A_functions_1280x720.jpg, v/thumb_A_functions_1080x1350.jpg if they were published.

## Round 3 (coordinator: Jade "parts of launch 3 are squished ... during the whispered 一笔一画 only the center 2 characters are visible ... better if we were panning across them") -- DONE 2026-10-22
- Backup: out/bak_v48/launch_v48r2/ (cut 3 mp4s, sheet, assemble.py, sheet.py); assemble.py.v48r2 = before this round.
- Measured: c3_portrait (native 1080x1920, 169.668-174.4) stretches its 2D montage flashes like cuts 1-2; c3_wide (3414x1920) matches the master frame-for-frame (mean abs diff 0.5-2 at 9 times) and its pans/fit crops are uniform (fit 2390x1920 -> 1080x868, aspect err <0.1%). So the squish was the montage; the paper shot was uniform but cropped to the centre 一笔.
- New segment render c3_wideA 172.4-174.4 at 3414x1920 (added to seg/render_all.sh). c3_portrait (and c1_portrait) no longer used by any cut.
- Cut 3 per moment (assemble.py cut3, bandx()):
  169.668-172.401 montage: master, centre 75% (1440 px) -> 1080x810 band over blur.
  172.401-174.400 pencil + paper 一笔一画: c3_wideA 60% (2048 px, drifting cx 0.47->0.52 with the pencil) -> 1080x1012 band: all four characters at once (~230 px each) as the pencil writes them on the whispered 一 172.8 / 笔 172.96 / 一 173.19 / 画 173.72.
  174.400-175.233 rocket up + voxel reveal: whole frame -> 1080x608 band, all four (whistle note 1, 174.78).
  175.233-180.233 full-bleed pan in reading order on the whistle notes: 一 cx .16 (note 2, 175.24) -> 笔 .45 (note 3, 176.18) -> 一 .75 (~177.2) -> 画 .842 (note 4, 177.94) held through note 5 to FIXTURES. Compromise: 178.0-178.5 画's right edge is at the frame edge (also in the master).
  180.233-181.133 FIXTURES fit (unchanged); 181.133-183.3 graphite pan 笔 .19 -> 一 .515 (181.54) -> 画 .825 (182.47) on the answer notes (the first 一 is off-frame in that shot); 183.3-183.9 FUNCTIONS fit; 183.9-186.66 dive pan (unchanged).
- Dance insert S2 (~181.9-183.3) would land in the graphite pan (parts entry (202, 267)): re-render c3_wide (render_all.sh line) and adjust that entry; everything else re-assembles as is.
- Page clip docs/pages/v48_launch/v/cut3_terraces.mp4 + launch_sheet.jpg refreshed; cut 3 text on the page updated.

## Round 4 (v4.8b: Jade's dance inserts DANCE_INS_V48 = { s1: 'v2a', s2: 'a1up' }) -- DONE 2026-10-22
- S1 (93.0-94.233) is outside cut 2 (71.109-86.4) and cut 1 (41.028-59.434): cuts 1-2 not re-assembled (their master bands are identical in v4.8b).
- assemble.py: MASTER -> full_v4.8b_1080p.mp4 (backup assemble.py.v48r3). c3_wide re-rendered (174.4-186.66, exit 0) with the S2 insert.
- Cut 3 wide parts: graphite pan (202,226) 笔 .19 -> 一 .515 (181.54) held; (226,267) 'insert' = S2 181.933-183.300 (frame 226 is the first insert frame, 267 = FUNCTIONS; checked): trio spans x .20-.82 of the frame (> a 9:16 crop) -> band 2117 px (62%) centred .51 -> 1080x980 over blur; all three whole head to feet; Jade's raised hand at the end touches the top edge (as in the 16:9 frame).
- Page clip cut3_terraces.mp4 + launch_sheet.jpg refreshed; cut 3 text updated.
