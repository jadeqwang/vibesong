# Real collar (xmc_collar_real) notes
- 2026-12-08 start. Inputs: garm/xmc_suit_cuff_xmc98.npz (shirt lab 0, collarF 504 faces, collar verts 2499.. not sewn: row0 interpolated near neckline).
- Neckline = shirt non-collar boundary loop: verts 1193 (x .02,y -.044,z 1.304) .. back (z ~1.35) .. 1194 (x -.018). Front opening below goes to z 1.237 (1321/1322). Slight L/R asym (~2 mm).
- Library check: MPFB male_casualsuit01/03 collars (CC0) are single-surface low-res bands (UV island 0 of cs01: 260 faces) that read as a sloped stand in geometry (preview tmp_collar/cs01_view.png). No band/roll/leaf structure -> transfer would give the same stand read. => Method B (pattern band + leaf, Blender cloth settle).
- Python: use work/max_r1/.venv/bin/python (has cv2, trimesh, rtree).
- UV: top-right of the 2048 suit texture x 1688-2040, y 12-~390 is free (tmp_collar/uvmask.png) -> collar patch goes there.
- Plan (method B): symmetrised neckline -> band (pinned, built around neck w/ body gap) -> fold -> leaf drafted flat as an annular
  sector with point (rest shape = Basis shape key), placed folded down/out (shape key), Blender cloth settle (roll row pinned,
  collisions body/shirt/band), then symmetrise + clearance push + UVs.
- 2026-12-08 mid: Blender 4.5 cloth ignores rest_shape_key (tested tmp scratch rk.py/rk2.py: stretched key never relaxes). Dropped flat-rest idea.
  Gravity-only sim from a cone placement crumples at mm scale. Normal-signed distances unreliable (Body has inward flaps round neck;
  shirt open/layered) -> clearance = radial ray test from neck axis + up/out ray "under shirt" test + unsigned distances.
- Placement = per-column march (stiff leaf from roll at drape_deg, smallest angle clearing support each step). t13 (frames=1, no sim)
  reads as a real point collar in Cycles CPU preview: tmp_collar/keep_t13_drape_nosim.png (tools: tmp_collar/bl_view.py, mont.py).
- Next: Blender settle at x10 scale (rest = draped), check it doesn't crumple.
- 2026-12-08 DONE. garm/xmc_collar_real.py -> garm/xmc_suit_cuff_xmcR1.npz (md5 0cfad2d4...). Deterministic between runs.
  Method B: band + leaf pattern (point_len/point_spread/point_c0/leaf_w), sewn (overlap row on shirt), folded at roll line,
  drape-march, Blender cloth settle (x10 scale, roll pinned, shirt+band collisions, bend 20, 30 frames), symmetrise, Taubin, clearance.
  Info: min body 4.18 mm; overlap row 1.95-5.6 mm off shirt; seam row on the neckline (0.28 mm); band above seam >= 4.8 mm off shirt;
  leaf >= 3.4 mm off shirt, 0 leaf points failing clearance; symmetric exactly; collarUV (1688,12,1550,325,170).
  Previews: preview_closeup_old98_vs_R1.png, preview_bodysize_old98_vs_R1.png, collar_view_old98_vs_R1.png, preview_point_options.png
- 2026-12-08 integration (coordinator: integrate R1). xmc99 = R1 retex (xmc98 chain env; MaxShirt material already doubleSided).
  Full audit xmc99: 39/39 unmasked + masked, head proof 0 above collar, max_px_gt8 9.
  Godot: R1 collar barely reads - stripes camouflage the leaf, xmc_tex collar_edge shaded only the max-v row (= point tips)
  because v = 3D distance per column. New xmc_tex collar_edge_mask=1: shade by distance to the collar UV island boundary
  (back centre mirrored so it isn't an edge). Points short vs drawing (tip drop / V depth: drawing .38, R1 .2); point_len .085
  (xmc100) barely changed; point_len .10 spread .035 (R3/xmc101) ~.42. Back-corner flick = overlap row kinked 6-7 mm at the
  shoulder seam (closest-point lay-on) -> new row0_smooth / row0_spread (R6: 4.5 mm left, the shirt neckline itself has a
  5.8 mm corner there; the seam row must stay on it).
  xmc105 = R6 (point_len .10 spread .035 row0_smooth 6 row0_spread 40) + TEX collar_edge_mm=3 k=.45 collar_edge_mask=1.
- 2026-12-08 round xmc106+ (coordinator: back leaf over band all round, narrow classic points, clean stripes, collar stripe direction).
  Backups of the xmc105 scripts: tmp_collar/xmc_collar_real_xmc105.py, tmp_collar/xmc_tex_xmc105.py.
  New collar params: side_w (narrower leaf where the point starts), ramp_lin=1 (straight outer edge), roll_drop (leaf root lower at
  the back -> band strip above leaf), min_deg (leaf angle floor round the back = flare). npz now stores collar_grid [base,nR,K,leaf_root_row].
  R7 = xmc98 + point_len .10 row0_smooth 6 row0_spread 40 band_h .024 leaf_w .045 side_w .032 point_c0 .70 ramp_lin 1 point_spread .015
  roll_drop .003 min_deg 15 (tip x .058 vs R6 .075). Preview tmp_collar/cmp_R6_R7.png.
