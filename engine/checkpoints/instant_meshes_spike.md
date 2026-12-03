# Instant Meshes / QuadriFlow spike (2026-12-03)

Binary: ~/opt/instant-meshes/"Instant Meshes" (official prebuilt Linux zip from the wjakob README, S3 link; zip kept in ~/opt/dl/instant-meshes/). Runs headless: DISPLAY unset, batch mode works.
Work dir: bakeoff/remesh_spike/ (gitignored). Scripts: extract.py (head crop), qf.py (QuadriFlow), metrics.py, sheet.py. Results: metrics.md, im_log.txt, bl_log.txt, contact_sheet.png.

Input: crop of jade_down.glb body mesh: Head-weighted, no Spring_* weight, z 1.325-1.47, |x|<0.062, front half. 2125 tris, OPEN, fused hair shards at brows/eyes, lower face/mouth sparsely covered. The glb head is a ~4k-tri soup (not a clean skin mesh), so this is a worst-case input.

Findings
- Instant Meshes -f counts are x4 in pure-quad mode (-f 1500 gives ~6000 quads). -f 750/1500/2500 -> 3k/6k/10k quads. -D gives ~requested count, ~90% quads + tris/ngons.
- Time: 0.1-0.4 s wall. -d costs nothing; non-d and -d differ slightly (counts, not quality). -b (boundary align) is better than none (nob: higher dist error 0.27 vs 0.15 mm mean, but fewer poles). -c 30 crease: no visible gain here. -r 2: more poles, worse.
- Hugging: mean 0.10-0.25 mm, p99 1.3-2.6 mm, Hausdorff 3.4-7.6 mm (the Hausdorff is at ragged boundary/hair shards). 10k quads best (3.8 mm).
- Edge flow: uniform grid, follows the nose well, eyes only partly ringed (no clean concentric loops around eye openings, spirals/poles scattered), mouth area had little input geometry. Poles ~6% of verts, 74-129 in eye zones. Not loop-based facial flow.
- QuadriFlow (bpy.ops.object.quadriflow_remesh): cancels on open meshes AND on direct voxel-remesh output ("needs to be manifold and consistent normals") even when bmesh reports manifold; works after Voxel -> Decimate(collapse 0.12). Needs thickened (solidify 3 mm) shell, so result has a back shell (distances 16-20 mm Hausdorff are from that). Smoother, more even flow than IM, but eyes smoothed over (voxel 1.2 mm loses lids), mean err ~1 mm.
- QuadWild-BiMDF: official prebuilt linux-binaries.zip (v0.0.2) downloaded to ~/opt/dl/quadwild/ but NOT run: the permission classifier blocked executing the downloaded binary; needs Jade's go-ahead.
- Quad Remesher: out (EULA bans scripted/headless).
