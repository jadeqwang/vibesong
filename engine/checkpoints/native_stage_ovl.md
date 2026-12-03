# native_stage_ovl: unit OVL (engine 2D overlays over the stage window s1-s2 + s75-s159, t = 107.1333 + s/30). Started 2026-12-03.
Parent: engine/checkpoints/native_stage.md. Template native_verse2_ovl.md. Scratch: bakeoff/godot_native/out/st_ovl_*. No commits.

## 08:47 survey
- Post-world draws in this window: make3D SmoothSubs bar (UI_V4: battleOwnsSubs false -> lyric bar is SmoothSubs), cur.ui2d = battle_ui
  canvas (bui.ui2d; typing box / windows / tags), type.wutai (type/overlay.js canvas quad, 109.58-110.41), runner flash/fade.
- battle.js update(): useV2 (t < ENC 107.15 or swirl frames) -> v2.update + v2.smooth.set(null) => no bar at s1-s2 by code.
- New tool bakeoff/godot_native/tools/st_ovl_dump.mjs (generalised v2_ovl_dump: --t0 index, eng_page flags, noovl = skip all renders
  after the world's post.render). Test dump s1-s2 running.
## 08:48 code findings + queued
- UI_V4 (BATTLE_UI_V3 not set) -> battle_ui drawV4: in this window ONLY the typing field (CMDS_R5[0].field open 111.24 / type 111.36-111.66
  / ENTER 111.705 / close 111.86 = s123-s141). Feature tags (drawTags 'feature') start at 113.28 (out of window). Hearts/MISS tags are
  V3-only (not drawn). => no 3D-anchored UI in s1-s159. Swirl (107.15, 4 frames) not drawn in r5 (battle render: bui.render only if !r5).
- s1-s2: battle update useV2 -> v2.smooth.set(null): the verse-2 bar is suppressed in code (the "to 107.38" was SmoothSubs hold logic
  in verse2's own entry, which ends at 107.15).
- comp tool v2_overlay_comp.py: --stage (layer out/st/ovl, o%04d=s, missing layer files = copy), --ovl-t0/--ovl-off, input gaps OK.
- Queued (GPU lock): dump 1-2,75-159 -> out/st/ovl (log out/st_ovl_dump.log) then check s2,80,92,105,128,134,138,150 mblur 8
  -> out/st_ovl_check (log out/st_ovl_check.log).
## 08:55 dump done: out/st/ovl o0001-2 + o0075-o0159 + meta_1_159.json; chanSpread 0 on every frame (pure alpha blend)
- s1-s2 EMPTY (only the empty subs scene drawn: v2.smooth.set(null) in battle update). s75-s98 舞台 (type.wutai; out-fade 110.36-110.41,
  s98 at ~10%) + bar line 27 世界 是我的舞台; s99-s105 bar line 27 only; s106-s159 bar 不用背语法 (line 28); s123-s141 + typing field
  (bbox from x15 y700). No flash/fade, no swirl, no anchored tags.
## 08:56 check 1 (noovl = skip ALL post-world renders): s128/138/150 comp==full (0.024 in ovl px, master 2.0-4.4 both);
  s80/92/105 world differed (other post-world 'Mesh' draws, mblur accumulation?) -> noovl now skips only subs/bui/type-quad draws.
  comp tool fix: frame-time tolerance 1e-3 -> 0.02 (--t0 107.1333 is 1e-3 frame off 3214/30). Re-check queued (10 frames).
## 08:59 check 2 (noovl skips subs/bui/type only), mblur 8: comp==full (0.013-0.034 in ovl px, master diff identical) at
  s2(empty) 92 98 123 128 138 150 159. MISMATCH s80 + s105: the full render's bar box is darker (effective alpha 0.73-0.75 vs layer
  0.549; master 0.746-0.742 = the master has it too). Text/type px fine. Tracing the mblur call sequence (out/st_ovl_check/tr, nomb).
## 09:16 s80/s105 darker bar: ONLY under --mblur 8 (no-mblur full: eff alpha 0.549 = layer). Final world pass is opaque and
  the final-pass UI draws once (trace out/st_ovl_check/tr/trace_s0105.txt); darkening also leaks ~1 px outside the box (halo) ->
  mechanism not found yet. Rendering full+noovl mblur 8 for all s75-159 (out/st_ovl_mball) to map which frames have it.
## 09:30 DONE
- Layer bakeoff/godot_native/out/st/ovl/o0001-o0002 + o0075-o0159 (straight RGBA 1920x1080, o<s> = 107.1333 + s/30) + meta_1_159.json.
- Full sweep (engine full + noovl at --mblur 8 for all s75-159, out/st_ovl_mball): comp(layer, noovl) vs full = 0.18-0.26 /255 in overlay
  px on 83 frames (whole frame <= 0.003); master diff identical to the full render's (+-0.02). Exceptions s80 + s105: the mblur render
  (and the master) show the bar box darker for that ONE frame (eff alpha 0.73 vs 0.549, + ~1 px halo; not present without mblur;
  mechanism unresolved: a sub-frame artefact around the subtitle). Those two layer frames are now calibrated to the mblur render
  (out/st_ovl_mball/calib.py): comp-full 1.0 / 1.5 in ovl px (was 3.5 / 13.1); vs master 4.55 / 3.74 (full 4.13 / 3.15).
  Clean (undarkened) mattes kept in st/ovl/alt_clean/ if the coordinator prefers no 1-frame flicker.
- 540p comp smoke test vs area-reduced engine full: mean 0.012-0.072.
