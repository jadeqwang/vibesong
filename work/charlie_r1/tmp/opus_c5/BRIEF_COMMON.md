# Opus C5 — common brief for Charlie sub-agents (coordinator: Opus C5 main thread)

Project root: /home/jade/Documents/vibesong. Charlie work: work/charlie_r1. Goal (Jade): Charlie "as close to the
turnaround drawing as we possibly can". Starting build **ac4z** (Astra round c4):
- GLB: work/charlie_r1/tmp/astra_c4/build/ac4z.glb ; poses+cameras: tmp/astra_c4/build/ac4z_body4.json (+ ac4z_views.json)
- body-only rollback ac4y.glb; bare ROM body ac4y_bare.glb
- Reports to read first: work/charlie_r1/ASTRA_C4_REPORT.md, work/charlie_r1/OPUS_C3_REPORT.md, tmp/astra_c4/LOG.md (tail)
- Drawing: assets/concepts/charlie_turn_r1/body_turn.png (1536x1024, four panels; crops in tmp/astra_c4/ac_measure.py `cam[i]['crop']`,
  i = 0 front, 1 three-quarter, 2 profile (faces left), 3 back). Segmentation masks via ac_measure.masks(i, idDir).
- Renders of ac4z: tmp/astra_c4/r_ac4z/xcc_body_p{0..3}.png (+ id_ maps, bootclose_*).

## Tooling to reuse (read, do not edit in place)
- tmp/astra_c4: setup.sh, env.sh, rend_oc.sh, scripts/turn_render.sh, gates.sh, score.sh, ac_pix.py, release.sh, build_body.sh,
  torso/measure.py, shoes/ (refine.py, measurements.json, ac4v trial), scripts/pack.py + blind_* folders (packet format),
  scripts/turn_face.py, scripts/rear_curls.py, scripts/transfer_hair.py, scripts/verify_head_material.py.
- tmp/opus_c3: rend_oc.sh, scripts/oc_cap2.py (rear cap droop + hair tuck — closest prior art for head work), oc_headmeas.py
  (cap/hair classifier), oc_faceproof.py, oc_eval.py, oc_blind.py, oc_sheet.py, oc_final.sh.
- Those scripts write into their own folder (r_TAG, build/, metric/out). **You may only write inside your own sub-folder**, so
  copy/symlink what you need into it (the way astra_c4/setup.sh populated astra_c4 from opus_c3), and adapt paths. Comparisons
  are now against **ac4z** (not oc02): link ac4z's portrait renders / r_ac4z / r_ac4zid as the baseline.

## House rules (shared machine; mandatory)
- Several agents run concurrently (Astra via Codex, other Claudes). One writer per region: write only in your sub-folder.
  Never kill or touch other agents' processes or tmux sessions.
- Every GPU job (Godot, Blender, torch) goes through tools/collab/gpu_yield.sh. Every project.godot you create/copy has
  window/size/no_focus=true. Keep RAM < ~8 GB. export TMPDIR=<your sub-folder>/tmp. Never `pgrep -f` wait on patterns from your own
  command line; wait on PIDs.
- Never send real photos (inputs/rna_band*.png or any photo) to any model. Drawings are fine.
- Canon: memory files /home/jade/.claude/projects/-home-jade-Documents-vibesong/memory/charlie-freckles.md,
  hair-is-hair-skin-is-skin.md (never paint hair on skin or skin on hair).
- Skills worth skimming: ~/.claude/skills/character-face-match/SKILL.md (Charlie status + method).
- Do not commit; the coordinator commits. Checkpoint to LOG.md in your sub-folder after every major step.

## Gates for any build you hand back
- Canonical head scorer 39/39 unmasked + 39/39 garment-masked (score.sh path in astra_c4; uses gate_cache if rasters identical).
- Body tags: 0 px changed above the collar vs ac4z in all 13 portraits (ac_pix.py style).
- Head tags: report exactly which pixels changed above the collar; 0 changed pixels inside the protected face mask
  (eyes, brows, nose, mouth, skin incl. ears/neck, freckles) — oc_faceproof.py / turn_face.py style — in the 13 portraits,
  the neutral blink, and the four turnaround views.
- ROM: visible proxy pixels must stay 0 in all eight motion poses (astra_c4 ac1_romcheck / ac4y_rom_visible.json method) for body tags.

## Deliverable to the coordinator
Per candidate tag: GLB path, pose json, four turnaround renders (xcc_body_p0..3.png, same cameras/framing as ac4z), any close-up
crops you think a judge needs, a measurement table (drawing / ac4z / new), gate results. Do NOT run blind judges yourself —
the coordinator runs fresh side-swapped blind readers. Hand back at most 2–3 candidates per gap, best first, and say plainly if
nothing beat ac4z by measurement. Final message: short, numbers + paths only.
