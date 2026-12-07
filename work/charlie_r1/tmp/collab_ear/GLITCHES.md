# Charlie ear-junction glitch catalogue (COLLAB ears, pin p19e3)

Started 2026-12-07 00:20. Jade's direction: check both ears from every angle, look for glitches where the ear joins the face/hair/neck; fix cheap visible ones first. No interior remodel.

Renders: `tmp/collab_ear/orb_p19e3/` (196 shots; `orbit.py`: o_ = whole head 640, e_ = ear root 768 at ortho .13; R = Charlie's right ear = negative yaw; yaw 10-110 step 10 x pitch -15/0/+15, 5-deg steps at pitch 0, 130/150, smile+sing at 45/75). Sheets: `tmp/collab_ear/sh_p19e3/` (`sheets.py`).

Mesh audit (`topo.py`): pinna primitive JadeSkinPaint_Pinna is welded to the head skin on both sides (R 34 / L 70 boundary verts, all coincident, normals identical across the join, no internal normal splits). So junction glitches are texture tone / shading / hair-cap overlap / silhouette, not open mesh seams.

## Catalogue
(status: OPEN / FIXED in <tag> / NOTED for hair owner / WONTFIX)

Diagnosis tools (all in this folder): `idmap.py` (render | primitive id | raw albedo | profile gain for one shot), `atlas.py` (h02 + overlay atlas crops at each ear root), `posmap.py` (per-texel model xyz around the ear root; dg/pos_R.jpg, dg/pos_L.jpg show 10 mm dy/dz contours from the lobe join + freckle mask in red), overlay edges on renders: dg/*_ovl.jpg.

| id | side | where | yaw range | what | cause (diagnosed) | status |
|---|---|---|---|---|---|---|
| R1 | R | neck right under the lobe | 25-110 | rectangular darker block with straight vertical/horizontal edges + vertical streaks, pale wedge at the lobe point | h02 head texture (old necksmooth patch edges), dy 0..-48 mm, dz -28..+12 mm from the lobe join | FIXED in xc09 (S1) |
| R2 | R | lobe-cheek join | 20-110 | pale step at the lobe join; dark step along the upper back join | albedo step across the welded join: skin 220,151,106 vs pinna 185,116,74 at the lobe; skin 113,60,32 vs pinna 176,111,72 upper back (mean abs step 20/15/14 RGB) | PARTLY FIXED in xc09 (S2 on small steps; faint pale wedge at the lobe base remains) |
| R3 | R | whole pinna vs cheek | 80-110 | ear paler/yellower than the cheek in profile | profile vertex gain blob (TEXCOORD_1/2, up to 1.45) on the pinna | WONTFIX for now: ear/cheek tone difference is steady across yaws (no pop); a lit protruding ear reads lighter |
| R4 | R | lobe bottom edge | 40-110 | lobe ends in a dead-straight horizontal cut with a sharp front corner | flat-sheet flap geometry | OPEN (shape; only a small corner rounding would be in scope) |
| R5 | R | behind the ear | 100-150 | dark comb-like streaks behind the helix | hair card tips poking through the skin behind the ear | NOTED for hair owner (hair) |
| R6 | R | temple hairline in front of the ear | 10-50 | pale pink strip along the sideburn edge | scalp/hairline skin tone under the sideburn cards | NOTED for hair owner (Astra fringe/sideburn region) |
| R7 | R | ear top under hair | 60-100 | straight polygonal hair edges across the helix top | hair cards | NOTED for hair owner |
| L1 | L | neck under the lobe | 40-110 | brown mottled blotch | hair painted on skin in h02 (drawing projection), dy -5..-35 mm | FIXED in xc09 (S1, kept as a soft shadow: full removal costs q34_l +.006) |
| L2 | L | lobe-jaw join | 40-110 | pale notch + crease lines at the lobe base | albedo step across the join: skin ~200,136,98 vs pinna ~115,61,37 (mean abs 34/31/25), plus a hard diagonal edge in h02 through the join | MOSTLY FIXED in xc09 (S1+S2; 2x judges still split on L 3/4 views) |
| L3 | L | cheek at lobe height | 66-119 (overlay gate) | hard horizontal tone line running forward from the lobe; rectangular tone edge | profile-only skin overlay (JadeSkinPaint_Ovl): hard alpha edges + a 4 mm alpha-0 slot between two overlay pieces | FIXED in xc09 (S3; a soft tone change remains where the overlay ends) |
| L4 | L | cheek in front of the ear | 70-110 | 2-3 tiny dark ticks | separate geometry (not in h02 or overlay: texels there are light) = stray hair/curl-tip strands | NOTED for hair owner (Astra fringe region) |
| L5 | L | ear top | 40-70 | stepped hair polygon edge + tiny pale notch at the helix top | hair cards | NOTED for hair owner |
| L6 | L | behind the ear | 100-130 | orange skin spots between hair locks | gaps in back hair | NOTED for hair owner |
| X1 | both | cheek, profile gate | 66-80 | faint dotted line on the cheek below the eye | not ear (overlay / eye envelope edge) | NOTED for coordinator |

Mesh joins themselves are clean (welded, equal normals); no z-fighting found; no shading pops between neighbouring yaws except the overlay gate switching on at 66 deg (L3).

## Candidate log
| tag | recipe (xc_apply.py keys) | cells | LPIPS notes vs p19e3 | verdict |
|---|---|---|---|---|
| xc02 | all steps, first S2 (pull to pinna) | 38/39 | q34_l .0573->.0634, q34_r +.0020, prof_l +.0021, prof_r -.0020 | rejected: S2 smeared the L ear front dark |
| xc03 | all steps, S2 = mean target, big steps left | 38/39 | q34_l .0634 | rejected (S1 is the cost) |
| xc04 | s2=0 s3=0 (S1 heal only, outlier-rejecting) | 38/39 | q34_l +.0062, q34_r +.0020, prof_l +.0027, prof_r -.0020 | S1 as built removes the brown strip on the neck edge under the L lobe, which stands in for the drawn hair shadow at yaw 25 |
| xc05 | s1=0 s3=0 (S2 only) | 39/39 | all within -.0003..0 | free |
| xc06 | s1=0 s2=0 (S3 only) | 39/39 | prof_r -.0004, rest equal | free |
| xc07 | thr=999 sig=45 (plain blur heal, no outlier rejection) + S2 + S3 | 38/39 | q34_l .0607 | rejected |
| xc08 | thr=999 sig=22 + S2 + S3 | 39/39 | q34_l +.0012, prof_l +.0016, q34_smile +.0009, prof_r -.0008 | ok, superseded |
| **xc09** | `thr=999 sig_R=45 sig_L=22` (+ rad=45 default) + S2 + S3 | **39/39** | front .0412->.0414, q34_l .0573->.0585, q34_r .0490->.0498, prof_l .0637->.0653, prof_r .0773->.0750, q34_high +.0003, q34_low -.0002, smile/sing/blink within +.0001, q34_smile +.0009, q34_sing +.0002; max rise +.0016 | CANDIDATE handed back. Judges: whole head 39-1-5 (p1 39/6, p2 44/1), 2x 27-0-19 (p1 33/11/2, p2 40/5/1) |

## RESUME (updated 2026-12-07 00:45) - round finished
- Handed back: **xc09** (recipe `xc_apply.py build/p19e3.glb tmp/collab_ear/xc09.glb thr=999 sig_R=45 sig_L=22`, pin look). 39/39, max LPIPS rise +.0016. Whole head 39-1-5, 2x 27-0-19. NOT delivered; pin stays p19e3. HANDOFF line is in engine/checkpoints/charlie_char_r1.md.
- Kept: xc09 in build/ + metric/out/, orb_p19e3, orb_xc09, pk_wh9, pk_2x9, judge prompts/answers. xc02-xc08 deleted.
- If the pin changes (e.g. Astra's fringe candidate is delivered): re-run xc_apply.py on the new pin glb, then score.sh + rend.sh + mkpack.py as above.
- Open for a next round: R4 lobe corner (geometry), faint pale wedge at the R lobe base, soft overlay end on the L cheek, the only whole-head pin win o_L020_pp0, hair items R5-R7 / L4-L6 (hair owner), X1.
