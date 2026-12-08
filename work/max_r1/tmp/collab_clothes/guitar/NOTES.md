# xmg guitar notes (checkpoint)
- Base build now build/xmc70.glb (coordinator, after limit reset). Same skeleton as xmc68.
- Fold cause (task 5): rom_guitar 110 folded tris = ALL already folded at rest (head-mesh chin/lip concavities, 100% Head-weighted, rest y 1.385-1.419).
  Head pitch 15 deg moves them below y=1.40 into xmn_folds' fixed box. New folds created by the pose = 0. Not Fable's strip weights; not a deformation.
  Fix = audit: count only tris not folded at rest (or box in head-rest space). guitar/xmg_foldcause.py.
- Asset: xmg_guitar.py (S=0.990/67.06 m/unit, strings thinned to 10-46 gauges, box UVs, tex/ tinted Poly Haven CC0: ash_veneer, white_maple_veneer, rosewood_veneer_02, brown_leather).
- Pose: xmg_solve.py PLACE OUT (two-stage + collision continuation), xmg_diag.py POSE [sheet]. place2.json / pose3.json = current best (pad err < 3 mm).
- DONE 2026-12-07: build/xmg1.glb (xmc70 + guitar/strap on Spine2), audit/xmg_body_guitar.json + audit/xmg_contact.json rendered (audit/out/xmg1/), sheets xmg1_body_sheet.jpg / xmg1_contact_sheet.jpg,
  physics phys/xmg1_phys_summary.json, credits added to docs/credits_models.md.
