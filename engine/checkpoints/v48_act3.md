# v48_act3 checkpoint (2026-10-21)
Brief: docs/v48_brief.md A4a (rap restage facing camera), A9 (flood = one high wide wavefront), A7 part (single BUG->FEATURE tag ~118.3).
Switches (planned): RAP_V48, FLOOD_V48, TAG_V48 (null = v4.7). Backups out/bak_v48/v48_act3/. Clips out/review/v48/v48_act3/. $0.
## STATE
- started; reading code. Nothing edited.
- edits in (node --check OK): battle_ui.js TAG_V48 'one' (drawTags); flood_wave.js FLOOD_V48 'wide' + FLOOD_WIDE_CUT 119.33 (state(): low crest band after the cut); battle.js RAP_V48 'face' (shots RAP_FACE 111.662 / RAP_FIRE 112.471 / RAP_MOTH 114.492 / RAP_LOOP 115.303 replace EH[0]/SENT_OTS/T4 OTS; rapJade groove + lip sync lines 28/30/32), flood wide shot spliced into K9_SHOTS. Restore: cp out/bak_v48/v48_act3/{battle.js,flood_wave.js} src/scenes/act3/ && cp out/bak_v48/v48_act3/battle_ui.js src/show/
- next: render out/review/v48/v48_act3/act3_new.mp4 108-124 and look.
## DONE (2026-10-21)
Live: RAP_V48 'face' (battle.js:~70), FLOOD_V48 'wide' + FLOOD_WIDE_CUT 119.33 (flood_wave.js:~41), TAG_V48 'one' (battle_ui.js:~91). null each = v4.7.
- rap: RAP_FACE 111.662 low front-on from her left; RAP_FIRE 112.471 reverse from the bug side (firefly fg, Jade + Charlie facing us, LAMP 113.28); SENT_CUT front-on kept 113.885-114.492;
  RAP_MOTH 114.492 from the arch side (R0 column culled), Jade colouring the moth -> GLIDER; RAP_LOOP 115.303 beyond the beetle loop (axle, boomerang, WHEEL). 116.88 on unchanged.
  rapJade(): beat nod / chest bounce / bar sway / left-arm 8th pumps + accent punches, lip sync lines 28/30/32 (only while anim 'sing'). Groove is subtle (10 deg nod).
  Charlie keeps a cap 113.35-116.78 under RAP_V48 (v4.7 was hatless 112.95-115.98, hidden from behind; front-on it broke canon).
- flood: front-on plant to 119.33, then ONE wide to 121.405: plant point just below frame, the ring's outgoing arc sweeps bottom -> horizon as a low hatched band, grey world -> colour behind it.
- clips: out/review/v48/v48_act3/act3_v47.mp4 (cut from full_v4.7) vs act3_new.mp4 (108-124, audio); sheet_new_110-123_2fps.jpg; groove_check.jpg; sheet_moth_final.jpg.
Restore all: cp out/bak_v48/v48_act3/{battle.js,flood_wave.js} src/scenes/act3/ && cp out/bak_v48/v48_act3/battle_ui.js src/show/
- coord note applied: T3's low lamp shot (113.68) dropped under RAP_V48 (moth alone in the sky, Jade cut off); RAP_FIRE now holds 112.471 -> SENT_CUT 113.885 through the LAMP (113.28) and the moth's dive entering top-left. Nod 10 -> 16 deg, chest 5 -> 7. act3_new.mp4 + sheet re-rendered; superseded clip deleted.
