# native_verse2_ovl: unit OVL (engine 2D overlays over act-3 verse 2 94.2-107.15 as an RGBA layer). Started 2026-12-02.
Parent: engine/checkpoints/native_verse2.md. Scratch: bakeoff/godot_native/out/v2/ovl*. No commits, no engine scene edits.

## survey
- Overlays drawn by the engine (no ffmpeg burn-in): act3/common.js make3D.render = post.render(world) -> clearDepth -> cur.ui2d
  (verse2_r5 FP crosshair, FX unit) -> SmoothSubs mesh (1920x216 sRGB canvas, MeshBasicMaterial, straight-alpha over at y 32.4 px
  from the bottom). type.zhan (type/overlay.js) renders the scene beneath then a full-frame transparent canvas quad (beats.js drawBig,
  graphite 绽 + halo/smudge blur, ShaderMaterial straight-alpha over). Runner flash/fade overlays come after. --mblur draws UI once at t.
- Subtitles in act 3 (ACT3_LINES): line 24 (shown, SUBS_V48 makes inWorld false), 25 'because' inWorld (none), 26 shown.
  core/ui.js CLEAR_FRAMES drop 1 = [80.81, 94.204): NO subtitle/UI in the drop 81.4-94.2 by design.
- Method: black/white difference matting through the real engine page (post.render replaced by a clear), tool
  bakeoff/godot_native/tools/v2_ovl_dump.mjs (no engine edits).

## 22:2x test k100-102 (97.53): layer = 绽 (halo + grain + yellow tip) + bar "Everything I love about life just blossoms / 我爱的一切，都在绽放"
  matches master f0101 by eye; RGB channel spread of (white-black) = 0 (pure alpha blend, matting is clean). Engine setup ~3 min.
  Full dump launched -> out/v2/ovl/o0001..o0389.png + meta_0_388.json (log out/v2/ovl_dump.log).
- comp tool: bakeoff/godot_native/tools/v2_overlay_comp.py (premultiplied box-downscale to 540p, straight over).

## 21:45 DONE
- Layer: bakeoff/godot_native/out/v2/ovl/o0001..o0389.png (straight RGBA 1920x1080, o(k+1) = 94.2 + k/30; 107 MB) + meta_0_388.json.
  o0001 (94.2, the dance.s1 video insert, which draws outside post.render and matted as opaque) blanked by hand: no overlay at 94.2.
  Timeline: k1-188 (94.233-100.467) 绽 + bar line 24; k189-200 (100.5-100.867) EMPTY (line 25 'because' is in-world, 绽 fades
  100.1-100.5); k201-388 (100.9-107.133) bar line 26 only (bbox 399,886-1520,1043). Line 26's bar runs on to 107.38 (past this window).
  No flash/fade in the window. FP crosshair (ui2d) excluded. White-black channel spread 0 on every frame (pure alpha blend).
- Check (mblur 8, master flags, 10 times): comp(layer, engine no-overlay) vs engine full: mean 0.002-0.007 /255 whole frame,
  0.013-0.028 in overlay px, p99 1. vs master f(k+1) in overlay px: comp 1.9-2.8 == full 1.9-2.8 (diff <= 0.003); without the layer
  47-77. t101.5: both 14.2 (engine world drift vs the v4.8b master, not the overlay). Outliers: 40 px at the 绽 pen tip (97.533,
  max 50; comp is closer to master than the fresh full render) and alpha-0 world noise at 100.4.
- Comp tool smoke-tested at 540p (vs area-downscaled engine full: mean 0.036).
