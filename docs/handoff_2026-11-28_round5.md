# Handoff 2026-11-28 (round 5): NEXT SESSION = Charlie's remaining beige hair, nothing else

Read this first. Both repos committed; playthru pushed (CI green). Nothing running. Spend today $0.
Older context: docs/handoff_2026-11-28_round4.md (playthru wiring, native act-3 world, eyeball page).
Machine is SHARED with another Claude session (different music video): GPU/Blender renders via `flock /tmp/vibesong-gpu.lock <cmd>`
after checking `nvidia-smi`; check `df -h /` (it got down to 1.6 GB free today).

## THE TASK (Jade: "have the next session just work on that")
Jade: Charlie's hair is "much improved, but there's still a little bit of beige hair. If you look at his face straight on, you can tell."
Coordinator saw it too on the 'after' turntable (docs/handoff_media/charlie_hair_after_2026-11-28m.jpg, frames 1 and 6 = front 3/4):
- a pale/skin-coloured band across the FOREHEAD under the fringe, with a hard diagonal edge at the temples running up into the hair;
- some fringe locks over the forehead read skin-coloured.
Likely why: round-6 fix (hairzone pass) painted the scalp layer only inside a SIDE-view hairline (temples, sideburn, around/behind ear,
nape). The front/forehead region under the fringe was never in the mask, and the fringe locks may be the scalp-copy faces too.

Do:
1. Render Charlie straight-on (front, +/-15 deg, slight up/down; Blender, 540p and a 2x face crop) + the same in Godot (cap off,
   ~85.0-85.67 trio cam and a front close-up). Make a skin-in-hair heatmap from the FRONT, not just side.
2. Identify which mesh/texels the beige is (scalp-copy layer vs hair mesh vs face mesh/forehead texture with hair-shaped geometry).
3. Fix by script in bakeoff/common/tools/hair_hatless.py (extend `hairzone` with a front hairline, or fix the fringe texels), keeping
   hair SHAPE and FACE exactly as they are (Jade likes both). Must not paint the real forehead skin dark: decide the hairline from
   reference photos inputs/charlie_youtube_interview.png, inputs/rna_band*.png.
4. Rebuild charlie.glb (backup the current one as charlie.pre_haircolor2.glb), install to bakeoff/common/characters/ and
   engine/assets/cast_gltf/charlie_w.glb (+ MANIFEST line; don't run full sync.sh, it overwrites other assets).
5. Show Jade: add a group to docs/pages/eyeball_check_local/ with `review.py add-version` (front close-up before|after, Godot trio
   zoom before|after), bump version. Report the front-view skin-in-hair % before/after.
6. Optionally port the hairzone pass into playthru cast/hair_variants.py (details in engine/checkpoints/charlie_hair_color.md, end).
Log: engine/checkpoints/charlie_hair_color.md (append a "round 2" section with timestamps). Tools from round 6:
bakeoff/common/_work/haircolor/ (hc_render.py turntables, metric.py, hc_hz.py hairzone mask, godot_trio.sh).

## Done this session (rounds 5-6)
- Charlie hair colour v1 (3f509a8): hairzone pass on the scalp layer; skin-in-hair 5.06% -> 0.07% (side-weighted metric), Godot trio 4.3% -> 0%.
  Old glb: charlie.pre_haircolor.glb.
- Godot preset **v8 = v7 + `--feet blend`, now the DEFAULT** (Jade 2026-11-28): blended foot-lock engage/release, contact-height lock,
  soft leg reach. Fixed Jade's 82.31 snap (41 cm -> 2.6 cm max leg step) + her 7 Godot-only pops; QA 2 verdicts changed, both better.
  Default switched in bakeoff/godot/{render,qa}.sh, bakeoff/godot_native/{render_clip,stills}.sh, bakeoff/godot2/presets.json.
  Log engine/checkpoints/feet_pops_v8.md. Native world clip not yet re-rendered with v8.
- playthru pushed (CI green): cb9b346 review.py keeps a page's existing clip if its source was deleted (bug wiped the eyeball page's
  A/B/C clips after scratch cleanup; those are lost, decided anyway), 0f07698 optional feet_ik.blend, b88421a uid.
- Eyeball page docs/pages/eyeball_check_local/ 2026-11-28v. Its clips are gitignored hard links from bakeoff/godot/out/v8 and
  bakeoff/common/_work/{feet_v8,haircolor}; review.py now keeps page copies if those go.

## Parked for later sessions (not next)
See round-4 handoff "Next options": native scene behaviour for 81.367-86.385, native render cost/culling, addon tidy-up, rest of act 3,
Phase 2 addon. v8 open: Jade's placement path vs her clip root motion (v8 hides the 40 cm drift), playthru-runner jump gravity 11.30 vs
WARN 11.28.

## How Jade likes to work (unchanged; see memory dir)
Delegate to background agents, relay conclusions; agents $0 unless approved, checkpoint with timestamps, coordinator commits.
Reviews by watching switchable 540p variants. Deletes outside scratchpad: give her a `! rm ...` line, and check that no page still
needs the files (review pages hard-link gitignored clips).
