# COLLAB clothes: Max (xmc*) — status

Agent: opus-clothes (Max). Folder: work/max_r1/tmp/collab_clothes/. Brief: docs/briefs/clothes_collab_2026-12-07.md.
Phase: pre-approval (cameras, callout sheet, library survey). NO garment modelling until Jade approves the callout.

## Log
- 2026-12-07 start: read brief + refs. Pinned Max build aw4w: Body = full MakeHuman body in T-pose (x ±0.74 m), head ~1.61 m; no clothes.
- Art read written: ART_READ.md (stripe period ~33 mm, 1:1 duty, colours, garment details). Crops in crops/.
- Callout take a (Codex gpt-image, ref body_turn.png only): callout/xmc_callout_a.png. Good overall; WRONG: back yoke stripes vertical (art: horizontal), stripes ~1.5x too wide (~14 across front vs ~21 in art). Take b = edit of a fixing those (running in tmux xmc_callout_b).
- Library survey delegated to a subagent -> library_draft.md.
- Cameras: pose landmarks detected (cam/xmc_pose_detect.py, mediapipe heavy), Body+bones exported CPU-only (cam/xmc_bl_export.py -> xmc_body_rest.npz, not committed).
- Floor (drawing-only BA, cam/xmc_floor.py -> cam/xmc_floor.json): ALL 0.65 % of figure height RMS (front .64, q34 .45, side .87, back .67; max 1.6 %). Drawing-only yaw/pitch poorly constrained (q34 ~ -29, side ~ -95).
- Model camera solve running: cam/xmc_cam_solve.py (landmarks + shared A-pose on aw4w Body, CPU) -> cam/xmc_body_cams.json + overlays.

- Floor v4 (final, yaw priors so the ortho front/back mirror minimum can't win; mediapipe back labels kept as detected, a swap test made it far worse): ALL 0.64 % RMS of figure height (front .64, q34 .45, side .84, back .66; max 1.6 %). cam/xmc_floor.json
- Model camera solve v6 (cam/xmc_cam_solve.py -> cam/xmc_body_cams.json, overlays cam/xmc_overlay_*.jpg, residuals cam/xmc_resid_mm.json):
  landmarks + shared A-pose + ONE shared scale (one sheet) + hair-top silhouette anchor, pitch/roll priors.
  yaw front -0.6, q34 -23.9, side -85.1, back 179.3; pitch -2..+2; scale ~545 px/m.
  landmark RMS 2.1-3.5 % (ALL 2.9 %) vs floor 0.64 % -> the gap is PROPORTION, not camera: model shoulders ~5 cm narrower each side,
  model elbows/wrists 5-7 cm HIGHER than drawn (drawn arms longer / hang lower), drawn shoes toe-out 6-9 cm. Head-region IoU .83/.90/.79/.90,
  hair top within 1-6 px except side (6 px). Body-vs-clothed full IoU .44-.59 (expected: clothes ease; becomes the garment target).
  Solved A-pose: arms abducted ~68 deg down from T, elbows ~7-10 deg, legs ~5 deg apart.
  FINDING: Body's torso has a female bust (side view: chest front at z 1.1-1.2 m is 5 cm proud of the belly; Body inherited from Jade's base?). Must be resolved before shirt fitting (not my mesh: ask coordinator).
- Callout take b: callout/xmc_callout_b.png = CANDIDATE for Jade (narrower stripes ~20 across, yoke stripes horizontal). Take a kept for comparison.

## RESUME (update each step)
Done: ART_READ.md; callout a+b (b = candidate); floor; model cam solve v6; residuals.
Done: library survey -> library_draft.md (top picks: male_casualsuit03 CC0, punkduck_male_classic_jeans CC-BY, punkduck_tennis_shoes CC-BY, krio302 Strat CC BY 4.0).
Next: commit text only; final report to coordinator; WAIT for Jade's callout approval + Body questions before any modelling.
