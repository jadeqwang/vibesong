---
name: character-face-match
description: Method for turning an approved 2D character turnaround (stylised-realistic / Pixar-anime / anime faces) into a rigged real-time game model whose face is measurably indistinguishable from the drawing, plus the live status of Jade's face in the vibesong project. Use when building or fixing a 3D character head or hair from concept art in any project (Jade, Max, Charlie, future game-style music videos), when defining "looks like the drawing" as a number, when briefing Fable/Opus agents on face or hair work, or when resuming the Jade 3D face rounds.
---

# Character face match: drawing -> game model

_Master copy: /home/jade/Documents/vibesong/docs/character_face_match_skill.md (committed). The skill in
~/.claude/skills/character-face-match/ is a copy; update both._

For the team/orchestration process (who does what, waves, Astra queue) see the character-pipeline skill (docs/character_pipeline_skill.md).

## The method (what is working, per Jade 2026-12-04: "I can really see the progress, and this process is working")

1. **Approved turnaround first.** Head front, 3/4 L/R, profile L/R, high/low 3/4, back, expressions (smile, sing,
   surprised, blink). Canon rules written down (Jade: no freckles even if drawn, textbook earlobes, open collar...).
2. **Blockout from multi-view image-to-3D, pick by overlay score.** r13d bake-off (skin-mask IoU front/3/4/profile):
   Hunyuan3D v3.1 .87/.75/.60 beat Tripo .86/.68/.40 and Rodin .84/.68/.47. ~$1.3 on fal. Re-test new generator
   versions only through the same metric.
3. **Wrap a known deformation-ready base onto it** (MakeHuman head: rig, 34 shape keys, eyes, teeth kept). Projecting a
   good base onto a scan/sculpt is standard practice (R3DS Wrap/ZWrap do it).
4. **Define the bar before optimising, then never move it.** Face-only metric per view, Godot render at the solved camera:
   skin IoU >= .97, landmarks <= 1.5 % of face height, feature/lip contours <= 1.0 %, LPIPS <= .06, colour dE per region
   (skin/cheeks <= 2, lips <= 3, iris/brows <= 5, sclera <= 8), coverage >= .85, plus a **blind judge** (fresh vision
   subagent, shuffled ref/render crops, <= 65 % correct). Measure the reference's own floor first (AI-drawn views are not
   perfectly consistent: Jade's were 0.4-0.8 % RMS, so 1-2 % was reachable). Also report a whole-head (with hair)
   silhouette: a face-only score can't see bad hair, and bad hair was the worst visible defect in r17.
5. **Solve the cameras from the drawing; don't assume them.** Jade's "3/4" views were ~22 deg yaw, not 40.
6. **Fit geometry + texture by differentiable rendering** (nvdiffrast/torch venv, RTX 3090): smooth vertex offsets on the
   wrapped head over 8 neutral views + blink, solve eyes/gaze/cameras/one 4K face texture/soft camera-following light; use
   the SAME shading model in the Godot shader (paint_skin/paint_eye). The fit must back-face-cull like Godot or hidden
   lip/lid folds get painted (orange mouth-corner triangles, r16 bug). This gets the CENTRE of the face right fast.
7. **Then stop fitting and hand-author, one zoomed region at a time** (Jade's direction). The photo-fit plateaus on lids,
   lashes, nostrils, ears, neck, hairline: few reference pixels constrain them (lashes are ~10 px at 1024). For each region:
   zoomed camera (>= 4x pixels), region score, region blind judge, finish to a pass, then a full-face regression check so
   the centre never slips. Order used: eye (mirror to the other) -> profile (Jade: "lots of low-hanging fruit") -> ear ->
   hairline/bangs -> jaw-neck/chin -> nose base -> blink.
8. **Hair is its own specialist job** (separate agent, own folder, delivers a hair.blend plugged in by the face build).
   Hybrid game hair: opaque cap/back mass + swept round locks with normals from a smooth proxy + thin alpha wisp cards
   (alpha scissor + alpha-to-coverage + MSAA; no plain alpha blend); scalp cap with alpha hairline; spring bones.
9. **Expressions last, fitted on the final head** (fitted whole-face keys or Faceit, owned). Blink must be clean.

## Lessons that cost a round each
- Concept eyes are taller, not wider (width x1.3, height ~x2.6 of a real eye); narrowing the jaw makes an alien wedge.
- Sphere-blended custom normals on the head = biggest soft-shading win; export without morph normals (Godot darkens).
- Lash/rim cards must be parented to the Head bone, not the eye bone (they swung with gaze).
- Profile eye: a view-angle-gated drawn-eye card (anime-game cheat) fixed iris/sclera dE 8-22 -> ~1.
- Automatic vertex picking for ear relocation failed 3x: choose indices by hand.
- Shrinking compared area (hair covering face) flatters LPIPS: always read coverage alongside it.
- Don't wrap metric/run15.py or godot/render.sh in the GPU flock: render.sh locks itself (deadlock).
- Copied code carries the first character's constants silently (Max r1): hand-placed pixel landmarks in wrap.py, UV
  retouch spots in export_fit, the eye/brow ellipse in viewpaint, head-frame offsets in stylize (male head landed 20 cm
  above the neck). Grep for literals and re-derive them per character before trusting any score.
- Check the metric's masks per character: Max's muted lips emptied the lips mask; the loosened rule caught the inner ear.
- With free eyes the fit can push eyeballs through the skin (Max: 7 mm); freeze eyes and run a texture-only stage.
- A character's profile drawings may disagree with the front more than another's (Max): mask profile paint so it can't
  touch front-visible texels.
- Godot quantises vertex positions (and shape-key targets) inside the mesh's BASE bounding box: closed-eye cards that move
  outside it get clamped/hidden. One transparent triangle widening the box fixed Jade's blink (r18).
- "Shards" under the chin = the MakeHuman tongue root poking through: lift it.
- 3/4 dark wedge beside the iris = eyeball poking through the lids at the corners (hidden from the front only by colour
  baked into the eyeball texture). Fix with lid-rim geometry with thickness, then a clean eyeball texture.
- Nostril folds are in the base topology; relaxing sills or crease paint doesn't fix them: hand-rebuild sills/columella.
- If the drawings disagree on the ear position, keep it and repaint it cleanly. Jade's ruling (Jade, 2026-12-05): the ear
  matches the FRONT drawing.
- Diagnose before tuning (Max r2): the "eyeball pokes through the lids" cause of the 3/4 eye wedge was true for Jade but not
  Max. A debug render with the eye cards hidden plus an outline overlay found the real causes (front-only eye cards; mesh lid
  opening not matching the drawn opening). Several builds of parameter tuning against LPIPS were wasted before that.
- Eye cards cut from EACH of front and both 3/4 drawings, cross-faded by view angle; lidfit (reshape lid onto the drawn
  opening), per-view gaze solve, a hand-made eyeball texture (the fitted one had a ghost second iris). Tools in work/max_r1/tools.
- Another character's newer tools need an A/B per character: Jade's neck paint, hand ear paint and jaw sculpt made Max worse.
  tools/lpmap.py (work/max_r1) maps where on the face a score moved.
- metric scoring and the region tool share a scratch file: don't run them at once (crashed a Max build).
- Judges catch small artefacts (flakes, corner shards, lip-seam specks) that LPIPS barely weights: look at zooms by eye too.
- UVs live per Blender loop; a quad's two triangles share loops: any triangle set given its own UVs must be whole quads
  (fitlib.quad_expand), or you get specks and slivers (Jade r19).
- Fold regions (nostril base, lip contact) overlap in a spherical UV: give them an overlap-free Tutte island
  (fitlib.tutte_uv) before painting. Close MakeHuman nostril pockets with a membrane and paint them (holes render as black
  diamonds).
- Defect hunting: paint a UV region magenta and rebuild (two minutes) to see which texels a defect samples.
- Subdivide the silhouette band once with curved placement (jawsub.py) for faceted outlines; density alone doesn't fix it.
- Put view-dependent tone in a gated shader term, not albedo. Compare only against a same-minute baseline: shared hair or
  shader edits move LPIPS ~.005 during a round.
- Probe first, every time (Max r3): hide-cards render, closure override, triangle picker (work/max_r1/tools/texpick.py),
  card-atlas dump. The playbook's hypotheses were wrong for Max more than once.
- Check topology before porting a mesh tool: Jade's nostril membrane didn't fit Max's denser base (pockets joined to the
  mouth). Portable alternative: feature decal cards cut from front + both 3/4 drawings, cross-faded by angle
  (featcard.py), mouth card sinking into the mouth as it opens.
- Flakes under the eyes = folded skin triangles facing away (Godot culls them, eye bag shows through): unfold.py + texfill.py.
- No fitted blink shape: ride the MakeHuman eye-closure keys with closed-eye cards; mid-blink tears, so snap the blink.
- The drawing's hair mask can include the lip parting line: check masks around the mouth.
- Don't edit a shell script while it runs (bash reads as it goes); `pkill -f` can match its own shell.
- A fitted eyeball texture bakes in lash band, lid shadow and skin (3/4 lash blobs, iris notches): project a clean
  synthesised eye at the fitted front gaze instead (Jade r20 eyeauth20.py). Make per-view cards opaque where their view sees
  eyeball outside the drawn opening; depth-test cards a few mm nearer the camera so gaze turns don't push the eyeball through.
- Godot shader: once POSITION is written in any branch, write it for every vertex. Hand cards over once, half-way between
  drawings (a tent cross-fade ghosts two drawings).
- Mediapipe 3/4 irises are 2-4 px off and ~18% small: search the limbus circle in the drawing.
- Always score expressions on the final pair: neutral views can hide an eyeball poke completely.
- White dashes in a closed mouth can be teeth through a sub-mm slit: measure (mouthlib.lip_gap) and seal both rims together.
- Jade r21 (m5, 2026-12-05): 39/39 primary cells (front .028, 3/4 .053/.055), judges still 230/230. Biggest single win:
  the ear was flat placeholder tone and held a third of full-face LPIPS; a frozen low-frequency drawing/render tone gain
  (one texture step, render-diff proves it touches nothing else) took front .042 -> .029. Probe outline before sculpting.
- Stale texture shows as a shape defect that follows mesh edges in unlit albedo: re-project the drawings onto the current
  geometry over the whole feature zone (blend views by facing weight) instead of sculpting back.
- Eyeball gaze fragility can be a wrong pivot (Jade's was 13.6 mm in front of the sphere centre): check the pivot first.
- Lid sculpt: draw top-down sections; after a short-falloff sculpt re-solve the surrounding band as a membrane of the
  displacement. Decide shape fixes that are neutral full-face but worse zoomed by a judged A/B on the merged build.
- Trial-merge each branch as it reports; keep every branch step behind an env switch; freeze shared data files.
- Judges at 100% still give signal: track mean confidence and which tells disappear.
- Per-quad texture atlases (one tile per face quad, e.g. nostril/lip tiles) need a gutter of a few px between tiles with
  UVs rescaled to match; without it every quad edge samples the neighbouring tile and shows as hair-like streaks that no
  texture repaint can fix (Charlie c96, tools/atlasgutter.py).
- UV-coded probe: swap the skin texture for one with red=u, green=v and render flat-lit; each pixel then names its texel
  (or shows it isn't skin). Finds eyeball bands poking through, sliver texels and cut-in hair in one render (Charlie o428).
- Find the largest render-vs-drawing difference per view before choosing work: Charlie's 3/4 gap was the sideburn's front
  edge 5 mm inside the drawn face; moving it back 8 mm was worth more than every face fix that round.
- Never wrap a script that takes the GPU lock itself (e.g. region2.py -> godot/render.sh) in another lock: it deadlocks
  and blocks every team's renders.
- Scratch lines that no repaint fixes can be folded skin (edges folded back ~170 deg): scan dihedral angles, unfold,
  and apply the same correction to every shape key (Charlie o505, tools/unfold_o5.py).
- Ragged lip/nostril lines made of sub-pixel quads need new topology along the seam, not paint.

- A remodelled ear whose concha is foreshortened in 3/4 reads pale next to the drawing's warm bowl. Paint a soft bowl shadow FROM THE
  GEOMETRY (depth below the pinna's lateral convex envelope + a soft 3D blob at the pinna point under the drawn bowl centre, warm tint),
  and gate it off texels the FRONT camera faces head-on (else it shows as a dark front-edge streak in front views). Per ear: Charlie's
  left ear won 5-0 twice; the same on the right ear (which already won) lost 1-3 (Charlie p12k09, work/charlie_r1/tmp/p12/conch.py).
- "Faceted neck" bands can be lighting on wrap folds, not texture or silhouette: smooth only the neck-tube normals (>= 4 mm below the jaw
  underside, so the under-chin shadow stays) by HARMONIC diffusion with the original normals as the boundary. Copying normals from a
  Laplacian-smoothed duplicate creases at the region edge (judges: 'bright streak', 'hard facet down the neck'). Then one curved
  subdivision of the jaw/neck outline band, last. 8-0 (Charlie p12j17, tmp/p12j/RECIPE.txt).
- Godot skins the REST normal with the blended bone matrix; at shoulders with steep weight gradients the posed normal is ~15 deg off
  (A-pose deltoid dent, pale arm blotch). Set rest custom normals to the average over the used poses of M_pose^-1 x (true posed normal)
  (Charlie p12s15, tmp/p12s/posenorm.py); geometry smoothing barely changed the render.
- Sing mouth corners: dark 'corner cards' (zero-area except in x_sing) lost 1-5, 1-5, 0-6: a card follows the drawn opening, not the
  render's lips, so judges see a dark patch outside the lip line. Needs real corner topology (inner-lip rim rolling in as the jaw opens).
- Sing mouth corners much better with a sing-only lip ring (a corner speck remains): a new grid (opening -> outer lip line -> skin margin) with lip texture, rolling back into
  the mouth, hidden behind the skin in every other key (non-sing pixel-identical); originals pushed ~8 mm back in x_sing. 6-0 (Charlie p13m05,
  work/charlie_r1/tmp/p13m: gen.py/addpatch.py/bagvis.py regenerate indices per build, so it runs LAST on any build). Pushing 14 mm shows the teeth.
- A foreshortened ear bowl: subdivide the pinna, carve the bowl inside a hand-traced drawn-bowl polygon (no drawing pixels), re-run the procedural
  shading: 5-1 twice (Charlie p13k07). Its shadow on the carved front flange reads as a 'streaky smear' in profile; gating it off lost the 3/4 bowl.
- 'Ragged pale patch' by a sideburn can be an old drawn-ear/hair imprint baked wider than earlier blurs reached: map it in UV, refill harmonically
  with grain (4-0-1, LPIPS rose). Bands under a collar rib: flatten baked stripes, then cut the zone faces along the rib edge (5-0).

### Lessons from Astra (Charlie)
_GPT-6.2-Astra (Codex) ran Charlie's wrap, fit, first eye stage, hair/cap and nose/lip tiles in short sessions between usage limits (2026-12-04/05); Opus covers did the rest (work/charlie_r1/OPUS_HANDOFF.md). Source: work/charlie_r1/astra.log, tools and checkpoint._
- **Charlie's eyes (Jade liked them): Astra's eye stage plus the Opus interim's clean-up, one recipe** (work/charlie_r1/build_c.sh).
  Astra kept the eyes frozen through the geometry fit (fit.py lr_eye=0). Then `candidate.sh TAG FROM eye` runs three steps:
  lidfit.py warps the mesh lid opening onto the drawn opening (mediapipe 16-point lid loop grown onto sclera/iris pixels;
  full inside, fading out by 2.2x the radius; 2 iterations, then lidwrap); eyepaint.py with CARDVIEWS=head_front,head_q34_l,head_q34_r
  EYEHOLE=mp cuts lid-rim/lash cards from each of the three drawings with a hole on the drawn opening; sidecard.py adds the
  profile cards. c3 -> c4: front iris dE 4.4 -> .9, contour .32 -> .19 %, LPIPS .058 -> .053, every front cell passes. But the
  3/4 view still failed (q34_r sclera dE 33). The Opus interim then rebuilt the eyeball texture (clean_eye.py: the fitted one had a
  second iris arc), re-solved the gaze per view (gaze_solve.py) and set EYEREACH_Q34=999 (3/4 cards opaque over the opening,
  gated by view angle). 3/4 iris dE fell from 9-16 to .3/.5 and sclera to .1/.3. Later covers removed eyeball poke-through
  (eyeshrink_o4, scleraedge, canthfix_o4, lashstub_o4).
- **Run the shift+JPEG floor on every cell before fitting** (metric/calib.py: the drawing against itself shifted 2 px and saved as
  JPEG 85). A cell that the drawing fails against itself is a mask bug. Charlie's warm-ivory sclera scored dE 19.8 against
  itself (bar 8). Astra limited the sclera mask to the mediapipe lid-aperture hull (s < .335, v > .56), which brought it to 7.8,
  and limited lips to the dilated mouth hull (metric/refprep.py). Floors: LPIPS .015/.015/.017 (front, 3/4 L, 3/4 R); two
  independent front takes .031. So the .06 bar is about 4x the noise.
- **Write BAR.md before the first fit** (work/charlie_r1/BAR.md). It names the primary views and scores at the solved cameras. It
  copies the bar dict verbatim from page/publish.py and adds "missing measurements never count as a pass" and "mouth metrics use
  the reference mouth box". Apply the cap/skin colour rule ((R-G) > 1.27 (G-B)) to the wrap targets and face bake too
  (tools_d/wrap.py, bake_face.py), not only to the metric.
- **Fit schedule** (fit_round.sh). This took c3 straight from the fit to front LPIPS .058 / IoU .976 (Max r1 m14, after a full
  session: .063). The cameras stay fixed from the wrap solve (fit.py reads metric/out/wrap/shots.json instead of re-solving).
  c1: res 640, lr_geo 9e-5. c2: init=c1, res 896, lr_geo 3.5e-5, plus texture. c3: texture only at 1024 (geometry, cameras and
  light frozen). Eyes stay frozen throughout, and each stage takes its own GPU hold. Max body correction 7.3 mm.
- **GPU lock** (gpu.sh). Astra joins the shared flock only while less than 11.5 GB of VRAM is in use, and re-checks after
  acquiring it. The Godot render is split from GPU scoring: run.py/run15.py no longer call render.sh, and eval.sh runs them as two
  holds, so the locks can't nest. LPIPS and region cameras run on the CPU (tools/driver_env.py, LPIPS_DEVICE=cpu). Failure: its
  `flock -w 3` polling loop starved behind blocking waiters (Opus, 01:26). Put the memory check around a blocking flock.
- **Score expressions with posed-mesh masks** (metric/run15.py). Each expression render's ID masks now apply that shot's shape
  keys; previously every expression used the neutral mask. tools/shot_set.py solves each 3/4 expression camera from mediapipe
  landmarks (rigid camera plus one expression weight, soft-L1), without the face-oval points (that outline depends on the view).
- **Hair and cap registered from generator shells, not modelled** (work/charlie_r1/hair: prepare.py, fit_cap.py,
  build_asset.py, install.py). The cap is cut from Rodin (the best cap silhouette in the bake-off) by its beige colour along a
  per-azimuth seam (160 bins, 2.5 % height quantile, median filter 7), so the dark underside and the bill stay attached. Curls
  under the cap come from the capped Hunyuan, and the hat-off crown from the no-cap Hunyuan; all share the frame constants. The
  cap outline is refined by a 17-control Gaussian RBF offset field. It is solved against the drawn cap edge in all 8 solved cameras
  (two-way edge distances; view weights front 3, 3/4 2, profile .85; neighbour-smoothness and stay-close terms; CPU rasteriser
  hair/raster.cpp, no GPU), and the curl roots follow the field. On c44: whole-head IoU .92/.93/.93, cap IoU .78/.74/.73. The
  shells give the silhouette in one pass. A hair judge still caught flat ribbon curls with hard tips (12/15), so add wisp cards.
- **A HatOff morph that exports cleanly** (hair/build_asset.py):
  - Hidden parts collapse to a 3.5 % copy inside the skull, never to zero area (importers drop degenerate triangles).
  - Join the meshes BEFORE adding shape keys: joining shaped meshes silently drops targets.
  - One interior crown vertex sets the base bounding box for Godot's morph quantisation.
  - Five curl-tip bones under Head, with smooth weights, carry the spring bones.
  - install() links the accessory into any finished build blend.
- **Browser viewer controls as glTF animation clips** (tools/hat_clip.py, tools/assemble.py). model-viewer has no morph UI, so
  HatOff, Blink and BlinkBare are written as weight-animation clips. The engine-only eye cards (3/4 and profile) get their own
  material, fully transparent in plain glTF. The browser shows the front look and Godot keeps its view-angle fades.
- **Per-quad UV tiles for folded nostril/lip quads** (tools/nose_tiles.py, apply_nose.py). Each of 612 nasal quads gets a 32 px
  tile repainted from the front drawing (weight 2) and both 3/4 drawings (weight 1). Mouth-region LPIPS went from .082/.097/.129
  to .075/.102/.106. Opus adopted it as c52 (the torn nostril outline and doubled lip line were gone). Give the tiles a gutter
  from the start (atlasgutter lesson above).
- **Make every stage resumable by another agent.** Astra (Codex) hit the ChatGPT usage limit twice mid-pipeline (23:46 and 04:15).
  Each stage was one logged script (candidate.sh, build_fit.sh, eval.sh), so the Opus cover re-ran `./build_fit.sh c4 eye`
  unchanged. Later covers kept each tool as a renamed copy (_b/_o4/_o5). For Codex agents, schedule the resume and a cover
  agent before starting.

### Lessons that cost a round each (continued)
- Vision judges can have strong left/right position bias (two Sonnet judges answered "B" for all 23 Charlie pairs and read
  drawn freckles as render grain): balance render positions, swap and re-ask, read every pick against the key, and don't
  trust a sub-bar score until it survives a swapped re-run.
- Decal/projection tools must skip hidden (back-facing or inner-lip) triangles, or they leave holes along a parting that
  read as a jagged line (Charlie o797, cull=1). Card faces the shader culls (nape curls) need reversed copies.
- Hair baked into the skin albedo scores well exactly where the game hair is missing and reads as dirt to a person (Jade's 'temples', r24): render unlit with hair and eye cards hidden before trusting a score near the hairline, and plan the hair fix in the same round as the skin clean; say up front the full-face number rises until the hair lands.
- After every merge, diff 8x region crops against the previous build: a one-texel speck that moved full-face LPIPS by .0001 decided 14 of 24 judge pairs. Ray-pick an artefact to its triangle/UV before blaming a branch; UV gates must contain only the intended island.
- Dump the masks tools consume before tuning outputs (a lid-fit mask that cut the iris caused both a jagged iris edge and a high lower lid).
- Outline fits that front/profile can't constrain trade IoU for shape (V chin, knob): fix the form instead. Give every judge pack its own seed. Replace shared scripts atomically; never delete a source tag a shipped clone's .blend references; never glob-delete in a shared build dir.
- Hair r12 (Jade temples): under alpha-to-coverage, alpha .9 already reads as a see-through ribbon; solid strands need alpha 1 and taper by width (soft-flag cards: alpha-1 centre, .5 edges). A 'see-through band plus wire' at a hairline can be the hair sheet's own alpha edge: probe edge alpha and edge cards separately. Full-face LPIPS keeps improving as hair covers more skin: read coverage and look at the brow alongside it. Give strand offsets in absolute mm and return a lock to the edge at its end. Move guide curves in the skin plane, then fix height along smoothed normals (nearest-face snapping stair-steps). Check sweep tag names against build/ before use or prefix them by round: a hair sweep overwrote old face-build tags.
- Judge position bias (Charlie cover 8): Sonnet judges answered by position all day; Opus is usually unbiased but once picked B on 9 of 10 sheets. Always use balanced packs (both A/B orders must agree; work/charlie_r1/tmp/o8/abbal.py + abscore.py) and pixel-diff candidates before judging (identical pairs expose a biased judge). LPIPS rewards baked texture marks (painted hair smudges, streaks, seams) that blind judges flag: let judges decide clean-up steps.
- Hair r13 (Jade): tone or noise keyed to card UVs shows the card structure at every overlap; bake a rest-position coordinate per vertex into a second UV layer (UV2; check the glTF export keeps it) and key lock-scale value groups to that (no camera term, so bones can pose it). Long hair's outline is made by card edges facing the camera, so normal-based shader fades do nothing there: it needs geometry (loose outer locks). A fix for a judge-named defect can lose more than it gains: re-judge every change and deliver the build that was judged. Emission in the Godot viewer needs ~.13-.3 to show. A trailing // inside a one-line shader block swallows the rest of the line: use /* */. Alpha-to-coverage zooms are not deterministic: check default-path identity on full views.
- Hair r14 (Jade; four judged candidates, none beat the baseline): probe the outline in mm per height band on the CPU before modelling; a 3/4 far-side 'waist' where long hair tucks behind the ear can be a disagreement between drawings (front and profile show the ear, the 3/4 has hair there), and filling it costs the front view one for one. Stand-off locks 7-12 mm wide read as planks and their gaps as slits in 3x crops; solid alpha-1 sideburn locks read as a fan of blades, over or under the hem. Loose locks lower whole-head IoU. Judge one feature at a time: a bundle of seven hid which three lost. Expect position bias in near-tie packs (8 of 9 and 14 of 16 picks on one side): many ties plus a one-sided judge is not a win.
- Per-view eye cards need normalised plateau weights (weights sum to 1, e.g. 1-smoothstep(8,18,ang)) plus a pitch-dependent push so the card's iris hole stays on the eyeball iris; a linear tent on horizontal angle alone leaves a double iris at q34_high/low (Charlie p10e05, judges 5/1/1).
- Card blinks need designed in-between keys (25/50/75 %), not one linear key: the linear key tears the lid mid-blink (Charlie p10b21, judges 15/17; profile mid-blink still open).
- Eye cards moved by expression keys against the 3D lid tear the lids in smile/sing: hold the cards in expressions, or move lid and cards together (Charlie p10e07).
- LPIPS rewarded two ear-atlas reprojections that judges rejected 0/6 and 0/8: never adopt ear texture work on LPIPS alone.
- abscore keys are sheet names without ".jpg"; a judge that answers with filenames scores everything TIE. Forks can't spawn judges: the lead judges every pack.
- When a judge round splits by view family, rebuild with only the sub-change that won and prove its renders are pixel-identical to each winner, instead of re-judging (Charlie p10x02).
- If three fresh judges all pick by position, the difference is below what they can see: record "no win" and stop.
- A crushed wrapped ear can be replaced index-for-index by the MakeHuman base ear (Body[:13380] keeps MH vertex order; mpfb data/3dobjs/base.obj + targets/ears): similarity fit + ear targets fitted to the DRAWN 3/4 ear masks, fade 3 rings to the head, Taubin 10 (Charlie p11k22, work/charlie_r1/tmp/p11/earfit.py + RECIPE.txt).
- On remodelled geometry never reproject the drawing onto the ear: five variants lost to judges (misregistered marks read as mottling/soot). A clean procedural atlas (flat per-ear tone x AO x warm cavity tint, brightness matched to the drawn ear; tmp/p11/synth.py) won 5-3 twice although LPIPS rose. Judges pick ears on the concha first: warm smooth bowl wins; grey, specky or muddy-dark bowl loses (stronger AO contrast lost 0-4).
- Drawn smile/sing eyelids sit LOWER over the iris, not wider: move the 3D lid skin together with the eye card (Charlie tmp/p10x_cardfollow.py, front_sing .0827 -> .0777); widening scored worse.
- Grey on a closing lid can be the lid's NORMALS, not its texture: render unlit first before repainting (Jade r28).
- A smoothstep fade on a drawn card detail leaves a half-transparent ghost ring across the whole fade band: hard-switch, or keep the band narrow (Jade r28 limbal ring).
- Once the closed-lid card takes over in a blink, paint everything the 3D lid hasn't covered yet (eyeball, socket lining) as lid skin on the same blink weight (Jade r28, judges 24/24, 18/18).
- Look for faces collapsed onto one UV point: Jade's socket lining sat on one pale texel and showed as a seam at oblique angles; give it real UVs.
- Judges answer by position when a pair differs by ~1000 px: build packs from zoomed crops where the change is clearly visible, and pixel-diff first.
- Pitch-aware per-view eye cards (Max r7): hide/fade cards by camera pitch (pitch_fade_lo/hi) and push the card along pitch so it stays on the eyeball; QH sclera dE 21 -> 11, QLo brows 13 -> 5. Pitch push on 3/4 cards failed where the drawings disagree on sign.
- Profile eye/brow colour: sample a frozen reference render of the profile brow and paint the card to it (Max r7 profbrow: profile brow dE 53 -> .5).
- Chin/neck blotches: a 3D-smoothed neck colour field faded into the body swatch plus a jaw UV-seam blend (lips excluded) won 14/14 twice (Max r7c3f).
- Fit the 3D lid opening to the card's drawn aperture before repainting bands round it (Jade r29l2, judges 22/24, 23/24).
- Eyeball not filling the socket at oblique yaw: a view-gated forward push of the near eyeball in the eye shader fills it; moving the eyeball in the glb broke card alignment (Jade r29w2, 24/24 x2).
- Half-blinks: after the mid frames the lash must snap shut AHEAD of the lid; in-between blink morphs need a viewer.gd driver from blink_w or they never play (Jade r29b5 after 3 losing tries).
- Re-render the baseline after every shared shader edit: a fork's paint_eye edit silently broke Jade's eyes for 40 min (r29).
- build/TAG_tex_final.png can be RGBA with data in the alpha (Jade's neck mask): rewriting it as 3 channels pushed front LPIPS .029 -> .069. Preserve alpha in every texture step.
- Pale/dark patches round a closed-lid card that itself matches the drawing are the SKIN around it: bake a tone correction (drawing / render) into the skin, gated to the closed state (Jade r30, 21/24, 22/24).
- Open-mouth artefacts are geometry: texture-only wall/cavity darkening lost three times; reshaping the inner wall/corners won 17/18, 18/18 (Jade r30).
- Max hair r6 (Jade: crown up+back, front kept balanced; h6f1 delivered, judges overall 8/8, profile 8/8, front 4/8): orthographic front and profile hair tops are BOTH the max height, so a taller profile crown always shows in front too; place the volume behind the top (a dome at 125 deg rises 1:4 front:profile, at 95 deg 1:1) and widen the upper sides so the front keeps the drawing's height:width. Width added from the ear tops up flares the temples (judges: 'flared/mushroom front'): start it a few cm higher. Rotating crown locks rigidly about their roots (tilt + sweep back) gives stand-up spikes without new geometry. Measure the front top from unclipped vertices and judge on zoomed-out renders: solved cameras clip the hair top. Ask judges three questions (overall / profile only / front only) with an identical control pair: one judge leaned A on the control but flipped with order on real pairs.
- Max r10 (ears + sideburn, Opus lead + 3 forks, 2026-12-06; work/max_r1/r10/merge.sh): ear orbit judges 31-1 on the merge, drawing pack 5-0, scored views ~flat.
  - 'Faceted ear' shading was STALE vertex normals (median 7, max 58 deg off the fitted geometry): smoothed geometric normals (2 mm geodesic, front/back of the pinna kept apart) + in-plane Taubin of the outer pinna band rounds a pointed MH tip with no IoU cost (whole-ear outline pulls lost twice).
  - A shape change on a mesh ear that sits under a view-gated profile card shows up only in the card views (rounded apex poked 4-6 mm in front of the card: 11-11 split by view family). Read split results by view family before rejecting; the fix was sliding the card 6 mm along its normal.
  - A 'dashed line in the card image' was the Body helix poking through the card: paint the Body magenta before repainting a card.
  - Hair stair steps can be an inner opaque MASS layer seen through lock gaps, not the locks: render one hair layer at a time. Taubin the mass boundary keeping the radius, but sink each moved vert by its sideways move, or it pokes through a lower lock as a dark dot.
  - Write every pack's QUESTION neutrally (forks wrote ones naming the fix and the key path), move key.json out of the pack, and give p1 and p2 to two different judges: each sees 33 images, not 66.
- Charlie cover 14 (Opus, 2026-12-06; work/charlie_r1/tmp/p14): ears and sideburn.
  - Render an ear ORBIT (yaw 30-110, pitch +-15, both ears; tmp/p14/earshots.py + rend.sh) in three modes first: textured, flat grey, material-ID.
    Grey showed clean ear geometry while the textured ear read 'flat, mottled'; material-ID showed the pinna material covers a flat strip of head
    in front of the ear ('flap'). The bugs were all paint.
  - A pale flap with a hard edge in front of an ear can be two things: an old drawn-ear imprint in the HEAD atlas just outside the pinna
    (refill it and keep the original's low frequency, keeplo 4 mm: 6-0 at neutral LPIPS; a flat full refill cost q34_r +.009), and the pinna
    texels next to the head boundary. Recolour those by surface-geodesic distance (kNN texel graph, Dijkstra) to the head LUMINANCE just across
    the boundary, keep the pinna chroma, clamp that tone to p50-p70: 8-2. Taking the head's full colour gave an orange stripe and lost 0-10.
    Per-vertex ratios on a sparse ear left triangle-shaped patches.
  - LPIPS headroom is a budget: freckles cost q34_l +.0004 (.05997 vs the .06 bar), which blocked every clean left-ear atlas (+.0025). A
    contact-shadow skin retone that lost on its own (0-4-6, 0-2-8: darker skin makes the pale ear edge pop) won 11-1 together with the clean ear,
    and paid for it (q34_l .0573). Re-judge rejected pieces in combination when the tell they lost on is fixed by another piece.
  - Freckles from the drawings: detect specks per view (DoG), map positions to 3D through the solved cameras, paint clean soft round dots at the
    measured size and tone (no drawing pixels). Light, even dots won 6-0 and 8-0; a darker row on the nose bridge read as dirt (1-5).
    ID judge 45/46 -> 38/46: the freckle tell (~40 mentions) disappeared and the ear became the top tell.
  - ID packs from idbal.py show each pair twice, swapped: a judge that notices answers the twin consistently, so 'found in both orders' is
    not independent there. Charlie p14x02 went 46/46 at confidence 60 on a measured 'render is slightly smoother' statistic (ears only 2 sheets);
    p14x01 had been 38/46 at confidence 70. Read the tells and confidence, not only the count.
  - Smooth convexity + smoothed AO + bowl-depth shading beat the noisy procedural ear atlas 9-0-1 and 10-0, even though LPIPS rose
    (q34_r +.0018). Judges call AO speckle 'mottled/dirty'.
- Charlie cover 15 (Opus, 2026-12-06; PROFILE round, work/charlie_r1/tmp/p15*; delivered p15x05: profile LPIPS .0879/.0947 -> .0731/.0813, every other view identical, whole head 8-0-3).
  - Work at glb level when the change is texture/mesh/colour only (tmp/p15/glbtex.py, glbmesh.py, p15h/glbedit.py): no Blender round trip, and a re-render proves every untouched view pixel-identical.
  - A pale 'lump' + a second iris in profile at 65-100 deg was the edge-on 3D lid seen beside the drawn side card. A thin drawn-skin shell (profile drawing projected through the solved camera, heightfield 2 mm over the max of rest/blink/smile/sing) hides it: 10-0. Gate the side card on HORIZONTAL yaw only and make the hand-over exclusive; give the closed lid its own zero-area mesh expanded by the blink morphs (a stub line lost 0-4 in blinks).
  - Match a patch's edge tone to the FINAL toned render, not the untoned base: the merge lost 3-1-5 on a cheek band until the tone ref was swapped (8-0-3).
  - View-gated profile skin tone (per-vertex, gated 60-150 deg) moved profile dE 2.27 -> .3 but was below judge visibility (two biased 10-split judges): adopt such changes as metric-only when every primary view stays pixel-identical.
  - Profile drawings can disagree with the front/q34 ones (Charlie: cap ~25 mm higher, nose tip ~5 mm higher, brow ~15 mm higher in profile). Measure the disagreement in head theta-y coordinates before warping; following the profile drawing cost 2-5x its gain on q34.
  - Old hair 'imprint' painted on skin acts as hair shadow next to hair edges: broad cleaning raised LPIPS on every view (q34_l +.0066). Clean only where the drawing shows bare skin.
  - Machine reboots kill background forks: keep every candidate as a one-line recipe in RECIPE.txt so the next session re-renders and gets bit-identical scores (p15x05 maxdiff 0).
- Max r12 (PROFILE round, Opus lead + 4 forks, 2026-12-06; delivered r12m3 = r11a + jaw/nose/lips/eye GLB tails, work/max_r1/r12): whole head 28-1-3, face zoom 26-0-8 vs r11a, 39/39, profile region LPIPS face .119/.145 -> .111/.137, nose .112/.121 -> .104/.111, jaw .195/.225 -> .189/.210.
  - Check a failing profile cell before working on it: profile_l lips (contour 3.5 %, dE 11) was a metric artefact (no mediapipe mouth box in profile, so the lips mask took the drawn red inner ear).
  - A white sliver at the profile nose bridge was drawing BACKGROUND cut into the view-gated profile eye card (the drawn bridge sits further back than the render's). Kill unsaturated bright texels connected to the card's transparent outside, un-mix partly covered ones, bleed RGB under alpha 0 (r12/e/bgkill.py): 17-0 orbit, 4-0 with the drawing, although profile LPIPS rose .0015. A pale outlined patch there was a brow-stub cover card with a dotted line drawn into it: repaint its RGB to the render-space skin (rgbset.py).
  - Profile lips: a depth-only fit (z moves, 2 mm parting recess, flipped normals fixed) won 34-0; silhouette pulls of the throat corner lost 4-10 (that needs topology).
  - Each fork = a GLB tail touching only its own vertex indices / images; the lead chains them and checks the merge element-wise against each fork (r12/union_check.py). That made the reboot resume a 5-minute replay. Normalise the "file" field of p1/p2 answers before scoring (a "p1/" prefix scored everything as split).
  - Waves 3-4 (delivered aw3m13b, r16m, r16l8; profile LPIPS .0832/.0802 -> .0827/.0794, 39/39): a fork that wins its own region pack can still lose the MERGE on views it didn't look at. A throat fillet with harmonic-diffused normals won its jaw orbit 15-1 but streaked the 3/4 neck (q34 drawing crops 0-2); drop it from the merge and re-judge the rest rather than delivering the bundle. Always put q34 crops in a profile fork's drawing pack.
  - When the two profile drawings want opposite shapes on the shared midline (Max: the drawn R throat corner is tighter than the L; nose-base/philtrum forward on L, back on R), a symmetric fix wins one side's crops and loses the other's: stop and send it to Jade.
  - A profile upper-lip 'notch' was the vermilion border forming a ledge over a red lip sloping back; leaning the lower philtrum and lip forward ~1 mm with neighbour-spread moves (no folded parting triangles) won 19-1 / 4-0. A bright fin + dark speck at a lip corner was the stored normals of parting-edge triangles bordering an open 1.3 mm slot: give them the normals of the slot-closed, smoothed front surface (normals only) 20-0-13; lifting the lip to close the slot spiked or left a dark wedge.
  - Folding another agent's shader-level patch (Astra aw3: shader + one atlas): render its judge set with ITS copied godot project, check the patched shader is neutral on builds without its look flags (re-render maxdiff 0), back up the live shader, then install it. Its rebuild script patches the shader it is pointed at, so point it at a pre-patch project copy after installing.
  - Single-folder drawing packs (both orders together) and near-identical pairs draw side bias from fresh Opus judges (one pair picked side 2 on all 10 crops): split packs into p1/p2 with sides swapped (r14/j/dsplit.py), tell judges the better side is left about half the time, ask for difference maps, and allow TIE.
- Jade r32 (Opus PROFILE round, 2026-12-06; delivered r32x3, work/jade_r15/tmp/r32_lead/recipe.sh): profile hair + ear, judged step by step.
  - Measure the profile gap per cell first (tmp/r32_lead/lpocc.py: paste the drawing into a 4x4 grid cell, re-score). Then check where the drawings
    DISAGREE before attacking a cell: Jade's profile drawings put the hair edge 23-50 mm behind the front/3/4 fringe, and the drawn ears sit elsewhere
    (position ruling). Following the profile there cost primaries 5-10x what it gained (brow fork sweep k=.05 already broke the .002 guard; even an
    oracle 'no hair + drawn brow' only took profile LPIPS .046/.069 -> .043/.068). Project the occluder's triangles into every scored camera first.
  - Hair moves that clear an ear or a jaw edge win with judges while profile LPIPS rises (ear tuck 26/28; jaw edge 26/28 + 28/28; R sideburn to the
    ear front 18/20 + 20/20 though profile_r +.005): the drawing's dark block over a misplaced ear is not something to copy. After uncovering skin,
    re-solve the view-gated tone mask on the new skin (two Gauss-Newton passes), never paint.
  - Ear high fidelity at a fixed position: stale ear normals (median 5, max ~100 deg off) -> smoothed geometric normals (front/back of the pinna apart)
    + a yaw-gated (30-55+) form-shading gain from the geometry (ridges lighter, warm grooves/bowl, no drawing pixels). Judges preferred it in every
    run that lost nothing (one valid run 25/28, 0 lost) while profile_l LPIPS rose .004.
  - Painted features copied from the drawing read as holes at orbit angles (a dark mouth-corner slit lost 1-5); per-side lip colour gains to dE 3.5-3.9
    were invisible to judges three times: stop a colour-only section after two invisible results.
  - Judge layout bias moves with the layout: side-by-side packs drew right-side bias, A-over-B stacks drew TOP bias (22/6 twice) on subtle ear pairs.
    Keep both layouts available; with subtle diffs expect about one valid judge in three; prompt judges to name one concrete difference before picking.
    Packs whose diffs are mostly < 1000 px (lining paint, lip colour) give mostly splits: count lost states, not totals.
- Charlie cover 16 (profile brow + chin, delivered p16b; whole head 12-1 / 11-1-1 vs p15x05): to show a drawn brow that the fringe hides in profile, TRIM the hair in the gated views (snap the covering Ringlet verts to the nearest kept vertex of their own lock, shrink a lock toward its top only if the snap is > 8 mm) instead of lifting/stretching it: the stretched lift read as shards and a sawtooth under the brim; rigid per-lock moves left floating clumps, shrink-only left bare scalp. Expect left and right sides to judge differently: judge each side's crops separately and report the split.
- A view-gated chin-corner rounding (vertex offset, lips held at exactly 0) was LPIPS-flat but judges picked it on every profile_l crop; a nose-tip lift always made a ledge at the columella once the mouth was held. Gated changes on separate regions (brow vs chin) compose additively: merge them with the field tool on the other branch's glb and check the LPIPS adds up before judging the merge.
- Position-biased judges still carry signal through the crops they answer the same in both orders: when four judges (three biased) never once pick the baseline consistently, count it, but say so. Asking judges to write the concrete difference and which label has it BEFORE picking gave unbiased runs (A 10/20, 13/26).
- Charlie cover 16 hair clean-up (p16f07 9-0 x2 vs p16b; p16g19 9-0-3 x2 vs p16f07): a 'fleck' judges keep naming can be duplicate locks a trim rule shrank instead of removing: cull fragments under a size/coverage bound. Trim locks by length from the root to just outside the drawn skin zone instead of shrinking them toward their top (shrinking also narrows them and opens gaps). Skin seen between fringe and brim in off-axis profile views is usually hair standing 1-6 cm proud of the skin: pull the scalp shell (a few mm off the skin) forward to the drawn hairline in the gated views instead of adding locks. UV texels shared across seams (cheek crease vs back of the neck) keep the wrong owner in a texel map: grow repaint masks across seams in 3D.
- Charlie cover 16 hair ends (p16h11d, no win): when a candidate makes many small edge changes (ragged vs straight cut hair ends), most Opus judges fall back to position (3 of 4 answered A on 21-23 of 26). Telling a judge the pack is balanced makes it pair the sheets by pixels and forces consistency, so such a run is not an independent check; do not deliver on it alone. Compare whole-head tallies vs the same baseline instead (h11d 13-0 / 11-2 vs g19 13-0 / 12-0-1: no gain).
- Charlie cover 17 (ORBIT + EXPRESSIONS round, delivered p17x01; whole head 16-0 / 13-3 vs p16g19, every scored view identical): a dense orbit (yaw 0-100 both sides incl. hand-overs, pitch -15/0/15, expressions at 0-75 deg, turntable strip; tmp/p17/shots17.py) plus two fresh 'list the tells' judges ranked the work in one pass. An unlit 'lumpy clay' cap is TEXTURE, not geometry: re-project all drawings onto the cap texels (z-buffered, cap colour mask eroded from the outlines) + geometric AO, keep the old seams' fine detail (9-0 x2). Dark gashes/spikes in a brim were hair verts above the brim seen through crevices: snap them into their own locks. A ghost open eye on a closed lid at 70-100 deg was painted open-eye context in the profile skin shells: a zero-area closed-lid skin shell expanded by blink; in-between morph targets must be (1-w)*delta or the lid line overshoots. A far-eye lid corner jutting past the outline at 45-60 deg: yaw-gated squash morph starting only after the 3/4 card has faded (11-0, 10-0-1). Fading the profile shells' lower edges (cheek band) was below judge visibility.
- Max r17 (ORBIT + EXPRESSIONS round, Opus lead + 6 forks, 2026-12-06; delivered r17n11 = r16l8 + neck fair/normals; work/max_r1/r17): measure with a dense whole-head orbit (r17/orbit.py: yaw 0-100 incl 65/66 x pitch -15/0/+15, 75 shots in ~7 s; strip mode yaw -100..100 step 4) and two fresh tell judges on labelled contact sheets (r17/sheets.py) -> ranked tells. Neck lumps ranked first and were geometry + stored normals (flat render): fairing a band 20-120 mm below the jaw plane + normal smoothing won orbit 21-0-12, drawing 4-0-2; cleaning neck paint at any strength cost front LPIPS (jaw box) instead.
  - Judges' named POPS can be absent: a 0.5-deg sweep across 62-70 deg showed flat frame-to-frame diffs; a per-card hide probe (r17/b/probe.sh) finds the one card that really switches. Thinning/tapering a near-profile brow card toward the drawing's tail LOST 5-21 (judges want the brow dark and crisp; a fading tail reads washed out).
  - Score with r17/score2.py (orbit|stack keys). A p1 judge heavy on one side is NOT bias when the candidate sits on that side in most p1 pairs: check the key's p1_left counts before discarding. Subtle diffs (temple paint lift, ear AO, hair look params, expression weights) gave position-only answers from 2 of 3 judges on every pack: no win; drawing packs with both orders in one folder were answered all-A three times.
  - Expression weights are fitted per shot to LPIPS: any visibly bigger smile (corner puller .18) costs +.0013-.0018 and judges saw no win; Max has no cheek-lift morph and the tongue only opens. Skin-texture smoothing raises LPIPS everywhere (the metric rewards the drawing's grain); q34_r has zero slack at the R temple/ear because the drawing's sideburn is dark exactly there.
- Jade r33 (orbit + expressions round, 2026-12-06): survey first. A dense orbit (yaw 0-100 both sides incl. 65/66, pitch -15/0/+15) + expression sheets + a turntable strip, shown to 2 fresh judges with no hints, gave a ranked tell list in ~2 minutes; the biggest cheap wins were NOT in the face cells: a turtleneck rim modelled INSIDE the neck skin (the visible edge was the jagged skin/fabric intersection; push the garment rim >= 2.5 mm outside the skin for every expression key: 24/24 x2) and a review/metric shot whose camera was solved from landmarks alone (3/4 smile stuck at yaw -4 vs the drawing's 21, so the gaze solve turned the eyes 32 deg: side-eye). Solve expression cameras as the neutral-vs-expression landmark delta added to the fitted neutral camera.
- Judge scale can flip a verdict. Sideburn strand coverage replacing an alpha-to-coverage stipple won 24/26 x2 at ~3x side-by-side and LOST every sideburn state at 2.1x stacked ("hard strands with skin gaps"); adding a solid dark core under the strands won 24/24 at both scales. Judge look changes on fine hair at two zooms.
- Lowering the jacket 28 mm (drawn profiles show a longer neck) won 28/28 on head-and-shoulders crops but lost the metric-framing whole-head pack (the collar now cut by the frame read as shards) and the 2x orbit pack (new pale blocks at the collar top): the drawings disagree on collar height by view (3/4 drawings keep it high). Judge body/garment moves in the metric framing too.
- Profile-gated (|camera yaw| 40-75) jaw morphs, drawn-tone jaw gain, nose-side cheek rounding and cheek-blotch flattening all moved profile/orbit numbers the right way and kept front/3/4 pixel-identical, but judges could not see them (all splits, or every pick on one side = position bias). A tightened throat corner reads as a kink: never pull an outline tighter than the mesh density can curve.
- Lean clones that HARD-LINK build/TAG_base.npz share it with every sibling tag: an in-place np.savez on the clone rewrites the original. Copy the npz in clone scripts.
- Grey shards at open-mouth corners can be the LATERAL upper teeth seen from below, not the cavity or gum cards: probe by pushing each teeth set out of the open keys; lifting the upper teeth at |x| 9-16 mm by 2.5 mm in sing/surprised only removed them and tapered the teeth row like the drawing (11/16 x2, Jade r33m4).
- A fork you can't see in ps may still be alive: subagents are not OS processes. Before relaunching a 'dead' fork, check its files are not still changing (ls --time-style +%H:%M a minute apart) and ask the coordinator; two forks on one tag prefix deleted each other's builds. Never rm with a glob on a shared tag prefix.
- An open cap/hat shell drawn back-face-culled lets the background show through as white holes and specks between the hair and the brim. Drawing it double-sided with darkened back faces (look-only shader swap) fixes it: Charlie 5-0 and 5-0, no other pixels changed. Painting the brim underside a flat lining colour lost to re-darkening the existing texture (5-2, 7-0): judges want the hair to fill up to the brim, not a visible lining band.
- Read a split pack per view before rejecting it: Charlie cap p18c10 was 6-7 overall but 4/4 on every view, winning the front/below views (hole fill) and losing the back/side views (a texture stain lift that read as a pale band). Judging only the winning part (p18c08) gave a clean 5-0.
- Smoothing a neck with gated shape keys won once (Taubin, normal-only displacement, zero at scored cameras: 6-0, 5-0). A second pass that added tangential motion, smoothed custom normals and moved the nape seam lost 0-7 twice: it made a jagged notch at the collar and a crease. Stop after the first clean win.
- Max r18 (Jade-approved items, Opus lead + 5 forks, 2026-12-06; delivered r18x5 = r17n11 + crown + mouth shelf + sideburn; whole head 17-0-58, 39/39; work/max_r1/r18).
  - A region win is not a whole-head win: a sideburn that won temple crops 36-0 and the drawing 12-0 lost the merge's whole-head orbit 12-54-9 ('flat black cut-out wedge'), and long thin locks won crops but lost whole head 0-39 ('dangly strands'). Crops and drawing packs always reward MORE hair; judge every new hair element on the whole dense orbit too.
  - A wide flat lock with one flow direction gets no sheen under a camera-relative key: split new hair into 2-3 rounded locks (normals rolled ~0.9 rad across), run lock t 0..1 so the stock tip fade applies; add it as its own mesh node on the hair material and append its tris to the metric's hair mask (base.npz) too.
  - Removing stray hair cards can expose the inner mass shell at grazing angles (merge lost the back crown 'helmet slab'); keep cards that lie over the shell, and fade any shell lift by dot(n,v) so it fills holes face-on but stays dark near the outline.
  - A dark slit between overhanging lips seen from below closes with a separate 'contact shelf' strip skinned and morphed with the upper lip only (UV/normal taken from the lip front just above the edge): LPIPS flat, sing untouched, 14-0-5.
  - Before reshaping a 'long jaw / V chin', measure the drawn contour column by column: Max's matched within 1-2 px; the tell was a notched, hard chin edge. Also check that the metric's geometry file follows your tails (Max's base.npz still linked r13's, so skin IoU had ignored every POSITION tail since).
  - Judges punish an extra kink in the neck line more than a silhouette a few mm off the drawing; GLB-level subdivision must also update sparse morph accessors (else shards when the mouth opens).
  - A judge that picks one side on > 90 % is discarded and re-run with 'write the difference and where first; global tone offsets are not a reason': the re-run gave 73-2 with a named, consistent tell.
- Charlie cover 19 (Astra eye hand-over aE19, delivered as p19e3): a candidate that bundles a fix with a timing change can win every close-up and still lose the whole head. aE19 won stills 18-0 twice, motion strips 18-0 and 17-1, and 2x hand-over crops 26-11. It still lost the whole-head pack 19-21, because Astra had also eased the fringe trim over 16 deg, and that left floating curl shards and a smeared brow at 62-80 deg. Diffing the look against the pin showed two extra keys. Putting both back to the pin values (fringe-lift timing and brow fade) won the whole head 26-7 and the hand-over 32-5. Always judge the whole head too, and diff the other agent's look against the pin, key by key. Astra's motion .webp loops are animated: judges see only the first frame, so give them static 16-frame grids. Split packs (p1/p2, sides swapped, one judge each; tmp/p19/splitpack.py + score.py) gave usable answers on full-head 640 views.
- Small view-gated edits next to a big fix tend to land below judge visibility. An R-only cheek-shell feather that was 4/4 on its R crops in a mixed pack came out 0-0-18-split here. A collar-seam push-out won the profiles but lost 60-80 deg ('dark rim tab'), and gating it to profile only gave 2-3-23. Stop after one invisible re-try.
- Jade r34 lessons: (1) Pixel-diff two builds only from renders made in the SAME shot order: a different run order gave a false 118k-px diff on the first shot after settle. (2) When the A/B difference is near-invisible, fresh judges collapse onto one position (7 of 8 judges 100 % 'B' with invented reasons, e.g. 'smoother skin' on identical skin): the >70 % discard rule is what saves you; treat that as 'invisible', not as a result. (3) A tone fix can win 2x crops and lose whole head: a lid shadow on the eye white won 38-0 at 2x but the whole-head judge called it a grey AO smudge (the drawing's whites are clean). Always run the whole-framing pack before delivering. (4) Before tuning an Astra look key, check it still does anything: aJ21's spatial hand-over ignores side_yaw_deg/side_blend (timing baked in its textures).
- Charlie cover 20 (Astra aR12 right-ear remodel, NOT delivered): an ear can win every close-up and lose the whole head. aR12 (tragus, concha, branched antihelix, closed back) won Astra's pack 30-0, a 2x ear orbit 36-0 and LPIPS (q34_r .0490->.0418, prof_r .0773->.0726), but whole-head 640 views went 0-29-1 to the pin with two balanced judges: at head scale the many small folds read as a blotchy/muddy bowl, the ear reads wider and more saturated than the skin, plus a pale lobe-cheek seam, a white sliver at the helix top (background between rim and hair at R020-030) and dark streaks on the back edge. Always judge an ear remodel at whole-head scale too; at that size one clean dark concha + clear rim beats anatomical detail.
- Agents run out of context on long rounds: make them write a handoff line to the checkpoint, then start a fresh agent.
- Jade r22 FINAL n5 (2026-12-05; nose, 3/4 eyes, open mouths, neck/tragus merged; work/jade_r15/final23.sh): 39/39, front .028, 3/4 .051/.051, sing/surprised .054/.053.
  Judges 232/232 on the merge but less sure (eyes 76/74, open mouths 93); a second nose 8x judge on the final got 12/18 (took the drawing for the render in all right 3/4 pairs).
- A "texture seam" can be geometry (Jade's philtrum seam = a 4 mm trench, under-wing ticks = collapsed nostril-pit fans): section the mesh before building UV islands; also
  check island-border gutters/bleed (Charlie: per-quad atlas tiles without a gutter streaked every edge; work/charlie_r1/tools/atlasgutter.py).
- Dump what the eye cards carry: Jade's 3/4 cards held the whole drawn sclera and a third of the iris. Fix = card hole on the drawn limbus + a view-angle uv warp on the
  eyeball texture (iriswarp23.py, zero at the front) so the foreshortened iris lands on the drawn one. The warp lives in the Godot shader + look json, not in the glb.
- Open mouths: CC0 library jaw (Blender Studio Human Base Meshes, "Jaw - Stylized") beat hand-tuned teeth in one step; what remains is shading (faceted cavity, grey teeth).
- Forks may be unable to spawn judges: the lead runs all blind judges on the merged build. Judge confidence varies run to run: compare tells and by-eye sheets too.

- Merging region branches (Jade r20): give every branch its own env switch and freeze shared data files per merge (a branch kept rewriting a zone file the others read).
  A reported clash may already be gone: re-test it on the branches' final recipes before fixing it.
- Shared shaders are live for every agent's renders: one agent's shader experiment broke another's final scores for five minutes (Godot: a vertex() that writes POSITION
  must write it for every vertex). Re-render baseline and candidate after any shared shader change; keep a known-good copy.
- An opaque eye card hides the eyeball, so every gaze solved under it is unconstrained (Jade's expression shots: yaw 10-17 deg off the neutral gaze). Once real eyeballs
  show through the cards, re-use the neutral gaze for expressions and damp fitted lid motion in expression keys (tools/eyekeys20.py), or the eyeball pokes through the card.
- Old finish scripts rot: Jade's finish.sh still ran a pre-r16 solve that overwrote the expression shots (looked like a broken blink to two agents). Score expressions
  with the shots the current keys were built for.
- Jade r20 FINAL b1 (merge of eyes, mouth, skin, open mouths; hair h12): front LPIPS .046, 3/4 .059/.066, 37/39 cells, judges 166/166 still pick the render.

- Jade r25 FINAL r25dA (2026-12-05; hair hm8 side-bang lock + chin top-view rounding + eye ring / second catchlight; work/jade_r15/final23.sh): 39/39, front .028, 3/4 .038/.045,
  profiles .050/.064, sing/surprised .055/.054; judges still pick the render (full 24/24 conf 74; temple 17-18/18). Hair on the skin -> real hair gave the front score back (.041 -> .028).
- A region crop that contains hair moves with every hair swap: diff the crops before blaming a face step. Eye-zoom judges were decided by hair cards at the crop edge in 13-15 of 18 pairs.
- Overlay the projected mesh contour on drawing and render before refitting a contour: a "wrong shape" can be shading outside a correct contour (front chin strip, open-mouth sides),
  with the real form error in another section plane (chin trapezoid was in the top view: a depth-only displacement fixed 3/4 without touching the front outline).
- A softer hair lock is not automatically closer to the drawing (blind A/B with the drawing in the middle tied 15/26: softness cost the thin separate strands). A/B look changes before
  merging; keep camera-yaw-faded hair out of builds that bones will pose.
- A second iris ring can be two causes at once: a lid line baked into the eyeball texture, and the eyeball's limbus showing inside a card's drawn limbus. Check which views really have a
  drawn detail (two catchlights were in one 3/4 view only).
- Jade r26 FINAL r26bA (2026-12-05; hair hm9 + open-mouth corner layer + eye-corner skin + ear repaint + neck tone; work/jade_r15/tmp/r26_lead/a.sh + post.sh): 39/39, front .029, 3/4 .036/.040,
  profiles .048/.069, sing/surprised .058/.057; full-face judges 19, 19, 19 and 24 of 24 over four valid runs (conf 58-65; r25dA 24/24, 74).
- A judge that answers one letter for every pair also invents a consistent left/right difference that is not in the images. Check the pack against its key by measurement (per-half grain and
  saturation vs key, a normally judged pack as control) before blaming pack or model; never count such a run (50 % by construction reads as a pass). Mirror the same pairs for a second judge:
  19/24 and 24/24 came from the same images, so one full-face run carries about 3 pairs of noise.
- A tone fix that exposes a pale flap means the dark band hid a fold: relax the geometry, then paint; bake replacement colour as drawing divided by measured shading, not a gain on dark texels.
- Straight-sided skin patches can be three causes at once: normals smoothed per edge hop across mixed triangle sizes (smooth in millimetres), a hard switch between two texture fills, binary masks.
- Ear lumps and a dark concha pocket can be paint (a cavity term baked into a mask): render the ear in one flat tone first. A faceted ear outline can be the hair mass cutting the ear.
- View-gated drawn eye cards (one card set per turnaround view, faded by camera angle) cause "weirdness only in some views": scan EVERY 5 deg of yaw, 3 pitches, each expression,
  half-blinks and off-drawing gazes (scored views hide it). Jade r27 (Opus, from Astra's diagnosis): (1) two card sets gated by different rules overlapped (3/4 held to yaw 72, profile
  from 53 on a 3D dot) = doubled iris: gate every set on ONE head-relative yaw, one hand-over per pair, narrow blend (0.4 deg), the outgoing set held slightly past the incoming start
  (a gap = both half faded = muted lashes); (2) a card's drawn white / iris ring only fit the 3D eyeball near its own view AND its own drawn gaze (the 3/4 drawings have the eyes
  turned ~10 deg): fade the card's eye opening (an artist-traced aperture mask on the card atlas) past ~40 deg and when gaze differs from the drawn gaze by 3-7 deg (viewer passes
  gaze per shot), keep lashes / lid / skin; use an eroded mask for the gaze case so the drawn white rim hides the eyeball's sclera-band edge, and lift the eyeball's baked grey
  sclera; (3) the closed-lid cards were the only closed-lid paint and faded out by yaw 65 (grey lid in profile blink). All look/shader-only (scored views unchanged); blind judges
  24/24 x2. Debug by rendering each card kind alone (only_kind uniform) before changing anything. Look-json texture uniforms must end in '_tex' or the viewer passes a string and
  the sampler reads white (cost one scoring run).
- Still open (Jade r27): half-blinks break up (open-card lashes do not ride the lid; the lid's hidden texels are grey); needs lashes skinned to the lid margin.

- Max r6 eyes (Opus lead, 2026-12-05; work/max_r1/r6/tools/eyetail.py, a GLB-level tail on top of Astra's orbit diagnosis): 33/39 -> 39/39, 3/4 .072/.071 -> .055/.058, q34_smile .149 -> .064.
  - The plain-glTF browser viewer shows EVERY view-gated card at once when the card atlas repeats in U (drawn profile eyes floated on Max's temples at front view in every delivered build).
    Split the card mesh: gated cards get their own primitive with a clamp sampler and a transparent last atlas column; Godot is unchanged (its shader offsets U itself). Check delivered GLBs in a plain viewer (Blender glTF import works: r6/bl_browser.py).
  - A tent cross-fade between neighbouring drawings ghosts two drawings at once (two cards at ~.56 alpha at yaw +10): hand over half-way with a narrow band (paint_lash hand_mid/hand_w).
  - A "beige eyeball" at 40-85 deg yaw was the socket-lining swatch seen past a globe that does not fill the lid opening, not the eye texture: probe the swatch colour first (paint it to a shadowed sclera tone; cover the profile wedge with drawn skin on the profile cards).
  - Delete cards by atlas region, not by card kind: removing all kind-2 cards also deleted the nose/mouth 3/4 feature cards.
  - Rigid lid/lash cards tear against small expression eye-closure weights (fit_expr put .08-.16 closure into smile/sing although the drawings keep the open eye): drop eye keys from expressions whose drawn eyes are neutral.
  - Per-view 3/4 eye cards solid over the drawn opening (Charlie's EYEREACH_Q34 idea, Astra's draped cards) gave the 3/4 cells; gaze fragility was a pivot 11 mm in front of the sphere centre (Astra).
  - A wrong expression camera can masquerade as a broken mouth (Max q34_smile: fit_expr drifted from the q34 camera; fixed yaw + landmark pre-solve took LPIPS .151 -> .075 and its gaze from -82 deg to sane).
  - metric/run15.py's shared scratch npz races between agents scoring at once (BadZipFile): give each scorer its own scratch file (metric/run15_r6m.py).

- Check view-gated cards on DENSE orbit sheets (1-5 deg steps) at three camera heights, not only the scored views (Max r6 late): the
  scored views were perfect while a 75%-covered grey gap sat at +-10 deg (two half-faded cards), the profile card vanished whenever the
  camera pitched (its fade used the full 3D dot, not the horizontal angle) and a 4 deg bare-eyeball window sat before profile. Fix: gate on
  the horizontal angle; make each neighbour card FULL exactly where the other starts fading (per-side hand-over angles, the drawings are
  not symmetric); where two drawings place the eye in different spots (3/4 vs profile), switch with no overlap: a 1 deg gap beats a double eye.

- Max r8 (Opus wave 2, 2026-12-06; build r8m5, work/max_r1/r8/{b,c,e,s,x,merge}): GLB-level tails chain in a fixed order:
  earpaint (texture) -> blink in-betweens (shape keys) -> exprtex/look -> skin tail LAST (it duplicates verts and copies every morph present).
  - In-between blink keys K_qNN (hat weights of K) only play if a driver sets them: godot/blink_driver.gd, called from viewer.gd _set_shapes
    (no q keys = no-op). Draw order decided the design: the lash/card layer draws over the lid cards, so the cards must act as the lid.
    Moving the closed-card hand-over later (.85) lost the c.75 frames; keep it at .75.
  - Frozen triangle ids break after any topology change upstream (the chin subdivision renumbered Body tris): remap by exact vertex positions.
  - Judges answered one letter for every sheet on 1x chin panels (<130 px change) twice; 3x zooms centred on the pixel-diff bbox, each crop in
    both orders and SHUFFLED, gave consistent answers. Same for skin: 27-230 px changes judged at 1x were noise; zoom packs gave 18-6 twice.
  - A fairing/subdivision zone whose border touches the silhouette makes a new notch there (first chin try lost); keep its border well inside.
  - Ear "shards" can be paint plus hair: render flat-grey with hair hidden first (Max's ear mesh was clean; tells were reprojection paint).
  - Exclusive eye-card hand-over: card normals are flat per card, so hand_mid/hand_w can be set by exact maths from 0.25-deg orbit strips.
  - Painting a texel disc magenta in a throwaway GLB tells Body paint from card/mesh layers in one render.

- Max r9 (Opus wave 3, 2026-12-06; build r9m31, work/max_r1/r9/{n,m,e}): start every wave with two fresh full-face judges that NAME and RANK tells; attack the top three in parallel forks, then re-judge the merge (the tells move: under-chin seam and lip corners dropped out, silhouette facets and ears rose).
  - Render with the Body texture flat first (tmp/r9_lead/flat): whatever still shows is cards or geometry. Max's neck streaks, hard under-chin crease and a line under the lower lip were VERTEX NORMALS (the chin edge turned 90 deg in 4-6 mm): geodesic normal smoothing (9 mm) below the jaw plane plus a drawing/render ratio bake into the neck won 6-0 and 17-7 where two paint-only tries were invisible. Fade the smoothing zone over 30-40 mm or its border draws a straight shadow edge.
  - Lip-corner "frayed dashes" and cheek "hair strokes" were inner-mouth / fold Body triangles poking through skin and cards, not card texels: prove the layer with UV-coded renders, then push those vertices back until covered over the orbit (8-0, 10-0). Painting them fails (their UVs overlap the outer lip).
  - A pale crescent under the lower lid was a lid card's alpha edge landing under the 3/4 card; fade the card alpha below the rim.
  - Contour fitting/fairing cannot round a faceted sculpted chin rim (V chin or no change); it needs local subdivision, which breaks frozen texel/triangle maps downstream.
  - Low-frequency colour matches and subtle shadow softening drew all-one-letter answers from judges twice: if a mirrored duplicate gets the same letter, the change is below visibility.
  - Judge a moving-part change (eye card hand-over) on stills AND on frame strips: Astra's aw1 removed the 78-80 deg pop (12/12 continuity) but lost the stills 20-3 to added skin patches and a dark band under the moved brow.

- Jade r31 (Opus wave 4, 2026-12-06; look-only r31b1, work/jade_r15/tmp/r31_lead/apply.sh): near-profile eye socket fixed at look level in minutes.
  - Probe before building geometry: cards off + magenta sclera showed the grey wedge in front of the iris was neither cards nor sclera but an
    older profile term (r28 sl28) darkening the white socket lining to grey. Recolouring it as lid skin (Astra's 'lid-coloured backing' idea,
    as a gain) won 47/50 + 49/50. Check whether an earlier fix is now the artefact before adding sleeves/backings.
  - A 0.8 deg cross-fade between drawings that place the iris in different spots is still visible on a fine yaw strip (0.25 deg): use ~0.05 deg.
  - Mid-blink lash floating above the 3D lid: retune the existing in-between driver table (b29_cv knots) rather than new geometry; check for a
    white sliver above the lash at the hand-over weight (too much push).
  - Judges on full-width two-eye crops split (41/60, 40/60, 17-20 states split); per-eye 2.5x zooms centred low on the diff (lid edge in frame)
    gave 65/72 + 66/72, 0 states lost. Big packs (72) overflow a judge's context: one judge answered 35 pairs from memory. Make judges write
    picks every 8 images (jsonl) and discard any judge that reports memory picks.

- **Keep the judge prompt fixed across covers (2026-12-07).** Charlie cover 22 judged aF11 a win at 70-100 deg; cover 23, re-judging the same pixels with the drawing included and "hair spilling over the ear or eye" named as a flaw, had the pin winning 2-20. Same renders, opposite verdict. Copy the previous cover's judge prompt verbatim (save it next to the pack) and always include the drawing; change criteria only on purpose, and then re-judge the old winner too.

- **Godot renders depend on the shot list (2026-12-07, Max r21).** The same shot rendered inside a different batch list differed by up to 77 levels. Only compare A/B renders produced from identical shot lists; neutrality checks too.
- **Drop near-identical pairs before judging (r21).** Judges shown pairs with almost no visible difference anchor on position (many runs discarded at 70-100% one side this week). Drop pairs below a changed-pixel floor (r21 used <40 px at 640) and report the selection rule.

## Briefing agents
- Hand art-judgement-heavy face/hair rounds to Fable, told they are an expert professional character artist (hair:
  expert stylised game-hair artist). One owner per area; face and hair agents never edit each other's files.
- Brief template: docs/briefs/jade_character_r15_facematch_fable.md. Every brief: goal in Jade's words, refs, canon,
  bar, house rules (Godot window/size/no_focus=true, render --position 7680,2160, GPU lock, never send real photos,
  spend cap, no commits: the coordinator commits), checkpoint file, deliverables (glb + viewer button + review page
  with abswitch flips, version label, newest on top), report format.
- Relay Jade's feedback to the agents verbatim, including praise.

## Live status: Jade (vibesong), updated 2026-12-04
- Work dir work/jade_r15 (fit.sh / build17.sh TAG with HAIRBLEND=..., finish.sh, page/publish.py; metric/run15.py,
  score.py, judge_pairs.py; tools/viewpaint.py, eyepaint.py, sidecard.py, region.py). Checkpoint (read first):
  engine/checkpoints/jade_char_r15.md. Page http://127.0.0.1:8765/jade_char_r15_local/ ; 3D viewer
  http://127.0.0.1:8765/jade_char_local/viewer.html (r15 button = latest build). Page server:
  `python3 -m http.server 8765 --bind 127.0.0.1` from docs/pages.
- Rounds: r13d (start) -> r15 f6 (diff-render fit, 32/39 cells) -> r16 g6 (mouth corners, new hair, expression keys,
  29/39) -> r17 h9 (region work: eye cards, profile paint + profile eye cheat, 34/39; front LPIPS .065) -> r18 i1
  (neck paint; front passes every cell, LPIPS .057; 35/39). Blind judges still pick the render every time (tells: nostril
  slits/philtrum seam, tear duct, lash wedge, outer corner chip, faceted jaw/V chin, ear shards, hard hairline).
- Max (Opus experiment, work/max_r1, engine/checkpoints/max_char_r1.md): r1 m14 in one session = about Jade r15-r16
  (front LPIPS .063, 3/4 .100/.117, judges 46/46). r2 (region authoring) running. Blockout yaws +27.5/-30.8.
- Charlie (work/charlie_r1, engine/checkpoints/charlie_char_r1.md): Opus blockout -> Astra (Codex, full access for GPU)
  from step 3, brief docs/briefs/charlie_character_r1_facematch_astra.md.
- Jade r19 FINAL j7: front LPIPS .046 (every front cell), 3/4 .064/.076, nose holes fixed, hair g20; judges 114/114.
- Jade r18 FINAL j6: front passes every cell (LPIPS .056), 36/39, blink solved (.058); judges still pick the render. r19 next.
- Running (r18): face agent on jaw/chin, hand-placed ear (~15 mm forward), lid rim thickness, nose base, blink; hair
  agent rebuilding hair in work/jade_r15/hair3/ (LOG.md). Spend so far $0.
- Then: expressions (open mouths too small, no teeth), outfit (open collar, black turtleneck), Max and Charlie with the
  same method.
- Jade r23 FINAL q10b (2026-12-05): 39/39, front .027, 3/4 .049/.052, profiles .056/.076 (was .071/.093); judges still pick the render (full 23/24, conf 71).
  Profile 'heavy jaw' was tone, not shape: overlay the outline without hair and render the albedo unlit from the side before sculpting. View-dependent drawn shading
  goes in a view-gated signed vertex term (work/jade_r15/tools/pjtone26.py), re-solved after any side-texture or hair change. Probes that pick landmarks by max/min
  must print them (a nose tip taken for the chin cost 20 minutes). Make judged look effects switchable without a rebuild.
- Jade r27 SHIPPED r27oeB (2026-12-05, Opus): r26bA glb + eye-card look (build/r27oeB_look.json; godot/shaders/paint_lash + paint_eye + viewer.gd gaze/blink per shot): eyes one eye at every yaw / pitch / gaze; scored views unchanged; eye-orbit judges 24/24 x2. Open: half-blinks, ear, jaw/chin (smoothing lost 6/14), open mouth.
