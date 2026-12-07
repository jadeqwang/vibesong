# Charlie ear-junction glitch catalogue (COLLAB ears, pin p19e3)

Started 2026-12-07 00:20. Jade's direction: check both ears from every angle, look for glitches where the ear joins the face/hair/neck; fix cheap visible ones first. No interior remodel.

Renders: `tmp/collab_ear/orb_p19e3/` (196 shots; `orbit.py`: o_ = whole head 640, e_ = ear root 768 at ortho .13; R = Charlie's right ear = negative yaw; yaw 10-110 step 10 x pitch -15/0/+15, 5-deg steps at pitch 0, 130/150, smile+sing at 45/75). Sheets: `tmp/collab_ear/sh_p19e3/` (`sheets.py`).

Mesh audit (`topo.py`): pinna primitive JadeSkinPaint_Pinna is welded to the head skin on both sides (R 34 / L 70 boundary verts, all coincident, normals identical across the join, no internal normal splits). So junction glitches are texture tone / shading / hair-cap overlap / silhouette, not open mesh seams.

## Catalogue
(status: OPEN / FIXED in <tag> / NOTED for hair owner / WONTFIX)

Diagnosis tools (all in this folder): `idmap.py` (render | primitive id | raw albedo | profile gain for one shot), `atlas.py` (h02 + overlay atlas crops at each ear root), `posmap.py` (per-texel model xyz around the ear root; dg/pos_R.jpg, dg/pos_L.jpg show 10 mm dy/dz contours from the lobe join + freckle mask in red), overlay edges on renders: dg/*_ovl.jpg.

| id | side | where | yaw range | what | cause (diagnosed) | status |
|---|---|---|---|---|---|---|
| R1 | R | neck right under the lobe | 25-110 | rectangular darker block with straight vertical/horizontal edges + vertical streaks, pale wedge at the lobe point | h02 head texture (old necksmooth patch edges), dy 0..-48 mm, dz -28..+12 mm from the lobe join | OPEN, fix planned (S1 heal) |
| R2 | R | lobe-cheek join | 20-110 | pale step at the lobe join; dark step along the upper back join | albedo step across the welded join: skin 220,151,106 vs pinna 185,116,74 at the lobe; skin 113,60,32 vs pinna 176,111,72 upper back (mean abs step 20/15/14 RGB) | OPEN, fix planned (S2 join tone blend) |
| R3 | R | whole pinna vs cheek | 80-110 | ear paler/yellower than the cheek in profile | profile vertex gain blob (TEXCOORD_1/2, up to 1.45) on the pinna | OPEN, not yet tried (changes profile_r score) |
| R4 | R | lobe bottom edge | 40-110 | lobe ends in a dead-straight horizontal cut with a sharp front corner | flat-sheet flap geometry | OPEN (shape; only a small corner rounding would be in scope) |
| R5 | R | behind the ear | 100-150 | dark comb-like streaks behind the helix | hair card tips poking through the skin behind the ear | NOTED for hair owner (hair) |
| R6 | R | temple hairline in front of the ear | 10-50 | pale pink strip along the sideburn edge | scalp/hairline skin tone under the sideburn cards | NOTED for hair owner (Astra fringe/sideburn region) |
| R7 | R | ear top under hair | 60-100 | straight polygonal hair edges across the helix top | hair cards | NOTED for hair owner |
| L1 | L | neck under the lobe | 40-110 | brown mottled blotch | hair painted on skin in h02 (drawing projection), dy -5..-35 mm | OPEN, fix planned (S1 heal) |
| L2 | L | lobe-jaw join | 40-110 | pale notch + crease lines at the lobe base | albedo step across the join: skin ~200,136,98 vs pinna ~115,61,37 (mean abs 34/31/25), plus a hard diagonal edge in h02 through the join | OPEN, fix planned (S2) |
| L3 | L | cheek at lobe height | 66-119 (overlay gate) | hard horizontal tone line running forward from the lobe; rectangular tone edge | profile-only skin overlay (JadeSkinPaint_Ovl): hard alpha edges + a 4 mm alpha-0 slot between two overlay pieces | OPEN, fix planned (S3: slot fill + alpha feather) |
| L4 | L | cheek in front of the ear | 70-110 | 2-3 tiny dark ticks | separate geometry (not in h02 or overlay: texels there are light) = stray hair/curl-tip strands | NOTED for hair owner (Astra fringe region) |
| L5 | L | ear top | 40-70 | stepped hair polygon edge + tiny pale notch at the helix top | hair cards | NOTED for hair owner |
| L6 | L | behind the ear | 100-130 | orange skin spots between hair locks | gaps in back hair | NOTED for hair owner |
| X1 | both | cheek, profile gate | 66-80 | faint dotted line on the cheek below the eye | not ear (overlay / eye envelope edge) | NOTED for coordinator |

Mesh joins themselves are clean (welded, equal normals); no z-fighting found; no shading pops between neighbouring yaws except the overlay gate switching on at 66 deg (L3).

## RESUME (updated 2026-12-07 00:20)
- Pin p19e3 unchanged. Current candidate: **xc02** = `.venv/bin/python tmp/collab_ear/xc_apply.py build/p19e3.glb tmp/collab_ear/xc02.glb` (texture-only: S1 under-lobe heal of h02, S3 overlay gap fill + alpha feather near the ears, S2 albedo continuity across the pinna join; geometry, hair, cap, eyes, mouth untouched; freckle texels asserted unchanged). Uses the pin look build/p19e3_look.json. xc01 (first try, dark dot left in the L heal) deleted.
- In flight (background, through the GPU gate): orbit render `tmp/collab_ear/rend.sh tmp/collab_ear/xc02.glb build/p19e3_look.json tmp/collab_ear/orb_xc02 tmp/collab_ear/orb`; scoring `tmp/collab_ear/score.sh xc02` (writes build/xc02* and metric/out/xc02; then tmp/p14/lp.py p19e3 xc02 and tmp/p9/cells.py xc02).
- Next: self-check sheets `sheets.py orb_p19e3 sh_xc02 orb_xc02`; whole-head blind pack `mkpack.py pk_wh orb_p19e3 orb_xc02 SEED 640 o_...` -> two fresh judges (p1, p2 = opposite orders) -> `mkpack.py score`; then 2x pack with e_ names at 448; then HANDOFF line in engine/checkpoints/charlie_char_r1.md + update the status column above.
- Not yet tried: R3 (profile gain blob on the R pinna), R4 (lobe corner).
- Astra's fringe run also edits the profile overlay at the R temple: re-apply xc_apply.py on its result rather than merging images by hand.
