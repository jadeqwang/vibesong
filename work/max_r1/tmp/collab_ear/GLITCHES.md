# Max ear-junction glitch catalogue (COLLAB ears agent, base aw4w)

## RESUME (update every step)
- ROUND 3 (A4 tongue only, on xm09): tonguefade.py xm09 xm10 k=1 / xm11 k=.6 (card skin tongue alpha fade by luminance, lobe kept).
  pr_xm10 (k=1): pale strip behind/under both lobes gone, lobe outline kept; k=.6 partial (xm11 deleted). xm10: 39/39, LPIPS profile_l .0825->.0793, profile_r .0753->.0702 (vs xm09 .0814/.0743), rest =; recipe bit-exact.
  JUDGED xm10 vs xm09: whole head (jd/wh10, 24 balanced) first pair 5-4-15 (judges left-biased 17/7, 18/6), fresh re-judge pair 11-0-13;
  crops (jd/cr10, 30 balanced) 22-4-4. xm10 = ROUND 3 WINNER, hand back. A4 status: FIXED (tongue faded; residual: thin seam under lobe in
  a few crops, R090/R095/L105). NEXT if more rounds: A6/A10 coordinator; A8 lock ends; K1 concha. Older plan text below kept for history: balanced wh + cr packs vs aw4w (and vs xm09). If no win: xm09 is FINAL.
- ROUND 2 (coordinator 2026-12-07): on xm06 do (1) stop cap fade before the L130 back block, (2) A9 card skin tone -> 3D skin,
  (3) A3 card pop 74/106 (isolated godot only, shader change = patch), (4) flat-grey probe A5. Whole-head pack: largest-change views,
  pin-left exactly half. Tags xm07+.
- (1) DONE-ish: xm07 = captail z0=-.005 z1=.010 (front-only gate) -> rootfix -> cardtail (recipe.sh to update). Visual: L130 back block
  gone, front rectangles still gone. Unscored/unjudged yet.
- (3) shader patch ear_fade.patch applied ONLY to tmp/collab_ear/godot/shaders/paint_lash.gdshader (orig paint_lash_orig.gdshader):
  uniforms ear_lo/ear_hi (<0 = off) give the profile EAR card (kind 1, atlas x>11000) its own fade; set per look
  "JadeLashPaintB": {"ear_lo":.94,"ear_hi":.97}. Running: neutrality check (pr_neutral vs r_aw4w), pop strips sh_pop (66-84, 98-114 step 2)
  pop_xm07 vs pop_xm07e.
- (3) RESULT: patch is neutral (aw4w re-render maxdiff <=1 on 5 views). Actual base switch is at ~80-82 deg (card normals not exactly
  +-x). Crossfade ear_lo .94/.97 spreads it to 78-82 but frame 80 shows a DOUBLE EAR (card + mesh ghost) -> rejected: a dissolve turns a
  pop into a visible still glitch. Not pursued further (would need mesh ear and card to agree in shape).
- (4) RESULT: flat-grey Body probe (pr_grey, glb/code_bcw_aw4w.glb) at 120-150: shelf, diagonal line and dark smudge all GONE -> A5 is
  Body PAINT. Fix xm09 = xm07 + backfix.py (hand ellipses in R120/L120 crops -> texels via uv maps, frozen data/backmask.npz (binary,
  not committed; backfix.py rebuilds it if missing), smooth reference). pr_xm09: R120 smudge/shelf/line gone, L120 smudge reduced. Scoring + full orbit r_xm09 running.
- mkpack.py now puts the pin on the left in exactly half the pairs.
- xm09: 39/39, LPIPS = xm06 (q34_r .0565=, profile_l .0814, profile_r .0743; max rise 0). Recipe: recipe.sh (xm07 chain + backfix).
  Judging: jd/wh09 (24 whole-head views with largest change, 12 pin-left) + jd/cr09 (30 stratified crops: front-top, back, card, expr).
- (2) A9 NOT attempted: the darker band is 3D skin behind the helix where the drawings put hair (K2); lightening it to match the card
  would make the band read more, darkening the card ear = 'pale ears' direction (r17 tried ear shading, lost 0-2-21). Needs hair geometry.
- (2) A9 measured on R090: 3D skin behind the helix is 7-10% darker than the card rim; tongue region matches (ratio ~1); in front 3D is
  6% lighter. Low value; try after (3).
- Best candidate tag: xm09 (JUDGED vs aw4w: whole head 11-2-11, 2x crops 19-0-11). Previous: xm06 (2-1-27 / 21-1-8) = aw4w -> captail -> rootfix -> cardtail; full recipe in recipe.sh. Earlier: xm03 = 'cd work/max_r1; .venv/bin/python tmp/collab_ear/captail.py aw4w xm03 r0=.075 r1=.095 ring=2 a2=.4 z0=-.025 z1=-.005'
  (cap boundary alpha feather near the ears, front/top only). xm01/xm02 = earlier tries (xm02 had no back gate: bigger skin band in back views).
- Baseline orbit DONE: r_aw4w/ (179 x 1280 png), crops c_aw4w/{wh,cr}. Sheets s_L_p0.jpg, s_R_p0.jpg.
- Tools (all in this folder): shots.py (orbit batches sh_orbit/b*.json), render_all.sh GLB SHOTDIR OUT LOOK godot/render.sh,
  crops.py RENDERDIR OUT, sheet.py, probe.py TAG OUT names lookx=.. glb=.., pair.py OUT A B names.., earlib.py.
  Renders ONLY via isolated godot copy ./godot (copied from live 2026-12-07 00:2x) + tools/collab/gpu_yield.sh.
- xm03 scored: 39/39, LPIPS identical to aw4w on all 13 views (lpcmp.py aw4w xm03).
- xm05 = xm03 + 'rootfix.py xm03 xm05' (ear-top root texel clean: A2 tick/blot + L pale strip). Scoring running (score_xm05.log).
- xm04 = aw4w + cardtail.py (profile ear-card tongue back-edge alpha blur, sig 14): effect subtle, not yet in chain.
- xm05 scored: 39/39, LPIPS max rise 0 (q34_r .0565->.0564).
- xm06 = xm05 + 'cardtail.py xm05 xm06': 39/39; LPIPS q34_r .0565->.0564, profile_l .0825->.0814, profile_r .0753->.0743, rest =.
  Full orbit r_xm06 done. Packs jd/wh06 (30 whole-head 640, seed 11) + jd/cr06 (30 2x crops, seed 12), keys jd/*_key.json.
  Judges (4 fresh agents) writing jd/ans_{wh06,cr06}_{p1,p2}.jsonl; score: score.py jd/wh06_key.json jd/ans_wh06_p1.jsonl jd/ans_wh06_p2.jsonl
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
- A2 tiny dark tick/speck at the R ear top root (R040-R080) = Body image 0 dark stroke/blot texels ~(1075,985) and (1075-1120,1065-1090)
  (probe glb/dbg_tick.glb magenta/green). L mirror box holds a pale strip (small pale rectangle at L ear top L055-L070). - FIXING (xm05 rootfix)
- A3 profile-card hand-over pop 75->80 deg both ears: mesh ear (pale, 3/4 shading) swaps to drawn profile-card ear
  (different shape/tone). Card fade side_lo/hi .80/.93. - OPEN (shader territory, isolated copy only)
- A4 [FIXED xm10 tonguefade] ears 85-110: pale vertical stripe behind/below the lobe with a straight vertical + horizontal edge = the profile ear CARD's
  skin tongue under the lobe (image 17 'lash_gated', hard alpha edge; card skin lighter than 3D skin). Plus a separate faint diagonal
  pale scratch below the lobe (Body paint, present with cards hidden). - FIXING (xm04 cardtail: subtle)
- A5 back views 115-160 both sides: pale shelf + faint diagonal pale line under the lobe, dark smudge behind ear at scalp.
  NOT cards (kind-1 hide changes only the far brow), shelf texels (tx 800-850, ty 1050-1135) are smooth in the atlas -> likely
  geometry/shading at the lobe-neck fold. Needs a flat-grey render to confirm. - OPEN (not cheap)
- A10 far-side profile BROW card (JadeLashPaintAr7pbrowprofile_r, aw_role 5, fade smoothstep(60,80) with no upper limit) shows at the
  face silhouette from behind (R120). - NOTMINE (eye/brow = Astra items; report)
- A6 two floating skin-coloured specks in the background at yaw +-10 (p0, p-15 only), ~1 m from head (moves 660 px
  with pitch). Not ear geometry; likely an eye/lash card (Astra region). - NOTMINE (report to coordinator)
- A7 stair-stepped rectangular hair-edge notch above the R ear front at R085-R105. - partly cap (xm03 softens).
- A8 blocky black stair-step lock ends behind the ear at 85-105 (both sides): LOCK geometry (class 3; gone only in nohair probe;
  no cut locks by t). Not cheap. - OPEN
- A9 skin band behind the ear at 85-110 = 3D skin (darker orange) between the card's lighter skin and the hair: tone mismatch at the
  card boundary. - OPEN

## Judges xm06 vs aw4w (fresh agents, p1/p2 different judges, both orders must agree)
- Whole head 640 (jd/wh06, 30 views with the largest diffs, 338-465 px changed): cand 2, base 1 (L085_p+00), split 27.
  Both judges side-biased (picked side 1 24/30 and 26/30): the changes are below whole-head visibility. No loss.
- 2x ear-root crops (jd/cr06, 30): cand 21, base 1, split 8. Side counts p1 18/12, p2 15/11/4T (unbiased).
  Only base win L130_p-15: lighter angular skin block above the ear top behind the ear (cap feather at the back gate edge) -> next fix.
## Remaining (not fixed)
K1 ghost concha 40-75 (cell cost, r10b), K2/A9 skin band behind ear (card vs 3D skin tone), K3 pale ears, A3 card hand-over pop 74/106,
A5 lobe-neck shelf/line at 115-160 (geometry?), A8 blocky lock ends behind ear 85-105, A6/A10 NOTMINE (floating specks at +-10, far brow card from behind).

## Judges xm09 vs aw4w (round 2; fresh agents, p1/p2 different judges, pin left in exactly half)
- Whole head 640 (jd/wh09: 24 views with the largest change, mostly 85-120 deg + expr at 90): cand 11, base 2, split 11.
  Side counts p1 17/7 (the candidate sat on side 2 in 12 of 24), p2 12/12: usable. Base wins R100_p+00, R105_p-15: both judges call out a
  pale vertical skin strip with a hard edge behind/below the R lobe = the profile ear card's skin tongue (A4), still there in xm09.
- 2x crops (jd/cr09: 30 stratified views, front-top / back / card / expr): cand 19, base 0, split 11.
- NEXT: A4 remainder: retone or fade the card tongue (image 17, R card local x~120-300, y~560-760) toward the 3D skin; then A9/K2 via hair.
