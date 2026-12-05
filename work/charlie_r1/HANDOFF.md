# Charlie r1: blockout handoff (face-match steps 1-2 done; next = wrap, step 3)

Written 2026-12-04 by the blockout agent (Opus). Method: `character-face-match` skill (docs/character_face_match_skill.md).
Target look = the approved turnaround `assets/concepts/charlie_turn_r1/` (WITH the beige newsboy cap, dark curls, charcoal tee).
Only turnaround drawings were sent to fal. Never send real photos (inputs/rna_band*, inputs/charlie_youtube_interview.png, ...).
Checkpoint log: engine/checkpoints/charlie_char_r1.md.

## What was run
fal multi-view image-to-3D (runner `d/gen3d.py`, wrapper `d/run_gen.sh PRESET`, ledger `d/ledger.json`, cap $4 enforced in code):

| run | endpoint | inputs | est. $ |
|---|---|---|---|
| hy31_mv6 | fal-ai/hunyuan-3d/v3.1/pro/image-to-3d (Normal) | head_front, back, profile_l (=left), profile_r (=right), q34_l (=left_front), q34_r (=right_front) | 0.525 |
| rodin2_mv5 | fal-ai/hyper3d/rodin/v2 | front, q34_l, q34_r, profile_l, back | 0.40 |
| tripo_mv4 | tripo3d/tripo/v2.5/multiview-to-3d | front, profile_l, back, profile_r | 0.40 |
| hy31_nocap1 | Hunyuan3D v3.1 pro, single image | head_front_nocap only | 0.525 |

Total est. **$1.85** (listed rates; exact figure on the fal dashboard). Outputs: `d/gen/<run>/` (glb + obj + 4K texture for Hunyuan).

## How it was scored
- `d/eval_views.py` (Blender workbench, flat texture, ortho, chroma-green background): front, profiles, back, and a 3/4 yaw sweep 15-45 deg
  (`tex_q34_l@25.png` ...). Tripo needs yaw0=90.
- `d/ov.py` (via `d/run_ov.sh MODEL [nocap]`): scale from the front skin fit, translation per view, best q34 yaw from the sweep.
  **Charlie-specific:** the beige cap passes the old (Jade/Max) skin colour rule, so skin = old rule AND (R-G)/(G-B) > 1.28 on the
  drawing (cap .94-1.26, face 1.31-2.45). Generated textures differ in tone, so `d/thr.py` picks each model's split from its aligned front
  (pixels above the brim vs face). Rodin/Tripo caps overlap their skin tones (split error ~10 %), so their colour `skin` score is
  unreliable: **use `skinB`** (colour-free: every warm pixel below the drawing's lowest cap pixel in that column) to compare models.
  `cap` = cap-mask IoU, `sil` = whole-head silhouette IoU above row 650 (cap + hair + face; the T-shirt excluded).
- Sheets: `d/eval/<run>/ov_sheet_tex.jpg` (ref | aligned render | overlay; red = skin edge, blue = silhouette edge), combined
  **`d/bakeoff_sheet.jpg`**. Scores: `d/eval/<run>/scores_tex.json`.

## Scores (skinB front / q34_l / q34_r / profile_l / profile_r ; sil front / q34_l / q34_r / profile_l / profile_r)
| run | skinB | colour skin | sil | q34 yaw L/R |
|---|---|---|---|---|
| **hy31_mv6** | **.848 / .835 / .836** / .607 / .587 | .855/.769/.827/.656/.656 | .838/.875/.860/.886/.924 | 25 / 30 |
| rodin2_mv5 | .842 / .825 / .799 / .638 / .459 | (.61-.63, cap/skin colour overlap) | **.927/.920/.881/.936/.827** | 30 / 25 |
| tripo_mv4 | .837 / .802 / .714 / .597 / .356 | .78/.70/.64/.55/.31 | .945/.920/.914/.893/.780 | 30 / 25 |
| hy31_nocap1 | .897 (vs head_front_nocap) / .857 / .868 / .737 / .652 | | .929 (vs nocap drawing) | 30 / 35 |
(Jade r13d: hy31 .87/.75/.60; Max: .92/.87/.82/.73/.74. Charlie's numbers are lower partly because the cap/curls hide more of the face.)

## Pick: hy31_mv6 (face), with notes
- Best face in the primary views (front + both 3/4) on both skin measures, competitive in profile, and the only one with a clean 4K
  texture whose skin/cap colours separate (Rodin's cap is skin-coloured, Tripo's face texture is blotchy). Same generator that won for Jade and Max.
- Its weakness is the **cap/hair volume**: the cap is taller and wider than drawn (sil .84 front vs Rodin .93; in `d/frame_check.jpg`
  the cap overhangs the drawing on both sides and the top, and the top of its cap is clipped by the eval canvas, so its front `sil` is if anything
  flattering). The face stage should ignore the G cap/hair: the cap is a separate prop and the hair a specialist job (skill step 8).
  For the cap shape Rodin `d/gen/rodin2_mv5/model_mesh.glb` is the better silhouette reference (only geometry, its texture is off).
- **hy31_nocap1** (single front no-cap view) gives the skull + curl volume under the cap: front skin .897 / sil .929 vs head_front_nocap.
  It is single-view, so trust it for the cranium/hair mass, not for the profile face. Its curls are much fuller than what shows under
  the cap in the capped views (the nocap drawing is "invented hair under the cap, for the hair modeller only"; README).

## In the character frame (ready for the wrap)
`tools_d/prep_g.py` (blender -b -P tools_d/prep_g.py -- MODEL OUTNAME), adapted from work/max_r1/tools_d/prep_g.py; offsets are read from
`d/eval/MODEL/scores_tex.json` (front fit) instead of being typed in.
- **`d/g_h.npz`** (v float32 metres, tri, col = per-vertex linear base colour, tuv = per-triangle UV), **`d/g_h_tex.png`** (4096 texture),
  **`d/g_h.glb`** (same mesh in the frame, for eyeballing). hy31_mv6: S 1.44, paste offset (-37, -41); 250k verts / 410k tris; bbox
  x -.213..+.215, y -.163..+.163, z 1.208..1.661 (includes neck + shoulder stubs and the cap).
- **`d/g_nocap_h.npz` / `_tex.png` / `.glb`**: the no-cap model in the same frame (fitted against head_front_nocap; S 1.256, offset (40, 78)).
- Frame = Jade r13d / Max r1 constants: x lateral (+x = character's left = image right in the front view), **-y = front**, z up, metres;
  turnaround px col 513.5 -> x 0, row 408 -> z 1.4788, K = 0.000430 m/px (1024 px = 0.440 m). Same pixel anchors as Jade's and Max's
  turnarounds, so heads come out at the same metric size; any per-character height change belongs to the body placement, not here.
- Charlie landmarks read by hand on head_front (1024 px): iris centres (437.5, 395) and (590, 395) -> midline 513.75, eye z = 1.4844;
  nose tip ~ (512, 490); lip line ~ 555; chin ~ 652. (The README says eye line 404; the iris centres are at 395.)
- Check: `tools_d/check_frame.py` renders a frame glb at the turnaround framing with no re-alignment; `d/frame_sheet.py` ->
  **`d/frame_check.jpg`**: front skin IoU .856 in frame (eyes, nose, mouth land on the drawing's), nocap front .886. The 3/4 and profile
  rows in that sheet are NOT aligned (rotation pivot/depth unknown): solve those cameras in the next stage.

## Watch out for (next stage)
1. **Cameras:** best-overlap q34 yaws are ~25 deg (q34_l) and ~30 deg (q34_r) at 5-deg steps: solve them properly from landmarks, as for
   Max (+27.5/-30.8). Do not assume 40.
2. **Profile drawings disagree with the front.** Even with a free per-view scale, profile skin IoU stays ~.61; the free scale wants 1.51-1.53
   vs the front's 1.44 (profiles drawn ~5 % bigger, normalised by eye only to 3-5 %), and the jaw/neck length differs. Measure the reference
   floor before setting the bar; weight the front and 3/4s first (Max found the same: profile paint cost the front).
3. **Cap vs hair vs face:** the cap brim covers the forehead and the curls cover the ears in most views, so face-only metrics cover less
   area than Jade's: read coverage with LPIPS. The forehead/hairline under the cap is only seen in head_front_nocap (invented); the face
   wrap should end at a hairline that the cap+hair will hide. Separate deliverables: cap prop (rigid, Head bone), hair (curls, spring bones
   only for the curls below the cap), face.
4. **Skin rule:** reuse `d/ov.py`'s split (or a positional mask) in any metric/refprep that reads skin by colour, or the cap counts as skin.
   For score masks, the cap mask on the drawing is reliable at threshold 1.28.
5. **Curls:** dark curl clumps against the dark tee and dark shadows: a grey-background silhouette loses them (why eval uses green).
6. Hunyuan's texture eyes are smaller/more realistic than the drawn ones and the skin is greyer: the colour comes from the fit, not from G.
7. G includes neck, a T-shirt shoulder stub and the cap: cut to the head before projecting the MH base (Jade's wrap.py projects onto G skin;
   use the skin/cap split, not the old colour rule, to tell G skin from G cap).

## Files
work/charlie_r1/d/: gen3d.py, run_gen.sh, ledger.json, gen/, eval_views.py, ov.py, thr.py, run_ov.sh, eval/, bakeoff_sheet.py/.jpg,
frame_sheet.py, frame_check.jpg, frame_g_h/, frame_g_nocap_h/, g_h.*, g_nocap_h.*. work/charlie_r1/tools_d/: prep_g.py, check_frame.py.
Tools for the wrap (not copied yet): work/max_r1/r13 (male MH base build), work/max_r1/tools_d/{wrap,bake_face,post}.py, work/max_r1/{tools,metric}.
Blender: ~/opt/blender-4.5.17-linux-x64/blender (addon warnings on start are harmless). Eval renders take the GPU lock briefly
(flock -w 300 /tmp/vibesong-gpu.lock).
