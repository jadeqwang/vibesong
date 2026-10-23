# v48_chorus checkpoint (2026-10-21) — brief docs/v48_brief.md A2
Owns scenes/act2/*. Backup: out/bak_v48/v48_chorus/chorus.js.v47 (restore: cp out/bak_v48/v48_chorus/chorus.js.v47 src/scenes/act2/chorus.js).
## STATE
- started; reading chorus.js. Nothing rendering.
- switch CHORUS_V48 = 'huddle' (chorus.js ~:65; null = v4.7). Edits: HUDDLE/HIN/HOUT/HCAM consts (near ENTER_UP), PB.y 108 when on, heroState huddle block (editor floor),
  ENTER jump 9 px + Ricky faces the key, camera push/punch, cBack batch + h48 hatch tiles (graphite sweep residue + rainbow wave at 800 px/s from FUNC_C), 2x pencils, word stamp.
- stills sheet out/review/v48/v48_chorus/sheet_stills1.jpg looked right; alphas raised; next: 40-69 clip.
- 2026-10-22 10:02 DONE. The 18:2x render never ran: it was stuck in my GPU wait loop, no log was written. Re-rendered with the GPU free.
  Fixes after the first clip: the graphite hatch moved to the ungraded cBack batch and brightened (#c8c8d0 a0, 2 lines), because low-luminance hatch vanished in the post;
  rainbow hold changed to front -> whole frame at mid -> dims together at OHS[0]-0.25 -> off at GOES (per-tile ageing had left a dark hole growing out from Jade).
- LIVE: CHORUS_V48 = 'huddle' (chorus.js ~:65). null = v4.7. node --check OK.
- Clips (540p, audio, 39-69 s): out/review/v48/v48_chorus/chorus_huddle.mp4 (new), chorus_v47.mp4 (cut from full_v4.7.mp4 for comparison).
  Sheets: sheet_1fps_41-69.jpg, sheet_fixfun_55-61.jpg (4 fps), sheet_stills1.jpg (first stills). Dir 13 MB.
- Not done: no extra page hopping at 41-44 (the page sky already moves: chute, landings, the boomerang fetching Ricky's TAB; zooming in would crop the TAB arc).
- Note for later: launch cut 1 (41.0-59.4) needs a refresh (box raised, huddle framing).
