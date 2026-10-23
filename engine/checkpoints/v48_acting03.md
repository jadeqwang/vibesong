# v48_acting03 checkpoint (2026-10-21)
Brief: docs/v48_brief.md Part B (card 03). Cap $5. Work dir media/cutscenes/_work/v48/c03/. Clips engine/out/review/v48/acting03/. Page src docs/pages/v48_acting03/.
Live cut must NOT change: media/cutscenes/paper_0020/paper_0020_v47.mp4 (backup copy media/cutscenes/_work/v48/c03/paper_0020_v47.live.bak).
## STATE
- started; nothing submitted yet. Spend $0.
- 16:21 SUBMITTED 6 x Seedance 2.5 480p 5 s (~$3.08): specs media/gen/specs/v48_03{A,B}_sd25_t{1,2,3}.json (tools/cutscenes/pb_specs48.py), ids media/cutscenes/_work/v48/c03/jobs.txt.
  Collect: PY=~/Documents/1-music-shipped/moongazing/.venv/bin/python; $PY tools/gen/gen.py collect $(cat media/cutscenes/_work/v48/c03/jobs.txt)   (log media/cutscenes/_work/v48/c03/wait.log)
  Live clip backup: media/cutscenes/_work/v48/c03/paper_0020_v47.live.bak (md5 e0b1b25e85c0ba7c665e367cefb7d964). Restore: cp media/cutscenes/_work/v48/c03/paper_0020_v47.live.bak media/cutscenes/paper_0020/paper_0020_v47.mp4
- 16:29 all 6 takes collected: media/gen/v48_03{A,B}_sd25_t{1,2,3}_*.mp4. Spend ~$3.08.
- r1 VERDICT: all 6 ignore the first frame (recomposed: chain gone, centred/rounder off-model face; A1 + A3 came back PORTRAIT 480x854). Cause: prompt opened "Close-up of the young woman from the first frame" (v47 never named a shot size; v47 cur1 frame 0 == still). Not usable in the cut; B2 had the most natural acting (talks to the left, light hands, turns to camera grinning).
- 16:30 r2 SUBMITTED 3 takes (~$1.54; total ~$4.62 of $5 cap): specs v48_03{B_sd25_r2t1,B_sd25_r2t2,A_sd25_r2t1}.json (PIN line pins the composition, no shot size), ids media/cutscenes/_work/v48/c03/jobs_r2.txt, log media/cutscenes/_work/v48/c03/wait_r2.log. No more gens after this (cap).
- r2 VERDICT: all 3 keep the composition (chain stays, 16:9), canon OK in 3x crops at clip 1.0/2.6/4.1 (pink+blue caps up through the bun, headphones on neck, hands out of frame); face rounds out a little at the end of the push-in (B1 most). Acting: no miming; one intention each.
  Lags (eval/summary.txt): A1 -0.12 (r .72), B1 +0.04 (r .76), B2 -0.10 (closures; corr -0.57 is an outlier). Gesture energy 55/69/38 vs v47 cur1 99.
- Slots (pb_slot, lanczos from 480p, +0): media/cutscenes/paper_0020/paper_0020_v48_{A1,B1,B2}_lz_shift+0.mp4 (new files; live paper_0020_v47.mp4 untouched).
- 16:38 rendering review clips via media/cutscenes/_work/v48/c03/render_vars.sh A1 B1 B2 (swap+restore; restore cmd in the script header)
## DONE (unit idle, safe). Spend ~$4.63 of $5 (9 x Seedance 480p 5 s). Live cut unchanged (paper_0020_v47.mp4 md5 e0b1b25e... verified after renders).
- Review clips engine/out/review/v48/acting03/p03_v48_{A1,B1,B2}.mp4 (540p, audio, 17-26 s; renders exit 0, 0 page errors; frame check render_check.jpg shows each variant).
- Page source docs/pages/v48_acting03/ (index.html + v/{current,A1,B1,B2}.mp4, SOURCES.txt); NOT published.
- Ranking: A1 > B1 > B2. r1 takes (6) unusable (recomposed); kept in media/gen/ for reference only.
- To install a pick X: cp media/cutscenes/paper_0020/paper_0020_v48_X_lz_shift+0.mp4 media/cutscenes/paper_0020/paper_0020_v47.mp4 (or add a 'v48_X' value to CARDS_V47.p03 in engine/src/scenes/paper_inserts.js); then 1080 upscale (flux-video-upscale, ~$0.6) + timing variants for Jade's ear.
- 16:50 coordinator reviewed A1/B1/B2 contact sheets (natural, no miming; B1 face rounds/off-model at the very end) and PUBLISHED the page: https://claude.ai/artifact/NiDpjK6aTKVuGNktyG8U41 (source docs/pages/v48_acting03/). Waiting on Jade's pick ("Card 03 acting pick: ...").
## FINISH A1 (coordinator 2026-10-21: Jade picked A1; cap $2 for this step)
- 16:44 upscale submitted: spec media/gen/specs/v48_03_A1_up.json (flux-video-upscale precise 2.25x, creativity 0, as v47), seg media/cutscenes/_work/v48/upscale/seg_03_A1.mp4 = take frames 4..99, slot S0 19.766667, lag -0.12. Job media/cutscenes/_work/v48/upscale/job.txt; cost_note $0.58 in genlog. Collect: $PY tools/gen/gen.py wait $(cat media/cutscenes/_work/v48/upscale/job.txt)
- upscale done: media/gen/v48_03_A1_up_deaca6e898.mp4 (1922x1080, 95 frames; pb_upalign vs seg: shift 0 corr .986).
- slots media/cutscenes/paper_0020/paper_0020_v48_A1_shift+{0,2,4,6}.mp4 (pb_slot UP 19.766667 (-0.12-K/30) 20.1667 23.7667). +0 re-verified by closures (best from -0.01; 'imagination' m closure on the template at 21.50-21.63). No R18 warp: not needed at +0 (card starts after the 'b' of because, '-cause' opening on time); build one only if Jade picks +4/+6 and the line start looks late.
- INSTALLED (live): paper_inserts.js CARDS_V47.p03 = 'v48' -> paper_0020_v48.mp4 (= A1 shift+0). Restore v4.7: p03 'v47' (backup engine/out/bak_v48/acting03/paper_inserts.js.v47). node --check OK. paper_0020_v47.mp4 untouched.
- timing clips engine/out/review/v48/acting03/p03_A1_shift+{0,2,4,6}.mp4 (540p, audio, 17-26; exit 0, 0 page errors; frame check shift_check.jpg = A1). Swap script media/cutscenes/_work/v48/c03/render_shifts.sh restored +0 (cmp OK).
- Page source docs/pages/v48_acting03/ converted IN PLACE to the timing page (v/A1_{0,2,4,6}.mp4 + v/current.mp4; old v/A1,B1,B2.mp4 removed -> pass null on republish; pick output "Card 03 A1 timing: ..."). NOT published.
## STATE: DONE, idle. Spend this unit ~$5.21 ($4.63 takes + $0.58 upscale). Live: CARDS_V47.p03 = 'v48' (A1 +0). To apply Jade's timing pick +K: cp media/cutscenes/paper_0020/paper_0020_v48_A1_shift+K.mp4 media/cutscenes/paper_0020/paper_0020_v48.mp4
- 16:52 Jade: card 03 A1 timing = +0 (already live; paper_0020_v48.mp4 == shift+0 verified). Card 03 DONE.
