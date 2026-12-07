# Max ear-junction glitch catalogue (COLLAB ears agent, base aw4w)

## RESUME (update every step)
- Best candidate tag: xm03 (unjudged; scoring running) = 'cd work/max_r1; .venv/bin/python tmp/collab_ear/captail.py aw4w xm03 r0=.075 r1=.095 ring=2 a2=.4 z0=-.025 z1=-.005'
  (cap boundary alpha feather near the ears, front/top only). xm01/xm02 = earlier tries (xm02 had no back gate: bigger skin band in back views).
- Baseline orbit DONE: r_aw4w/ (179 x 1280 png), crops c_aw4w/{wh,cr}. Sheets s_L_p0.jpg, s_R_p0.jpg.
- Tools (all in this folder): shots.py (orbit batches sh_orbit/b*.json), render_all.sh GLB SHOTDIR OUT LOOK godot/render.sh,
  crops.py RENDERDIR OUT, sheet.py, probe.py TAG OUT names lookx=.. glb=.., pair.py OUT A B names.., earlib.py.
  Renders ONLY via isolated godot copy ./godot (copied from live 2026-12-07 00:2x) + tools/collab/gpu_yield.sh.
- Half-done: scoring xm03 (score15.py -> metric/out/xm03; log score_xm03.log). Then whole-head + crop judges vs aw4w.
- Next steps: A4 lobe stripe (Body paint), A2 speck (texel ~1080,1060?), A5 back-view dark line; then judge.
- Debug tools: uvcode.py + uv/ (decoded texel maps uv/uv_NAME.npz for 12 p0 views), uvgrid.py, hairov.py (hair class boundaries),
  dbgglb.py (nocap/nomass), captail.py (the fix).

Method: shots.py aw4w sh_orbit (yaw 0,10,20..120 step 5,130..160 x pitch -15/0/+15, both ears, + smile/sing at 30-90),
1280 renders; crops.py -> 640 whole head (wh/) + 2x ear-root crops (cr/, 384 px native around ear centre).

Status: OPEN / FIXING / FIXED(tag) / WONTFIX(reason) / NOTMINE(owner)

## Known before this round
- K1 ghost drawn concha in front of both ear roots at 40-75 deg (r10b: wiping costs cells; drawing content) - OPEN.
  Seen: L040-L075, R040-R080; includes a hard vertical tone edge on the cheek in front of the R ear (R055 zoom).
- K2 skin band between ear and hair - OPEN. At 85-110 partly stair-stepped hair mass edges (hair2 inner mass quad grid).
- K3 pale ears: ear pale pink vs surrounding orange skin, strongest R040-R080 - OPEN.

## Found in the orbit (aw4w)
- A1 R ear, yaw R030-R080 all pitches: pale flat rectangle at the ear-top front (hard horizontal top edge + vertical
  right edge) between ear top and hair. NOT the profile card (kind_hide=2 probe pr_nocard keeps it). Likely a Body paint box
  edge. Most visible junction glitch on R. L side smaller (L055-L070).
  CAUSE: scalp CAP (JadeHair cls 2, UV.x 2000+, glTF UV.y = 1-alpha^(1/1.6)) has a stair-stepped hole cut round the ear
  (gen.py earcap); boundary verts above/in front of the ear are OPAQUE -> hard dark wedge with a right-angle notch.
  Proven by dbg nocap render (gone) / nomass (stays). - FIXING (xm03: boundary + ring-2 alpha feather, gated to front/top)
- A2 tiny dark tick/speck at the R ear top root (R040-R080). - OPEN
- A3 profile-card hand-over pop 75->80 deg both ears: mesh ear (pale, 3/4 shading) swaps to drawn profile-card ear
  (different shape/tone). Card fade side_lo/hi .80/.93. - OPEN (shader territory, isolated copy only)
- A4 R ear 80-110: pale vertical stripe below the lobe on the neck/jaw behind the ear, hard stepped edges (r10b
  'pale stripe remnant under R lobe'). Present with cards hidden -> Body paint/geometry. L side fainter. - OPEN
- A5 back views 115-160 both sides: dark line from lobe down the neck + dark smudge behind ear at scalp. - OPEN
- A6 two floating skin-coloured specks in the background at yaw +-10 (p0, p-15 only), ~1 m from head (moves 660 px
  with pitch). Not ear geometry; likely an eye/lash card (Astra region). - NOTMINE (report to coordinator)
- A7 stair-stepped rectangular hair-edge notch above the R ear front at R085-R105. - OPEN
