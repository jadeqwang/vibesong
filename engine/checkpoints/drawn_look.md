# Drawn look test (in-engine, Godot) + "vibecoded into completion"
Agent: look-test (2026-12-03). Brief: drawn material (paper/pencil line/hatch/coloured pencil) on one room of half 2, behind a flag,
completion driven by band actions; page docs/pages/drawn_look_local/. No commits. $0.

## Log
- 15:48 start. Read handoff r10, brief (no completion section from Fable yet), world doc, decisions concepts-r1. Stretch candidate: Room A world_a2 0:148 (88.067-92.967: A2 walk, LZ plug, A3 FUNCTIONS chord, A4 receiver).
- 15:53 STRETCH chosen: causeway trio walk 82.4-86.367 (render_clip.sh frames 30:150; first-half world ../godot_look/world): sky + sea +
  near voxel cypresses (avenue_0..4) + green causeway + strumming + dance-walk + Jade's cypress flicks (act3_bhv TREE_HITS 81.87/82.93/84.15/85.19/85.63).
  Fable's beat sheet for 81.4-86.4 = "colonnades/cypresses hinge up one per whistle note, Jade flicks cypresses into colour" = completion fits.
  Room A (88-93) considered: little sky, many cuts -> maybe a 2nd part (A3 FUNCTIONS chord 89.3-91.37 = puzzle event) if time.
- 15:53 DOWNLOADS (bakeoff/drawn_dl/, self-gitignored '*'): Poly Haven CC0 2K HDRIs kloofendal_48d_partly_cloudy_puresky (pick: clouds
  draw well), qwantani_late_afternoon_puresky, rustig_koppie_puresky, syferfontein_18d_clear_puresky; ambientCG CC0 Paper001-006 1K (pick Paper001).
- DESIGN: no edits to world.gdshaderinc/final/sea: drawn_look.gd builds DRAWN shader variants at runtime by text-patching them (anchors),
  + outline quad (depth/normal, blend) + paper in final + HDRI sky + completion field (global events texture) ; hook = 2-3 additive lines in native_main.
  Reusable parts -> ~/Documents/playthru/godot/addons/playthru/drawn/ (new files only).
- 16:04 PROBE ok (Godot 4.7.2): fragment->light varyings, instance uniform, runtime global sampler2D, normal_roughness quad.
- 16:04 BUILT (untested): playthru godot/addons/playthru/drawn/{shaders/drawn.gdshaderinc, drawn_surface, drawn_outline, drawn_sky,
  completion.gd, props_cypress.gd, README.md}; vibesong look/drawn/{drawn_look.gd, make_events_causeway.py -> events_causeway.json (61 events)};
  native_main.gd: 3 additive lines (# (drawn)): var drawn; setup after _build_plan if --look drawn; update(t) after _st_dbg. NOTE to main session:
  native_main.gd is shared (battle agent has uncommitted edits too) - my change is the 3 '# (drawn)' lines only.
  Test stills: out/drawn/still.sh <tag> <frames> [--look drawn ...].
- 16:05 PIVOT: Fable's completion system landed (world doc 9, brief 10; coordinator confirmed). Following it: ROOM A 86.4-94.2,
  two channels f (graphite structure) / g (colour), looks BLANK/SKETCH/FIXTURE/FUNCTION/LIVE, fronts = max(base, events), tint band,
  pop-up spring, f passed to the outline pass (encoded in roughness). Causeway events kept as a side file (not the deliverable).
- 16:11 REWROTE for f/g: drawn.gdshaderinc (drawn_fg max-of-fronts, spring pop, tint band, rough code), completion.gd (3-row events, add(dict)), drawn_surface (base/hinge), outline (f decode from roughness: boiling 3-stroke SKETCH -> clean FIXTURE, BLANK faint), drawn_look.gd (objects: draw/ship/pop/hold/after), make_events_rooma.py -> events_rooma.json (21 field events, 5 object groups). Causeway generator removed. Stills: out/drawn/still2.sh <tag> world_a2 <idx>. r1 stills queued (idx 28,62,70,140).
- 16:12 waiting on GPU queue (battle agent has 4 jobs ahead). Baseline 'current' = dr5/act3 k150-347 (86.4-92.967, Godot); drawn render plan: world:0:50 + world_a2:0:185 (to 94.2).

## 2026-12-03 17:07 r2 stills OK (no shader errors)
- 3611 world mats patched, sea, sky (kloofendal), 21 events, 5 groups, 9 trees. Look reads as drawn (pencil outline, hatching, paper sky with pencil clouds, chord ring visible).
- Fixes: _solve_yaw uses M.sun basis (global g_sun_dir was Nil); exposure now a multiplier (default 0.72) on the shot's value; replaced cypresses follow source voxel visibility/placement per frame (r2 had trees in front of the slab where baseline has none).
- r3 stills running (same frames). Next: full render render_room.sh, page.

## 2026-12-03 17:28 r3 stills OK; full render launched
- r3: no errors, sky yaw solved 43.9 deg, trees now only where the voxel ones are visible, exposure x0.72 calmer.
- Known: grassy ground reads as heavy stipple (outline pass on grass tufts); near DOF-blurred SKETCH walls read as blank paper.
- Running: out/drawn/render_room.sh d1 --look drawn, then PARTS=world_a2:148:185 render_room.sh base_tail (baseline 93.0-94.2 to finish the current-look clip; dr5 has k150-347). Log out/drawn/d1_run.log.
- Page skeleton pieces: docs/pages/drawn_look_local/_head.html, _tail.html (to be assembled into index.html; delete the pieces after).

## 2026-12-03 17:59 d1 part world done (k150-199), A2 part + base_tail running
- render_room.sh first run stopped at the link loop after part world (missing f0050); frames linked by hand; link loop now skips missing files.
- Running: PARTS=world_a2:0:185 render_room.sh d1 --look drawn; then base_tail. Log out/drawn/d1_run2.log.
- Page builder: out/drawn/tools/page.py (writes docs/pages/drawn_look_local/index.html, version drawn-r1-2026-12-03, 3 cards). Clips: out/drawn/tools/clips.sh -> out/drawn/page_media, then hard-link into docs/pages/drawn_look_local/media.
