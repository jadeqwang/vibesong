# v48_sync06 checkpoint (2026-10-22)
Task: per-syllable mouth timing, card 06 v4.7 (06b cur2) vs B3; warp if credible; page src docs/pages/v48_sync06/. $0. Live untouched.
## STATE
- started. Nothing running.
- DONE 13:20. $0. Live untouched (paper_0223_v48.mp4 == B3fit_shift+0; CARDS_V47.p06 'v48').
## Method
FaceMesh lip gap (media/cutscenes/_work/v48/sync06/curve.py, OSPY = orbital-sunrise venv with mediapipe) on the 480p takes and on the card slots as cut
(30 fps, song t = 143.40 + k/30); per-frame mouth crop sheets engine/out/review/v48/v48_sync06/{v47,b3}_mouths.jpg; vocal events from the pb_tmplsync "06"
syllable map; for each event the take's matching extreme (max for a vowel, min for a closure) within ±0.20 s; residual in frames @30.
## Per-syllable residuals (frames @30, card slots as rendered)
| take | I | just | ask | m | my | s | elf | f | what | it | is |
| v4.7 (lag −0.09) | 0 | −1 | +1 | 0 (closed) | −1 | +1 | 0 | −1 (closed) | 0 | −6 | −4 |
| B3 +0.34 | 0 | +1 | +1 | −1 (NOT closed, gap .30) | +1 | +6 | +6 | −4 (closed) | +2 | −5 | +3 |
| B3 +0.933 (live) | 0 | −4 | −4 | +1 (closed) | +5 | +4 | +5 | −4 | −3 | +4 | −1 |
(it/is are legato in every take: ambiguous peaks; the card cuts at 146.2.)
## Verdict
v4.7 snaps: both lip closures (m, f) land within a frame and every vowel through "what" within ±1. B3 is neither a constant offset nor a tempo drift: it
improvised its own mouth. It closes its lips once in "myself", and that closure comes BEFORE the "-elf" vowel (vocal order: m, my, s, elf, f). No monotonic
warp can reorder that, so no warp was built. Best constant for B3's vowels = +0.34 (vowels I/just/ask/my within 1 frame, m never closes, closure 4 f early
for f); the live +0.933 lands the m but leaves the vowels ±4-5 frames, alternating = the "aligned, then slipping" Jade heard.
## Options
(a) keep v4.7's card 06 (snaps today; switch p06 'v47'); (b) B3 at +0.34 (slot media/cutscenes/paper_0223/paper_0223_v48_B3c_lag0.340.mp4, 1080 hybrid:
take frames 16-23 lanczos + 24-118 upscale, patched 95/103 detected, 3x crops read 1420 MHz; to install copy over paper_0223_v48.mp4; for the master a
$0.58 re-upscale of take frames 16-118 removes the 5 soft frames at the card start); (c) regenerate the B3 "touch" direction: 6 takes 480p (~$3.08) + one
1080 upscale (~$0.58) ≈ $3.7, screen each with events.py/plot.py (accept m and f closed within ±1 frame, vowels within ±2 at one constant lag).
## Files
engine/out/review/v48/v48_sync06/sync_plot.png, {v47,b3}_mouths.jpg, 06_B3c_lag0.340.mp4 (540p, audio, 141.5-148, shadow tree, exit 0, 0 page errors; verified = its slot)
media/cutscenes/_work/v48/sync06/: curve.py, mouthsheet.py, events.py, plot.py, analyze.py, *.npy, events.json, b3_f16_patched.mp4 (1080 24 fps patched master, take frames 16-118, S0' 143.5667)
Page src docs/pages/v48_sync06/ (v4.7 / B3 +0.34 / B3 fit + the plot; Copy "v4.8 sync 06: …"), 2.2 MB, NOT published. Publish with root = that dir: index.html + v/06_v47.mp4, v/06_B3c034.mp4, v/06_B3fit.mp4, v/sync_plot.jpg.
Shadow tree engine_v48sync deleted; unused 0.273/0.407 slots deleted.
