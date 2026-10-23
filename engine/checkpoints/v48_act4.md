# v48_act4 checkpoint (2026-10-21)
Items: A3 lock reveal, A4b gang wide, A5 bridge (coverage + drain hold), A7 act4 HUD. Brief docs/v48_brief.md. $0.
Backups (pre-edit): engine/out/bak_v48/v48_act4/{main3d,glyph,hud2d,montage,eraser3d,world4,overlay}.js. Restore: cp those back to src/scenes/act4/.
Clips engine/out/review/v48/v48_act4/.
## STATE
- started; backups made. Nothing edited yet.
- 18:10 edits in main3d.js: BOSS_V47 'coverage', LOCK_V48 'reveal', GANG_V48 'front', HUD_V48 'calm' (node --check OK). Rendering 120.5-142.
- 18:16 lock tuned (r4): low start GY+29 behind-left 57deg, rises by pow 2.5, th1 0.35, hide <70; sheet lock_sheet_6fps_137-141.jpg. Rendering 152.5-175.
- DONE (18:22). Live in src/scenes/act4/main3d.js (node --check OK): BOSS_V47 'coverage' (v4.7 'coverage_ui'), LOCK_V48 'reveal', GANG_V48 'front', HUD_V48 'calm' (each null = v4.7).
  Clips engine/out/review/v48/v48_act4/: new_120-142.mp4 vs v47_120-142.mp4, new_152-175.mp4 vs v47_152-175.mp4, lock_sheet_6fps_137-141.jpg, gang_156.1.jpg.
  A5 drain hold NOT built: 123.354-125.769 is covered by the couplet overlay (show/main.js type.couplet -> scenes/type/overlay.js), 125.769-129.385 by the paper cards; no 3D on screen in the dropout. Needs a coordinator call on main.js/type.
  Act5 HUD (173.02-174.4): not seen in the 152.5-175 render (no 100% LOADING over drop 2 now); act5 owner to confirm.
  Note: main3d.js had a syntax error for ~1 min (~18:15) during an edit; any render by another unit that loaded act4 then may have failed.
- coordinator 10-21: A5 drain hold SKIPPED (dropout window already quiet: couplet split-screen + paper cards; callouts gone). GANG wide sent back: heroes too small, Charlie idle.
- 18:28 coordinator revision applied: GANG_V48 'front' r2 = camera low (GY+40) and 178-192 from the line, heroes ~38% of frame and centred (FL48 layout), Charlie + Ricky strumming via playFig on the 8ths/quarters, Jade 'victory', the pink Eraser (right) + features (wheel right; lamp, ladybug, caterpillar left; glider top) flanking and dancing, chunks/rings/beam hidden in the shot. A5 drain hold skipped (coordinator). Re-rendered new_152-175.mp4 + gang_156.1.jpg. Backup of the r1 file: engine/out/bak_v48/v48_act4/main3d.js.gang_r1.
