# native_battle_ovl: unit OVL (engine 2D overlays over the battle window s160-s356, t = 107.1333 + s/30). Started 2026-12-03.
Parent: engine/checkpoints/native_battle.md. Template native_stage_ovl.md. Scratch: bakeoff/godot_native/out/bt_ovl_*. No commits.
## 14:09 start: read COMMON_BRIEF + native_stage_ovl; surveying battle_ui / battle.js post-world draws.
## 14:11 survey: post-world draws = SmoothSubs bar, battle_ui ui2d (drawV4: feature tags only, 3D-anchored via engine camera project() of cast.anchor, 384x216 canvas x5, clamped in frame), runner FLASH quad (GUARD 117.23 s303, exactFrame). New tool tools/bt_ovl_dump.mjs (st copy + flash kind + tag/anchor meta). Dump 160-356 -> out/bt/ovl running (log out/bt_ovl_dump.log).
## 14:11 v2_overlay_comp.py --battle added (layer out/bt/ovl, s index, NK 357, missing ok; stage/v2 paths untouched). tools/bt_assemble.sh written.
## 14:16 STOPPED (coordinator: battle direction undecided, port on hold)
- DONE: layer bakeoff/godot_native/out/bt/ovl/o0160-o0356.png + meta_160_356.json (197 frames, chanSpread <= 1 = clean matte).
  Contents: subtitle bar s160-161, s197-s355 (gap s162-s196 matches master); BUG -> FEATURE tags (firefly s184-, moth s235-, beetle s281-,
  caterpillar s340-); GUARD flash quad s303 (alpha 0.3 full frame, kind 'flash').
- Tags are 2D (384x216 canvas, 5 px grid) anchored to cast.anchor(bug) projected by the ENGINE camera; plan was: keep the engine
  layer (Godot camera parity ~1e-6 -> identical on the 5 px grid), meta has anchor3 for reprojection. meta 'tag' field is approximate
  (tagBox lingers ~12 frames past my 1.1 s estimate at s268-280 / s314-339: T.since semantics not checked).
- Tools: tools/bt_ovl_dump.mjs (new), tools/bt_ovl_check.py (new, untested), tools/bt_assemble.sh (new, syntax-checked, not run),
  tools/v2_overlay_comp.py --battle (added; stage output re-verified byte-identical on out/st1/straw -> stfinal, 159/159 frames).
- NOT done: check renders (full/noovl mblur 8) vs master, one-frame glitch decisions, visual check of tags, bt_assemble smoke run.

# DANCE (resumed 14:52, brief bakeoff/godot_native/out/db/DANCE_BRIEF.md; menu-battle layer out/bt/ovl stays parked)
## 14:52 plan: subs-only dump s100-s356 (bt_ovl_dump --only subs) -> out/db/subs; UI drawn by a new canvas tool (engine
  Fusion Pixel fonts + battle_ui win() style, 384x216 x5 nearest) -> out/db/ui; builder merges rewind tint/scanlines + subs + UI ->
  out/db/ovl o%04d (OUTPUT s index, after the rewind edit); db_assemble.sh does the edit + comp (v2_overlay_comp --battle --ovl out/db/ovl).
## 14:56 tools written: tools/db_ovl_events.json (timing: menu, SYNC steps, 16 pops, rewind s330-s335, per-shot fallback anchors),
  tools/db_ui.mjs (2D canvas in the engine page: fonts/raster from core/text.js, battle_ui win() + palette; projects 3D anchors via
  --cams/--anchors, else fallback), tools/db_ovl_build.py (rewind tint+scanlines+VHS band | subs | UI x5 nearest -> out/db/ovl).
  Test over master frames: out/db_ovl_t1/sheet.jpg looks right. Subs-only dump waiting on the GPU lock.
## 15:04 DANCE OVL first pass DONE
- Subs: the GPU subs-only dump was cancelled (long GPU queue); instead tools/db_subs_from_dumps.py cuts the bar (y >= 860) from the
  existing engine mattes out/st/ovl (s100-159) + out/bt/ovl (s160-356) -> out/db/subs (no typing box / tags; s303 GUARD flash: bar of s304).
  Opaque bar px vs master 2-5.7/255. Bar gaps (engine lyric timing): none at s162-s196, s261-s288, s356.
- UI: out/db/ui (db_ui.mjs, fallback anchors: no cams.json / anchors yet; projection unit-tested for pos+tgt and basis forms).
- Layer: out/db/ovl o0100-o0356 (OUTPUT index after the rewind edit). Rewind out s330-s335 <- normal s327..s317 (every 2nd, backwards).
- tools/db_assemble.sh smoke-tested with stand-in frames (master 540p as out/dbtest/db): 4 mp4s, 257/257/257/745 frames;
  out/db_ovl_t1/final_sheet.jpg. Needs from units: W out/<tag>/db + out/<tag>_notrip/db (s336-356) + out/db/cams.json; FXB/CAST anchor json.
