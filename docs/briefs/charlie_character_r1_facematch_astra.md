# Brief: Charlie face match r1 (GPT-6.2-Astra, 2026-12-05)

You are an expert professional character artist (games/animation, stylised-realistic "Pixar-anime" faces) with the
technical-artist skills to build your own tools. You are part of a heterogeneous team: Fable agents are on Jade, Opus 5.5
agents on Max, you on Charlie, all working from the same method. This is not a benchmark: share what you learn (write it
in your checkpoint and REPORT.md so the others can use it), and use what they've learned (below, and in their checkpoints).

## Goal
A rigged real-time game model of Charlie whose face is indistinguishable (within a percent or two) from his approved
turnaround: assets/concepts/charlie_turn_r1/ (read its README: dark curls under a beige newsboy cap, gentle soft half-smile;
head_front_nocap.png shows him hatless; the game needs both, `hat` on/off). Outfit is out of scope this round.
Face first, then hair/cap.

## Where you start
Stage 1 (blockout) is done by an Opus agent: read work/charlie_r1/HANDOFF.md and engine/checkpoints/charlie_char_r1.md.
You continue in work/charlie_r1/ from step 3 of the method.

## Method: follow the playbook
Read docs/character_face_match_skill.md in full: it is the method that is working for Jade and Max. Wrap a MakeHuman base
(male) onto the blockout -> define the bar BEFORE optimising (same bar numbers as Jade's) and the reference floor -> solve
cameras -> differentiable-render fit of geometry + texture with the same shading model in Godot -> then hand-author, one
zoomed region at a time, region score + region blind judge + full-face regression -> hair/cap as its own job ->
expressions last. Reuse code by COPYING it into work/charlie_r1 (never edit Jade's or Max's files):
- Wrap: work/jade_r13_mh/tools_d/ (wrap.py etc.), base builder work/jade_r13_mh/tools/build_base.py (MPFB).
- Fit/metric/judge/page: work/jade_r15/ (fit.sh, build17.sh, tools/, metric/, page/; engine/checkpoints/jade_char_r15.md
  explains each). Max's adapted copy: work/max_r1/ (mbuild.sh etc.; engine/checkpoints/max_char_r1.md) is the closest
  template (male MakeHuman, same pipeline) and has lessons (profile drawings vs front disagreement, lips box).
- Blind judge: Jade's pipeline uses a fresh vision model shown shuffled ref/render crops. Use a fresh Codex/vision
  sub-session (or your own image viewing with no access to labels) in the same way; describe how you did it.

## GPU priority: Jade first, then Max
Fable (Jade) and Opus (Max) agents use the same RTX 3090 and have priority.
- Every GPU job takes the lock (flock /tmp/vibesong-gpu.lock; godot/render.sh may take it itself: don't double-wrap) and
  holds it briefly: split long torch fits into chunks of a few minutes, checkpoint between chunks, release between chunks.
  Run torch/Godot with `nice -n 10`. If nvidia-smi shows other jobs using most of the memory, wait.

## House rules
- You run without a sandbox. Work only in work/charlie_r1/ (plus your page and the viewer button below). No deletes or
  edits outside those. No git commits (the coordinator commits). No system package installs; Python deps go in a venv
  under work/charlie_r1/.venv (or reuse work/jade_r15's venv read-only).
- fal.ai: up to $5 this round (key in ~/.config/fal/env, never print it); stop and report before more. Keep a ledger.
- NEVER send real photos anywhere (inputs/rna_band*, inputs/charlie_youtube_interview.png, jade_src/photos, Sheet_*).
  They may be looked at locally as hair reference only.
- Godot: every project.godot has window/size/no_focus=true; render with --position 7680,2160.
- Checkpoint engine/checkpoints/charlie_char_r1.md: a dated line at every milestone; if your context runs low, write a
  handoff line (build recipe, next step, traps) before stopping.

## Deliverables
1. Metric + written bar + reference floor numbers for Charlie.
2. work/charlie_r1/build/charlie_r1.glb, copied to docs/pages/jade_char_local/media/3d/charlie_r1.glb with a
   "Charlie r1" button in docs/pages/jade_char_local/viewer.html.
3. Review page docs/pages/charlie_char_r1_local/index.html (ref/render flips per view at identical framing, score table,
   judge result, version label charlie-char-r1-2026-12-05a, newest on top, cache-bust).
4. work/charlie_r1/REPORT.md: scores vs bar per view, judge results, what still differs, where the process was hard,
   and any lessons or tool fixes the Jade/Max teams should pick up.

## Learnings from the team so far (read before starting)
- Copied code carries the previous character's constants silently: hand-placed pixel landmarks in wrap.py, UV retouch
  spots in export_fit, the eye/brow ellipse in viewpaint, head-frame offsets in stylize (on Max the male head first landed
  20 cm above the neck). Grep for literals and re-derive them for Charlie before trusting any number.
- Check the metric's masks for Charlie: Max's muted lips emptied the colour lips mask, and the loosened rule then caught the
  reddish inner ear (a fake regression). Max's score.py compares lips only in a box round the reference mouth: reuse it.
- Solve the cameras: the turnaround "3/4" views were ~22 deg yaw for Jade and +27.5/-30.8 for Max, not 40; per-view zoom
  can differ too (Max: front .44, profiles .49-.51), a sign the head proportions are still off.
- Fit stability: with free eyes the fit pushed Max's eyeballs 7 mm forward through the skin and the full-res free-geometry
  stage diverged. Freeze eyes, then run a texture-only full-res stage (Max's fit.sh m4 recipe).
- The fit must back-face-cull like Godot, or hidden lip/lid folds get painted (orange mouth-corner triangles on Jade).
- The photo-fit plateaus on lids, lashes, nostrils, ears, neck and hairline: switch to hand-authoring, one zoomed region at a
  time (Jade's direction), with a region blind judge and a full-face regression check after each region. Jade found the
  profile view was low-hanging fruit; a view-angle-gated drawn profile-eye card fixed iris/sclera colour error 8-22 -> ~1.
- Profile drawings can disagree with the front (Max): profile paint cost Max's front .013 LPIPS; mask it to texels the front
  can't see.
- Eye/lash cards go on the Head bone, not the eye bone (they swung with gaze). Front-projected eye cards break up at 3/4;
  author them per view.
- Ears: the MakeHuman 'ears' vertex group selects the ear exactly (no image-based picking needed). On Jade, every ear move
  failed primary cells because the outline band includes the ear: test before moving.
- Hair: a face-only score can't see bad hair; also report whole-head silhouette IoU. Godot never turned alpha into partial
  coverage until Jade's hair round 2 shader (work/jade_r15/hair3/godot/shaders/film_hair3.gdshader: MSAA alpha-to-coverage,
  no alpha blend); edges only read soft if the layers under them aren't solid. Don't paint hair into the skin texture at the
  hairline (Max r1 forehead streaks). For Charlie's curls under a cap, the cap is the easy part; the curl fringe at the cap
  edge and over the ears is where the judges will look.
- Godot quantises vertex positions (and shape-key targets) inside the mesh's BASE bounding box: closed-eye cards that move
  outside it get clamped/hidden. One transparent triangle widening the box fixed Jade's blink (r18).
- "Shards" under the chin = the MakeHuman tongue root poking through: lift it.
- 3/4 dark wedge beside the iris = eyeball poking through the lids at the corners (hidden from the front only by colour
  baked into the eyeball texture). Fix with lid-rim geometry with thickness, then a clean eyeball texture.
- Nostril folds are in the base topology; relaxing sills or crease paint doesn't fix them: hand-rebuild sills/columella.
- If the drawings disagree on the ear position, keep it and repaint it cleanly; ask Jade which view rules.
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
- Vision judges can have strong left/right position bias (two Sonnet judges answered "B" for all 23 Charlie pairs and read
  drawn freckles as render grain): balance render positions, swap and re-ask, read every pick against the key, and don't
  trust a sub-bar score until it survives a swapped re-run.
- Decal/projection tools must skip hidden (back-facing or inner-lip) triangles, or they leave holes along a parting that
  read as a jagged line (Charlie o797, cull=1). Card faces the shader culls (nape curls) need reversed copies.
- Judge position bias (Charlie cover 8): Sonnet judges answered by position all day; Opus is usually unbiased but once picked B on 9 of 10 sheets. Always use balanced packs (both A/B orders must agree; work/charlie_r1/tmp/o8/abbal.py + abscore.py) and pixel-diff candidates before judging (identical pairs expose a biased judge). LPIPS rewards baked texture marks (painted hair smudges, streaks, seams) that blind judges flag: let judges decide clean-up steps.
- Per-view eye cards need normalised plateau weights (weights sum to 1, e.g. 1-smoothstep(8,18,ang)) plus a pitch-dependent push so the card's iris hole stays on the eyeball iris; a linear tent on horizontal angle alone leaves a double iris at q34_high/low (Charlie p10e05, judges 5/1/1).
- Card blinks need designed in-between keys (25/50/75 %), not one linear key: the linear key tears the lid mid-blink (Charlie p10b21, judges 15/17; profile mid-blink still open).
- Eye cards moved by expression keys against the 3D lid tear the lids in smile/sing: hold the cards in expressions, or move lid and cards together (Charlie p10e07).
- LPIPS rewarded two ear-atlas reprojections that judges rejected 0/6 and 0/8: never adopt ear texture work on LPIPS alone.
- abscore keys are sheet names without ".jpg"; a judge that answers with filenames scores everything TIE. Forks can't spawn judges: the lead judges every pack.
- When a judge round splits by view family, rebuild with only the sub-change that won and prove its renders are pixel-identical to each winner, instead of re-judging (Charlie p10x02).
- If three fresh judges all pick by position, the difference is below what they can see: record "no win" and stop.
- Drawn smile/sing eyelids sit LOWER over the iris, not wider: move the 3D lid skin together with the eye card (Charlie tmp/p10x_cardfollow.py, front_sing .0827 -> .0777); widening scored worse.
- Profile round (cover 15, p15x05): profile drawings put cap/brow/nose tip higher than front/q34; keep the q34 heights. Hide the edge-on 3D lid in profile with a drawn-skin shell; match patch edge tones to the final toned render; never broadly clean the temple hair-shadow imprint.
- Charlie cover 16 (profile brow + chin, delivered p16b; whole head 12-1 / 11-1-1 vs p15x05): to show a drawn brow that the fringe hides in profile, TRIM the hair in the gated views (snap the covering Ringlet verts to the nearest kept vertex of their own lock, shrink a lock toward its top only if the snap is > 8 mm) instead of lifting/stretching it: the stretched lift read as shards and a sawtooth under the brim; rigid per-lock moves left floating clumps, shrink-only left bare scalp. Expect left and right sides to judge differently: judge each side's crops separately and report the split.
- A view-gated chin-corner rounding (vertex offset, lips held at exactly 0) was LPIPS-flat but judges picked it on every profile_l crop; a nose-tip lift always made a ledge at the columella once the mouth was held. Gated changes on separate regions (brow vs chin) compose additively: merge them with the field tool on the other branch's glb and check the LPIPS adds up before judging the merge.
- Position-biased judges still carry signal through the crops they answer the same in both orders: when four judges (three biased) never once pick the baseline consistently, count it, but say so. Asking judges to write the concrete difference and which label has it BEFORE picking gave unbiased runs (A 10/20, 13/26).
- Charlie cover 16 hair clean-up (p16f07 9-0 x2 vs p16b; p16g19 9-0-3 x2 vs p16f07): a 'fleck' judges keep naming can be duplicate locks a trim rule shrank instead of removing: cull fragments under a size/coverage bound. Trim locks by length from the root to just outside the drawn skin zone instead of shrinking them toward their top (shrinking also narrows them and opens gaps). Skin seen between fringe and brim in off-axis profile views is usually hair standing 1-6 cm proud of the skin: pull the scalp shell (a few mm off the skin) forward to the drawn hairline in the gated views instead of adding locks. UV texels shared across seams (cheek crease vs back of the neck) keep the wrong owner in a texel map: grow repaint masks across seams in 3D.
- Charlie cover 16 hair ends (p16h11d, no win): when a candidate makes many small edge changes (ragged vs straight cut hair ends), most Opus judges fall back to position (3 of 4 answered A on 21-23 of 26). Telling a judge the pack is balanced makes it pair the sheets by pixels and forces consistency, so such a run is not an independent check; do not deliver on it alone. Compare whole-head tallies vs the same baseline instead (h11d 13-0 / 11-2 vs g19 13-0 / 12-0-1: no gain).
- Charlie cover 17 (ORBIT + EXPRESSIONS round, delivered p17x01; whole head 16-0 / 13-3 vs p16g19, every scored view identical): a dense orbit (yaw 0-100 both sides incl. hand-overs, pitch -15/0/15, expressions at 0-75 deg, turntable strip; tmp/p17/shots17.py) plus two fresh 'list the tells' judges ranked the work in one pass. An unlit 'lumpy clay' cap is TEXTURE, not geometry: re-project all drawings onto the cap texels (z-buffered, cap colour mask eroded from the outlines) + geometric AO, keep the old seams' fine detail (9-0 x2). Dark gashes/spikes in a brim were hair verts above the brim seen through crevices: snap them into their own locks. A ghost open eye on a closed lid at 70-100 deg was painted open-eye context in the profile skin shells: a zero-area closed-lid skin shell expanded by blink; in-between morph targets must be (1-w)*delta or the lid line overshoots. A far-eye lid corner jutting past the outline at 45-60 deg: yaw-gated squash morph starting only after the 3/4 card has faded (11-0, 10-0-1). Fading the profile shells' lower edges (cheek band) was below judge visibility.
- Cover 18 (12-06): pinned p18x03 = p17x01 + cap brim re-darkened (z11) + gated neck smoothing (x_neck) + lit side-cheek shells (shell_lit) + Astra aM34 sing corners + double-sided cap shell. Lost and not worth retrying as-is: second neck pass (p18n11, collar notch), shell-edge feather (p18m06: wins on the R side 4/4, loses on the L side, where the front-of-ear crack shows; an R-only version may win once Astra is off the eyes), cap texture stain lift at the back rim.
- Charlie cover 19 (Astra eye hand-over aE19, delivered as p19e3): a candidate that bundles a fix with a timing change can win every close-up and still lose the whole head. aE19 won stills 18-0 twice, motion strips 18-0 and 17-1, and 2x hand-over crops 26-11. It still lost the whole-head pack 19-21, because Astra had also eased the fringe trim over 16 deg, and that left floating curl shards and a smeared brow at 62-80 deg. Diffing the look against the pin showed two extra keys. Putting both back to the pin values (fringe-lift timing and brow fade) won the whole head 26-7 and the hand-over 32-5. Always judge the whole head too, and diff the other agent's look against the pin, key by key. Astra's motion .webp loops are animated: judges see only the first frame, so give them static 16-frame grids. Split packs (p1/p2, sides swapped, one judge each; tmp/p19/splitpack.py + score.py) gave usable answers on full-head 640 views.
- Small view-gated edits next to a big fix tend to land below judge visibility. An R-only cheek-shell feather that was 4/4 on its R crops in a mixed pack came out 0-0-18-split here. A collar-seam push-out won the profiles but lost 60-80 deg ('dark rim tab'), and gating it to profile only gave 2-3-23. Stop after one invisible re-try.
- Charlie cover 20 (Astra aR12 right-ear remodel, NOT delivered): an ear can win every close-up and lose the whole head. aR12 (tragus, concha, branched antihelix, closed back) won Astra's pack 30-0, a 2x ear orbit 36-0 and LPIPS (q34_r .0490->.0418, prof_r .0773->.0726), but whole-head 640 views went 0-29-1 to the pin with two balanced judges: at head scale the many small folds read as a blotchy/muddy bowl, the ear reads wider and more saturated than the skin, plus a pale lobe-cheek seam, a white sliver at the helix top (background between rim and hair at R020-030) and dark streaks on the back edge. Always judge an ear remodel at whole-head scale too; at that size one clean dark concha + clear rim beats anatomical detail.
- Don't wrap metric/run15.py or godot/render.sh in the GPU flock: render.sh locks itself (deadlock).
- Long rounds exhaust context: write a handoff line before stopping.

## Jade's decisions (2026-12-05 09:30)
- Freckles: Jade decided 2026-12-06 to match the drawing — add the light freckle speckle (overrides the old no-freckles canon). The .015 grain from Opus cover 4 stays.
- The 3/4 outline check stays as written (no iou_x). Her principle: "hair should be hair and skin should be skin. What
  matters is that it looks good and hair isn't painted onto surface that's supposed to be skin and vice versa." So close
  the 3/4 outline gap with real geometry (skin where the drawing shows skin, hair cards where it shows hair), never by
  painting hair onto skin or skin onto hair.
- Priority now: chin and jaw from profile.
