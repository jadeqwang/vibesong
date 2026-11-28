# godot_fix_guitar: Max/Charlie guitar arms/hands in the Godot bake-off (handoff items 0-6, 9 + Max/Charlie seams), 2026-11-26
Scope per coordinator brief. Not faces (item 8), not jade.glb (thigh agent: engine/checkpoints/godot_fix_thigh.md).
Local page only, no publish, no commits. fal cap $2.

## Log
- start: read handoff, bakeoff_godot.md, qa README, characters README.
- item 0 DONE (QA): bakeoff/qa/guitar_qa.py (new module) + 3 small hooks in check.py (run: R['g_guitar']; md: section "Guitar playing (g)";
  compare: guitar rows; compare also tolerates pair keys missing in some files). Backup check.py.preguitar.bak.
  Dumper (bakeoff/godot/scripts/dumper.gd, backup .v2bak): writes character extra.hand (wrist + 15 finger joints per side), guitar frame
  points g_origin/g_xtip/g_ytip/g_ztip, guitar_shape (body ellipse+slab, neck capsule, strum zone, strings z), free_windows (Charlie hat).
  **BUG FOUND: v1/v2 dumps read the PRE-IK pose** (SkeletonModifier3D results only exist during the skeleton update; Godot restores the
  pose after). Dumper now records each hero from Skeleton3D.skeleton_updated (main.gd quits one frame later; --dump_sync direct = old).
  So the earlier godot_v2 QA (feet, angles, arm-torso) did NOT see the IK legs/arms either.
- v2 baseline with fixed dumper (hero.gd unchanged): bakeoff/godot/out/v2qa/godot_sig.pose.json -> bakeoff/qa/out/godot_v2g.{md,json}
  Charlie: straight arms L 444 samples (81%), R 473 (100%) flex 0 = IK out of reach (CONFIRMS straight-arm cause); fret palm faces away
  median 101 deg; R forearm into guitar body median 4.2 cm (p95 5.2), L forearm through neck 4.0 cm; torso gap median 5 cm.
  Max: R forearm into body 5.4 cm in 100% of frames (= the CLIP), L forearm through neck 4.7 cm 100%; fret palm faces away 129 deg;
  R arm straight 255 samples (45%); strum pick 5.6 cm off the strum zone; finger curl ~16 deg (mittens, both).
- design (writing hero.gd now; backups scripts/*.gd.v2bak): arms = own analytic 2-bone IK writing bone poses (no TwoBoneIK3D for arms),
  palm-frame from rest finger joints (d = wrist->Middle1, a = Index1-Pinky1, n = palm normal), guitar in a torso frame (Hips origin,
  Spine2-Hips up) placed by solving clearance against CPU-skinned torso verts over the clip, strap = per-frame ribbon mesh (not under
  the guitar node so QA prop surface excludes it), fingers curled on rest-relative axes, Charlie cap = Spring_Cap1 bone flown
  84.98->85.30 switch(x 12.44)->85.66 head; close-up cams + --shots in main.gd.
- items 1,2,3,5 first pass DONE in hero.gd (backup hero.gd.v2bak) -> QA t4 (bakeoff/qa/out/godot_t4.md):
  Max: fret gap 0.8 cm, palm 15 deg, strum gap 0, R forearm-body pen median 0 / worst 0.7 cm, straight arms 0/0, finger curl 115/135.
  Charlie: same class of numbers, R forearm worst 1.9 cm (1 sample, hat throw start), straight arms 0/0.
  Tools: bakeoff/godot/qa.sh <tag> (dump+QA), shots.sh <outdir> <t1,t2> <cam..> (stills; cams close:<hero>:<front|right|left|top>:<dist>).
  Remaining: guitar_max vs charlie body / guitar_charlie vs jade = formation (heroes overlap 81.6-82.9, pre-existing in v2 too).
- t5/t6: strum elbow pole lowered (behind upper edge, pushed up until the forearm clears) -> all angle WARNs gone (Max R elbow_backward 131,
  wrists <= 55). Item 6: Charlie hat: hand off strings 84.68 (IK-weight blend), grabs cap 84.82, throws 84.98; cap = rigid copy of the
  cap faces (_split_cap: body swaps to a cap-less mesh + dark hair dome while it flies; moving the bone stretched border verts),
  flies to the switch (x 12.44) and back on the head at 85.66. Stills out/t6/g3.png OK. Weak: thin ring of hair-border verts around the dome.
- coordinator: thigh agent DONE; seams fix = prep.py weld + tools/fill_cuts.py ("fill_cuts": true in cfg) + mesh_qa.py. NEXT: rebuild max/charlie.
- seams: backups characters/{max,charlie}.glb.pre_guitar.bak, _work/<h>/{prep,rig}.pre_guitar.blend, cfg/<h>.json.pre_guitar.bak,
  anim/_bak_pre_guitar/. Re-ran prep.py (weld) + rig.py with "fill_cuts": true (default voxel 0.006 worked: orphans 79/77):
  fill patches max 7 / charlie 10, boundary edges after 0. Contact sheets characters/check/{max,charlie}_contact.png (parts in _parts/):
  side holes gone. Anims rebaked (bake_anims.sh max charlie). make_page.py updated for v3 (backup .v2bak, VER bk2), not yet run.
- DONE (item 9): v3 rendered bakeoff/godot/out/v3/{show,trio}.mp4 + hands close-ups out/v3cu/*.mp4 (render.sh v3; CAMS=close.. render.sh v3cu).
  QA bakeoff/qa/out/godot_v3.{md,json}; compare bakeoff/qa/out/compare4.md (current | r15_v2 | godot_v2g | godot_v3).
  Page docs/pages/bakeoff_local/index.html (LOCAL, VER 2026-11-26bk2): Godot v3 version button (show/trio_godot3_v3.mp4), hands
  close-up stage (hands_{max,charlie}_v3.mp4), hands_v3_sheet.png, guitar QA tables v2g vs v3.
  v3 guitar QA: Max PASS, Charlie WARN (1 hand sample 2 cm at 84.742 hat start). Straight-arm samples 0/0 both (v2: Charlie 444/473, Max 0/255).
  R forearm in body median 0 (v2 4.2/5.4 cm); fret palm 8-15 deg (v2 101/129); finger curl ~116 (v2 ~17). Angles all PASS. Mesh holes 0.
- Known weak: guitar_max neck vs Charlie / guitar_charlie vs Jade (formation, pre-existing); Charlie hair dome reads like a beanie with a thin
  ring of cap-border verts; strumming hand reads as a fist; fingers fused block; Charlie det pts 94 on thighs after rebuild (<=12.5 cm, looks ok).
