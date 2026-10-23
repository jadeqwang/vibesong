# v48_acting checkpoint (roll-out: cards 04, 05, bridge, 06) (2026-10-21)
Brief: docs/v48_brief.md Part B. Method = card 03 A1 (tools/cutscenes/pb_specs48.py round 2, composition pin, no shot size). Cap $12 gens.
Work dir media/cutscenes/_work/v48/. Clips engine/out/review/v48/acting/. Page src docs/pages/v48_acting/ (not published). Do not touch card 03 files.
## STATE
- started; reading inputs. Spend $0.
- 16:45 SUBMITTED 12 x Seedance 2.5 480p 5 s (~$6.17): builder tools/cutscenes/pb_specs48b.py (cards 04, 05, br, 06; composition PIN, subtext direction),
  specs media/gen/specs/v48_{04,05,br,06}_sd25_t{1,2,3}.json, ids media/cutscenes/_work/v48/jobs_roll.txt, log media/cutscenes/_work/v48/submit_roll.log. Bridge first frame = frame 0 of the v11 1.5x upscale
  (media/cutscenes/_work/v48/cbr/ffbr_v11up0.jpg, portrait 720x1280), ref = vocal stem 125.685+5 s (media/cutscenes/_work/v48/cbr/vocbr_125.685_5s.mp3).
  Collect: PY=~/Documents/1-music-shipped/moongazing/.venv/bin/python; $PY tools/gen/gen.py collect $(cat media/cutscenes/_work/v48/jobs_roll.txt)   (wait log media/cutscenes/_work/v48/wait_roll.log)
- prep while generating: live clips backed up media/cutscenes/_work/v48/live_*.bak; render script media/cutscenes/_work/v48/render_card.sh CARD NAME SLOT (swap + trap restore, waits for other render.js);
  NEW tools/cutscenes/pb_brslot48.py (bridge card slot in the installed card geometry); pb_tmplsync.py gained a "br" template (backup engine/out/bak_v48/v48_acting/pb_tmplsync.py.pre_v48);
  page dir docs/pages/v48_acting/v/ has the v4.7 "current" clips (04 45-53, 05 105.6-110.8, br 124-129.4, 06 141.5-148).
- all 12 takes collected (media/gen/v48_{04,05,br,06}_sd25_t{1,2,3}_*.mp4; 854x480, bridge 480x854). Spend ~$6.17. Sheets media/cutscenes/_work/v48/sheet_{04,05,br,06}.jpg (rows t1..t3).
- lags (media/cutscenes/_work/v48/eval/lags.txt; template r is weak on these quiet takes): 04 t1 0 / t2 -0.25 / t3 0; 05 all 0 (inconclusive); br t1 0 / t2 0 / t3 -0.10; 06 t1 -0.14 / t2 -0.13 / t3 0.
  +0 slots built: paper_0048/paper_0048_v48_t{1,2,3}_lz_shift+0.mp4, paper_0147/paper_0147_v48_t{n}_lz_shift+0.mp4, paper_0223/paper_0223_v48_t{n}_lz_shift+0.mp4,
  jade_sing_bridge_1/fallback_card_v48_t{n}_lz_shift+0.mp4 (pb_brslot48.py; geometry check _work/v48/br_geom_check.jpg OK).
- RENDERING (background): media/cutscenes/_work/v48/render_all.sh -> engine/out/review/v48/acting/<card>_t<n>.mp4, log _work/v48/render_all.log.
  Each render swaps a LIVE clip and restores it on exit. IF INTERRUPTED: see the restore line at the top of _work/v48/render_card.sh, then cmp against _work/v48/live_*.bak.
- DONE: 12 renders exit 0, 0 page errors, live clips restored (cmp OK vs _work/v48/live_*.bak); frame check _work/v48/render_check.jpg (each render shows its own take).
  Page source docs/pages/v48_acting/ (index.html + v/ 16 clips, 12 MB; SOURCES.txt). NOT published. Spend ~$6.17 (12 Seedance). Nothing running.
  Ranking: 04 t3 > t1 > t2 | 05 t3 > t1 > t2 (all new 05 takes have the gibberish sleeve patch -> pb_trio47_patch.py on the pick) | br t3 > t1 > t2 | 06 t3 > t1 > t2.
  On a pick: 1080 upscale (~$0.4-0.6 each), lag variants for Jade's ear, then install via the card's switch (paper_inserts.js CARDS_V47 / card05.js CARD05_V47 / paper.js CLIPS.jade_sing).
- 17:10 coordinator reviewed all 12 takes (sheets) and PUBLISHED https://claude.ai/artifact/UJytAUqEc7aZZsSzMmumet (src docs/pages/v48_acting/). Noted: 05 + 06 new takes have garbled sleeve patch (fix on pick). Waiting on 'v4.8 acting picks: ...'.
## ROUND 2 (coordinator 2026-10-21): Jade's picks 04=t2, 05=current, br=t2, 06=current. Cap $9. JOB 1 finish 04 t2 + br t2; JOB 2 alternates 05h (hype) x3, 06A (it's okay) x3, 06B (touch) x3.
- 17:29 SUBMITTED: upscales v48_04_t2_up (2.25x, seg media/cutscenes/_work/v48/upscale/seg_04_t2.mp4 = take frames 0..64, S0 48.00, lag -0.25, ~$0.39) and
  v48_br_t2_up (1.5x portrait -> 720x1281, seg media/cutscenes/_work/v48/upscale/seg_br_t2.mp4, S0 125.685, lag 0, ~$0.18) (cost_notes hand-logged); 9 x Seedance (~$4.63)
  specs media/gen/specs/v48_{05h,06A,06B}_sd25_t{1,2,3}.json (pb_specs48b.py round-2 entries; first frames = the live takes': 05 passB/c05/ff_v2.jpg, 06 v47/c06/ff06_cur.jpg).
  ids media/cutscenes/_work/v48/r2/jobs.txt. Collect: $PY tools/gen/gen.py collect $(cat media/cutscenes/_work/v48/r2/jobs.txt). Round-2 total est ~$5.20 of $9.
- JOB 1: upscales back: media/gen/v48_04_t2_up_a04cc16d63.mp4 (1922x1080, pb_upalign shift 0 corr .986), media/gen/v48_br_t2_up_7db2a6b68c.mp4 (720x1280, shift 0 corr .975).
  Lags kept: 04 -0.25 (template r .74 + closures), br 0 (b closure err +0.06; template -0.55 = the known 画 h ambiguity).
  Slots: media/cutscenes/paper_0048/paper_0048_v48_t2_shift+{0,2,4,6}.mp4 (pb_slot UP 48.00 (-0.25-K/30)), media/cutscenes/jade_sing_bridge_1/fallback_card_v48_t2_shift+{0,2,4,6}.mp4
  (pb_brslot48 UP 125.685 (-K/30); now holds frame 0 when ct0 < 0). RENDERING timing clips (pre-install, swap+restore): _work/v48/r2/render_timing.sh -> engine/out/review/v48/acting/{04,br}_t2_shift+K.mp4.
- JOB 2: 9 takes back (media/gen/v48_{05h,06A,06B}_sd25_t{1,2,3}_*.mp4, 854x480), all keep the composition. Lags weak (r <= .66) with labial errs ~0 -> all +0 (_work/v48/r2/lags.txt).
  06B t1/t3 redraw frame 0 with the pencil already lowered in the near hand (not visible: the card starts at clip 0.5 s after a cut).
  Slots: paper_0147/paper_0147_v48_05h_t{n}_lz_shift+0.mp4, paper_0223/paper_0223_v48_06{A,B}_t{n}_lz_shift+0.mp4. RENDERING after the timing renders: _work/v48/r2/render_alts.sh (log render_alts.log).
## ROUND 2 DONE (idle, safe; nothing running)
- Renders: 8 timing + 9 alternates, all exit 0 / 0 page errors; live clips restored (cmp OK). Timing shifts verified (2 s average frame match = exactly K frames).
- INSTALLED (live): paper_inserts.js CARDS_V47.p04 = 'v48' (paper_0048_v48.mp4 = t2 shift+0; 'v47' restores) and paper.js JADE_SING_V47 = 'v48' (new branch -> fallback_card_v48.mp4 = t2 shift+0; '+3' restores v4.7).
  Backups engine/out/bak_v48/v48_acting/{paper_inserts.js,paper.js}.pre_r2. node --check OK. Real-render check out/review/v48/acting/install_check_{04,br}.mp4 matches +0.
  Apply a timing pick +K: cp media/cutscenes/paper_0048/paper_0048_v48_t2_shift+K.mp4 media/cutscenes/paper_0048/paper_0048_v48.mp4 (bridge: jade_sing_bridge_1/fallback_card_v48_t2_shift+K.mp4 -> fallback_card_v48.mp4).
- Pages (NOT published): docs/pages/v48_timing/ (04 + br, +0/+2/+4/+6 + current) and docs/pages/v48_acting2/ (05: current + 05h t3/t1/t2; 06: current + B1/B3/A2/A3/A1/B2).
- 05/06 stay live on v4.7. A new 05 pick needs a 1080 upscale + the sleeve-patch fix (pb_trio47_patch.py); a 06 pick needs an upscale + patch check.
- Spend round 2: 9 Seedance $4.63 + upscales $0.39 + $0.18 = ~$5.20 of $9. Unit total ~$11.37. Disk was 591 MB free at the end.
## ROUND 3 (coordinator 2026-10-21): Jade's picks 2: 05 = t1 (hype), 06 = B3 (touch; "B3 is good, but lip sync timing is off"). Cap $3. Six other v4.8 units render in parallel: one render at a time.
- 06 B3 lag RE-MEASURED = -0.10 (labial closures t/m/f -0.08/-0.05/-0.16; mouth curve vs template aligns at -0.10, not 0; template corr +0.37 r .39 rejected). The +0 slot on the acting2 page was ~3 frames early.
- SUBMITTED upscales v48_05h_t1_up + v48_06B_t3_up (2.25x, segs media/cutscenes/_work/v48/upscale/seg_{05h_t1,06B_t3}.mp4 = take frames 0..89; ~$0.55 each, hand-logged). ids media/cutscenes/_work/v48/r3/jobs.txt.
- upscales back: media/gen/v48_05h_t1_up_2ac57719ed.mp4 (align shift 0 corr .991), media/gen/v48_06B_t3_up_a402808b11.mp4 (shift 0 corr .981).
- PATCH 05 t1: tools/cutscenes/pb_trio47_patch.py UP OUT --last=89 (89/89 detected); 3x crops read "1420 MHz", round on the band, oval only in the turn.
  PATCH 06 B3: the take's label is a tall oval (arm side-on), so the round-disc pb_patchtrack47 doesn't fit; used pb_trio47_patch (ellipse fit) with NEW option
  --seed=697,775 (backup engine/out/bak_v48/v48_acting/pb_trio47_patch.py.pre_v48; default unchanged): 89/89 detected, reads "1420 MHz" in every sampled frame; a faint grey ghost of the old label shows inside the disc at 1.5x zoom.
  No occlusion: her touching hand is the far end of the same arm, it never crosses the patch. Tracks kept: media/cutscenes/_work/v48/r3/p0{5,6}_track.json.
- SLOTS: media/cutscenes/paper_0147/paper_0147_v48_t1_shift+{0,2,4,6}.mp4 (S0 106.85, lag 0-K/30); media/cutscenes/paper_0223/paper_0223_v48_B3_shift{-6,-4,-2,+0,+2,+4,+6}.mp4 (S0 142.90, lag -0.10-K/30).
- DISK: deleted my intermediates (patched masters, debug dirs) and the 21 superseded review-only lanczos slots *_v48_*_lz_shift+0.mp4 (list _work/v48/r3/deleted_lz_slots.txt; rebuild any with pb_slot from media/gen/v48_*_sd25_* at the lags in this file).
- RENDERING from a SHADOW tree /home/jade/Documents/vibesong/engine_v48act (symlinks to engine/, own render.js + private copies of src/scenes/act3/card05.js and
  src/scenes/paper_inserts.js; live files never swapped, since six other units render in parallel): media/cutscenes/_work/v48/r3/render_shadow.sh -> engine/out/review/v48/acting/{05_t1_shift+K,06_B3_shift±K}.mp4.
  DELETE engine_v48act when done (only symlinks + 3 copied files).
## ROUND 3 DONE (idle, safe; nothing running; shadow tree engine_v48act deleted)
- Renders (shadow tree): 05_t1_shift{+0,+2,+4,+6} and 06_B3_shift{-6..+6} in engine/out/review/v48/acting/ (540p, audio; all exit 0, 0 page errors). Frame check: each variant is exactly K frames off +0; +0 differs from v4.7.
- INSTALLED (live): card05.js CARD05_V47 = 'v48' (new 'v48*' branch -> paper_0147/paper_0147_<value>.mp4; paper_0147_v48.mp4 = t1 shift+0; 'b2fix_shift+0' restores v4.7);
  paper_inserts.js CARDS_V47.p06 = 'v48' (paper_0223_v48.mp4 = B3 shift+0 at lag -0.10; 'v47' restores). Backups engine/out/bak_v48/v48_acting/{card05.js,paper_inserts.js}.pre_r3.
  node --check OK; real-tree check renders matched +0 for both (then deleted).
- Page source docs/pages/v48_timing2/ (11 MB; 05: +0/+2/+4/+6 + current; 06: -6..+6 + current, Jade's note quoted). NOT published.
- Spend round 3: 2 upscales ~$1.10 of $3. Unit total ~$12.47. Net new disk this round ~70 MB (after deleting 111 MB of my intermediates / superseded slots). Disk 913 MB free at the end (shared).
- (render_shadow.sh's helper engine/out/dev/tmp/card05_v48.py was deleted; the same edit is now in the real card05.js.)
- 18:53 Jade timing 2: 05 = +2; 06 all way off ('mouth ends with ask myself while audio ends with what it is', a couple of syllables) -> agent re-diagnosing with a syllable map, warp if needed; audit other cards.
- 18:53 Jade timing 2: 05 = +2 -> INSTALLED: paper_0147_v48.mp4 = paper_0147_v48_t1_shift+2.mp4 (cmp OK). 06: 'all way off ... mouth ends with ask myself whereas audio ends with what it is' -> diagnosing (syllable maps).
## ROUND 4 (coordinator: Jade "06 all way off ... mouth ends with 'ask myself' while audio ends with 'what it is'"; cap $0)
- 05 = +2 INSTALLED (paper_0147_v48.mp4 = t1 shift+2, cmp OK).
- 06 DIAGNOSIS (media/cutscenes/_work/v48/r4/: sylmap.py, widefit.py, 06_B3_lags.png, 06_mouth_frames.jpg): the take sings the line ~0.92 s LATE at the vocal's own tempo.
  Lip landmarks on the take: 'I' open->close clip 1.25-1.54 (stem 143.30-143.52 -> lag ~+0.90), full lip press for 'm' of myself clip 2.62 (stem 144.53 -> +0.97),
  '-elf' open -> spread -> f closure clip 3.29 (stem 145.31 -> +0.88). Constant fit +0.933 (28 frames); no tempo drift -> no warp needed.
  Why -0.10 was wrong: pb_tmplsync searches only +-0.8 s and its labial search matched closures of the wrong syllables; template/env correlations are too weak on this legato line (r .3-.5).
- FOUND: the r2/r3 upscale segments (seg_04_t2, seg_br_t2, seg_05h_t1, seg_06B_t3) were encoded at 25 fps (trim without -r 24), so each upscale repeats a frame
  every ~24 frames: the picture drifts LATE by 1 frame from ~1.1 s, 2 from ~2.2 s, 3 from ~3.25 s (frame map vs the takes). Affects the INSTALLED 04 t2, bridge t2, 05 t1 (Jade's 05 +2 was picked on the drifted clip). NOT changed (needs Jade/coordinator call). 03 A1 seg was 24 fps (OK).
- 06 BUILD (true 24 fps): lanczos 1080 of take frames 24..118 (r4/06B3_lz1080_f24.mp4) + patch via NEW pb_trio47_patch --track/--track_off (track = the r3 upscale track remapped to take frames, extended past frame 85 by template match; r4/p06_track_takeframes.json); 3x crops clean 1.0-4.92.
  Slots media/cutscenes/paper_0223/paper_0223_v48_B3fit_shift{-6,-3,+0,+3,+6}.mp4 (pb_slot SEG S0 143.90, lag 0.9333-K/30). Fit slot check: m press frames 33-36 on 144.53, f closure ~2 frames early, 'what'/'is' open.
  RENDERING from shadow tree engine_v48act: r4/render_06fit.sh -> engine/out/review/v48/acting/06_B3fit_shift±K.mp4.
- 06 renders (shadow tree): engine/out/review/v48/acting/06_B3fit_shift{-6,-3,+0,+3,+6}.mp4, all exit 0 / 0 page errors; shifts verified exact; differ from the old -0.10 render.
- INSTALLED (live): media/cutscenes/paper_0223/paper_0223_v48.mp4 = paper_0223_v48_B3fit_shift+0.mp4 (cmp OK; CARDS_V47.p06 = 'v48' unchanged, comment updated, node --check OK).
  Real-tree check render matched +0 (then deleted). Picture = lanczos 1080 from the 480p take (the r3 upscale only covers clip 0-3.7 s, the fit needs 1.4-4.4 s): a $0.6 upscale of take frames 24..118 (encoded at -r 24!) would restore 1080 detail.
- Page source docs/pages/v48_timing2/ rebuilt 06-only (3.3 MB; +0/-3/+3/-6/+6 + current; Jade's note quoted; Copy "v4.8 timing 2: 06=..."). NOT published.
- CLEANUP: deleted the superseded 06 slots paper_0223_v48_B3_shift{-6..+6}, their renders/logs, old 05/06 page clips, shadow tree engine_v48act, r4 intermediates
  (lanczos segment + patched master; rebuild: ffmpeg select 24..118 at -r 24 + scale lanczos, then pb_trio47_patch --track=r4/p06_track_takeframes.json --track_off=24).
- Other cards (r4 check): 03 A1 OK (Jade's ear + whole-line fit -0.12); 04 t2 OK (lip press for 'm' of myself exactly at the installed -0.25); bridge t2: 笔's b on time (~+0.1) but 画 arrives ~0.35 s late (drift through the held 一; consider a warp or Jade's ear); 05 t1: ~0.15 s early on the 480p take, Jade's +2 compensates. PLUS the 25 fps segment drift (+1..+3 frames late) on 04/bridge/05 upscales.
## ROUND 4 DONE (idle; nothing running). Spend $0. Disk 895 MB free (shared).
## ROUND 5 (coordinator: fix the 25 fps drift; cap $3 upscales)
- 24 fps segments (select n + setpts=N/24/TB + -r 24): media/cutscenes/_work/v48/upscale/seg24_{04_t2 (0..64), br_t2 (0..72), 05h_t1 (0..89), 06B_t3 (24..118)}.mp4; each frame-exact vs its take (max diff < 0.5).
- SUBMITTED re-upscales v48_{04_t2,br_t2,05h_t1,06B_t3}_up24 (same settings; ~$0.39 + $0.20 + $0.55 + $0.58 = ~$1.72, hand-logged). ids media/cutscenes/_work/v48/r5/jobs.txt.
- 05 equivalent of Jade's approved +2 (on the drifted upscale): visible card 107.23-109.63 = old up frames 8..65, drift off = 0 (19 fr) / -1 (25) / -2 (14) -> mean -0.91 take frames = -0.038 s; +2 = -0.0667 s -> constant lag -0.105 s (~ +3.1 frames @30).
- attempt 1 of the 4 re-upscales ERRORED upstream (7004 provider unavailable; refunded by spend.py; note lines appended to genlog). RETRY submitted: ids media/cutscenes/_work/v48/r5/jobs2.txt.
- RETRY landed: media/gen/v48_{04_t2,br_t2,05h_t1,06B_t3}_up24_*.mp4. Frame check vs takes: 04 and 05 frame-exact (0 of 65/89 off); 06 frames 0..94 exact (+2 tail padding frames, unused);
  bridge = a constant +1 (the 1.5x upscale dropped take frame 0; no drift) -> bridge slots use S0 125.6433 (= 125.685 - 1/24).
- Patches on the new upscales: 05 (default seed) 89/89, 06 (--seed=701,786) 97/97; 3x crops read 1420 MHz. Tracks kept: _work/v48/r5/p0{5,6}_track.json.
- INSTALLED (cmp OK each; real-tree renders match the slot):
  04 paper_0048_v48.mp4 = paper_0048_v48_t2_shift+0 (lag -0.25; variants +2/+4/+6 rebuilt).
  05 paper_0147_v48.mp4 = paper_0147_v48_t1_lag-0.105 (= Jade's +2 on the drifted clip: +2 = -0.0667 s plus the mean drift over the visible card, -0.91 take frames = -0.038 s).
  06 paper_0223_v48.mp4 = paper_0223_v48_B3fit_shift+0 (fit +0.933; variants -6/-3/+3/+6 rebuilt from the sharp upscale; lanczos version deleted).
  bridge fallback_card_v48.mp4 = fallback_card_v48_t2_shift+0 (plain fit, lag 0; variants +2/+4/+6 rebuilt).
- BRIDGE 画: still late after the fix (measured on the 480p take, so never drift): 笔's b on time, 画's rounded 'hu' and wide 'a' ~0.38 s late, then 我 (2.30-2.40), 回 (2.70-2.80), 答 (2.90+) on time at lag 0.
  WARP built: NEW tools/cutscenes/pb_brwarp48.py (raised-cosine lag bump 0 -> +0.38 over 126.45-126.95, hold to 127.15, back to 0 by 128.0; source speed 0.30-2.19; DIS optical flow in-betweens)
  -> media/cutscenes/jade_sing_bridge_1/fallback_card_v48_t2_warp.mp4 (b of 笔 unchanged; mean openness in the 画 vowel 0.47 -> 0.73). Not installed (plain fit live, per brief).
  Clips engine/out/review/v48/acting/br_t2_fit24.mp4 (real tree) and br_t2_warp.mp4 (shadow tree, verified = warp). Page source docs/pages/v48_timing3/ (fit / warp / v4.7; Copy "v4.8 timing 3: br=..."). NOT published.
- CLEANUP: deleted the 4 drifted r2/r3 upscales (list _work/v48/r5/deleted_drifted_upscales.txt), the drifted 04/br/05 shift renders, the lanczos-06 renders, r5 patched masters/debug dirs, check renders, superseded 05 shift slots.
  NOTE: docs/pages/v48_timing/ (04/br) clips and docs/pages/v48_timing2/ (06) clips were rendered from the old builds (04/br drifted; 06 lanczos, same timing) - re-render before republishing them.
- Spend r5: ~$1.72 (4 upscales; first attempt errored upstream, refunded). Unit total ~$14.19. Disk 836 MB free (shared). Nothing running; shadow tree deleted.
- 10-22 09:56 Jade: 'fit is perfect' + br=fit -> 06 B3fit +0 and bridge plain fit stay live. Acting DONE.
## ROUND 6 (coordinator: 06 wider range for Jade): patched master regenerated (r6/06_up24_patched.mp4, +0 slot byte-identical to r5); slots paper_0223_v48_B3fit_shift{-12,-9,-6,-3,+0,+3,+6,+9,+12}.mp4 (1080 build); live unchanged (paper_0223_v48.mp4 == +0). RENDERING r6/render.sh (shadow tree) -> engine/out/review/v48/acting/06_B3fit24_shift±K.mp4.
- r6 DONE: 9 renders engine/out/review/v48/acting/06_B3fit24_shift{-12..+12 step 3}.mp4 (exit 0, 0 page errors; each shift measured exactly as requested). Live unchanged (paper_0223_v48.mp4 == B3fit_shift+0, cmp OK).
  Page docs/pages/v48_timing2/ updated in place (6.6 MB): order -12..+12 then v4.7, keys 1-9 + 0, note says 1080 build. Deleted old page clips v/06_B3fit_shift{-6,-3,+0,+3,+6}.mp4 (lanczos build), shadow tree, r6 intermediates.
  Republish: pass v/06_B3fit24_shift{-12,-9,-6,-3,+0,+3,+6,+9,+12}.mp4 + index.html (v/06_current.mp4 unchanged); null v/06_B3fit_shift{-6,-3,+0,+3,+6}.mp4 (and from the earlier 05+06 version: v/05_t1_shift{+0,+2,+4,+6}.mp4, v/05_current.mp4, v/06_B3_shift{-6,-4,-2,+0,+2,+4,+6}.mp4 if still published). $0.
