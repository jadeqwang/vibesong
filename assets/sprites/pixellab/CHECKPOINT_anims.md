# PixelLab first-half animations (started 2026-11-24)
Budget cap 400 gens. Balance at start: 1916 remaining (84 used).
Scripts: tools/sprites/pl_anims/ (sheet.py, zoom.py, down88.py, jade_v4_base.py). Inventory: anim_inventory.md. Manifest: anim_manifest.json.

## Jade base decision
Jade v2a (28b9b22e) departs from canon at 88 px: FOUR pencil ends (both ends of each pencil showing, lower ends hang beside the
head), no headphones, no chest dot, patch unreadable. A block-mode downscale of the 256 px "v3 hi canon" (jade_v4/_work/down/)
was tried and rejected: head too small / face mushy at 88 px next to Max.
DECISION: keep v2a's drawing (Jade likes it), pixel-fix S/E/W/N (tools/sprites/pl_anims/jade_v4_base.py -> jade_v4/_work/base/):
pencils = two short yellow sticks, caps UP in a V (S: pink image-left, blue image-right; N mirrored; E: blue left/pink right;
W: pink left/blue right), lower ends removed; headphone cups w/ orange rims at the neck (band across the nape in N);
pale-blue chest dot; 3x3 b/w patch on her LEFT arm band. Diagonals (SE/SW/NE/NW) are UNFIXED v2a copies (not used in half 1).
New character (v3 import of all 8, 0.25 gen): **Jade v4 a389a7b6-7b2e-483c-adc1-60a71fb6bdb8** "Jade v4 (88 canon fix)".
All Jade anims below are generated on v4, not v2a. v2a untouched.

## Log
- Inventory written (anim_inventory.md). No back views in half 1 -> east (+west where scenes face left) only.
- Engine schema read (engine/checkpoints/art2d_pl.md): entries {hero, old_strip, dir, src, frames, fps, loop, anchor, frame_map}.
- LESSON: template animations redraw the character off-model (Jade loses headphones/pencils; Max template run WEST drops the
  guitar). Use mode v3 (keep_first_frame=false), 4f = 1 gen/dir, 6f = 2 gens/dir, canvas 120-124 px. v3 stays on-model.
- Jade v4: template idle (group 8492205a) + run (3061d6fc) = REJECT (off-model), kept on PixelLab, not in manifest. 7 gens.
- Jade v4 HairDown state: 270ffe66-f890-463e-8536-f526e0120ec0 (jade_v4/HairDown/), 10-15 gens. Good: long loose hair, pencil in each hand.
- Jade v4 idle_v3 group a6d7ccf9 (E/W/S/N 4f, 4 gens); run_v3 group 5beef105 (E/W 6f, 4 gens). QA pending.
- Max: strum E group 5903e89c (6f, 2 gens) usable, windmill weak; power_chord E group 4acdb836 (4f, 1) GOOD;
  jump E/W group 048ae0fd (2); sustain E group 49d2dfb2 (1) queued.
- Charlie: jam E group d93060dc (4f, 1) GOOD; jump E group 7386033b (1) queued.
- QA round 1 (previews/*, montages via tools/sprites/pl_anims/montage.py):
  - Jade v4 idle_v3 E/W GOOD. run_v3 E/W (5beef105) REJECT (walk-up from standing, not a cycle) -> template_action "running" v3: run_ta group 4e6e2464 (E/W, 8f, 4 gens).
  - HairDown run_hairdown (88006ee4) REJECT (same) -> run_hairdown_ta group a951ec65 (E, 8f, 2). sing E (6edd5a72) USABLE: use frames 2,3.
  - Max jump E (048ae0fd) GOOD frames [2,3]; sustain E (49d2dfb2) GOOD [2,3]; read E (baa51609) GOOD [2,3]; dangle E (179d6177) FAIL (just stands) -> retry.
  - Charlie jump E (7386033b) usable [2,3]; hat_throw E (1f591da9) usable [2,3] (erase stray flying cap in f3); read E (62c33c94) usable [2,3].
  - WEST: Max/Charlie west rotations show the guitar edge-on / from the back (dark), west v3 results poor (Charlie hat_throw west
    morphs the guitar; Max template run west has NO guitar). DECISION: no west entries; engine mirrors east. West jobs stopped.
  - Template idles/runs are ~7% smaller than v3 frames (figure 77-79 px vs 83-84) -> redo idle in v3 for Max/Charlie; runs via template_action.
  - Max run_ta group 0cb06d91 (E, 2 gens), Charlie run_ta group 78a28805 (E, 2 gens) queued.
- anim_manifest.json v1 written (15 entries; build: tools/sprites/pl_anims/build_manifest.py + spec.py; final frames in <hero>/strips/<old_strip>/east/).
- Round 2 results (all east; gens in brackets):
  Max: run_ta 0cb06d91 REJECT (guitar mangled; keep template run 0891d5f4, ~7% small); idle_v3 548e1e76 GOOD [1]; dangle 179d6177 + dangle2 fe2e915f FAIL [2];
       dangle_sk f0c2889b (skeleton-v3 hover + right hand up) USABLE [3]; dangle_play 96f88bcb weak/usable [1]; windmill 51343080 queued [1].
  Charlie: run_ta 78a28805 GOOD-usable [2]; idle_v3 c1b26af8 GOOD [1]; hat_pull f1bd56da usable frames 3,4,5 (white motion arcs to clean) [2];
       hat_shield 79942b9b weak (crouch, cap stays on head) [1]; parachute_carry 577a9d51 (skeleton, SOUTH) queued [3]; dangle_sk 21c96929 queued [2].
  Jade v4: run_ta 4e6e2464 GOOD [4]; jump 9f584d98 GOOD frames 2,3 [1]; victory 29b947d1 GOOD frame 2 [1].
  HairDown: run_hairdown_ta a951ec65 GOOD [2]; jump_hairdown b4f273d2 usable 2,3 [1]; drum c1bc4771 usable (3 down, 2 up) [1]; draw d72a6597 usable frame 3 (clean scribbles) [1];
       read 524ddfe4 GOOD 2,3 [1]; draw_graphite 8d444060 GOOD frame 3 [1]; dangle 9b497b23 weak (arm up but standing) [1]; erase 1cd605dd usable 2,3 [1];
       dangle_sk 559425ef queued [3]; sing2 a5d17073 queued [1].
- Next: twin_draw (v4 east start -> HairDown east end frame), pull, clean, attach points, final manifest.
- Round 3: sing2 a5d17073 GOOD (pencil mic) [1]; Jade dangle_sk 559425ef usable [3]; twin_draw ad28a6d6 usable [1]; Max windmill 51343080 weak [1];
  Charlie parachute_carry 577a9d51 (south/front view) usable [3]; Charlie dangle_sk 21c96929 usable [2]; Max run_sk cfb0bebb REJECT (guitar flips between back/front) [3];
  Charlie hat_shield2 73f61710 usable (frames 2,3; frame 1 = hat_throw wind-up) [1].
- FINAL: anim_manifest.json = 38 entries (35 old strips east, 2 Jade west, + extras jade_run_hairdown_cycle, jade_jump_hairdown, charlie_dangle).
  Rebuild: .venv/bin/python tools/sprites/pl_anims/build_manifest.py && .venv/bin/python tools/sprites/pl_anims/attach.py && .venv/bin/python tools/sprites/pl_anims/final_qa.py
  Final frames: <hero>/strips/<old_strip>/<dir>/frame_00N.png. QA sheets: previews/pl_first_half_{jade,max,charlie}.png (red cross = anchor).
- Gens by this task: ~90 of the 400 cap (account 1916 -> 1664.75 includes sibling agents' eraser/tiles jobs).
- Still weak / open: max_strum windmill frame (thin arm), max_dangle_play (no strap, small hop), max_run (template, ~7% smaller figure, guitar bigger than idle),
  charlie_hat_trampoline (stand-in kneel), charlie_parachute_carry (cap on head, no canopy baked), jade_dangle/max_dangle (face behind arm, free-hand point approximate),
  jade_run west (walk-like). Diagonal rotations of Jade v4 are unfixed v2a copies (unused). No north/back strips generated (not drawn in half 1).

## Fix pass (coordinator request, same manifest names overwritten in place) — ~30 gens
- max_run -> run_hold group eb9794ed (skeleton-v3 custom: move run + both hands pinned at rest on the guitar, 6f, 3 gens). Same small natural-wood
  guitar + figure size as idle. GOOD. (run_v3 f78f352b = walk, REJECT, 2 gens.) LESSON: for a held prop, skeleton-v3 `move` + hand poses on every frame.
- max_power_chord / max_jump: cream guitar body recoloured to natural wood in build (spec opt wood=True). Body shows larger only because it is 3/4 view.
- Jade pencil caps: build_manifest.fix_pencils (spec opt pencils='east'|'west') erases generated pencils and redraws two caps-up pencils on every hair-up
  frame: east strips blue left / pink right, west strips pink left / blue right; twin_draw frame 0 only. Check: previews/pl_first_half_jade_pencils.png.
- max_strum frames 3-4 -> windmill_sk group c627be6d (skeleton poses: right arm straight up, then slam crouch; 3 gens). usable (guitar 3/4 in 0-2, edge-on in 3-4).
- max_dangle_play -> dangle_play_sk group b2c35a46 (hover + far hand up, near hand strums; 3 gens); anchor = that fist. usable.
- Charlie NoCap state caa1caca-5ba0-4fa7-9005-5703cfd916b4 (charlie_v3/NoCap/, 10-15 gens): parachute_carry group ba356a34 (south, 3 gens) GOOD, cap off;
  hat_trampoline group d7400dac (east, 1 gen) usable, own kneeling pose frames 2,3.
- attach: charlie_hat_throw frame 0 hand/cap now at the raised cap hand; max_dangle_play grip/feet added; overlay check previews/pl_first_half_attach.png.
- Builder: borrowed frames from another group are re-aligned (ground row + canvas centre) onto the main group's canvas.
- Still weak: max_strum view change between frames 2 and 3; jade_dangle / max_dangle (face behind the arm, free-hand point approximate);
  charlie_hat_pull (no cap on the ground, faint smear on the cap); jade_run west (walk-like); jade_drum narrow stance.

## Hi-res hero props + effects (props_hi/, 2x density drop-ins) — 50 gens
Build: `.venv/bin/python tools/sprites/pl_props/props_hi.py` (then `tools/sprites/pl_props/sheet.py 3` -> previews/props_hi_old_vs_new.png).
Output: assets/sprites/pixellab/props_hi/<name>.png (horizontal strips) + props_manifest.json. Every frame = exactly 2x the old frame
(or 2x the crop core/art2d.js FX cuts), same frame count/order, anchor x2 (bottom row -> 2y+1).
Method: code redraw of the old frame (Scale2x twice -> mode-downsample = smooth 2x; outlines thinned to one fine pixel; cap re-paletted to
Charlie v3's beige tweed ramp + edge light/shade + flecks). For the three big cap props the main shape was then repainted by PixelLab
(edit_image_pro_flash on the code redraw, silhouette kept; raw results in props_hi/_gen/, re-registered to the code blob's bottom-centre;
motion lines stay the code version). boomerang frame 2 came back mirrored -> flipped back in _gen.
- PixelLab-repainted: charlie_prop_parachute (2f, 12 gens), charlie_prop_trampoline (3f, 18), charlie_prop_boomerang (4f, 20).
- Code only: charlie_hat_boomerang (3f), prop_hat_canopy, charlie_prop_hat_stack (both unused in half 1), fx_charlie_hat_pull_cap
  (ground cap: old frame 1's cap, hands keyed out, repeated x3 so it does not jump), fx_max_power_chord_flash, fx_max_sustain_arcs
  (cyan + teal outline), fx_jade_sing_notes, fx_jade_draw_rainbow, fx_jade_draw_graphite (1 px line).
- Hand-built in code at 40x48: prop_page_zitie / tab / spec.
- Not made: no pencil-cursor sprite exists (UI cursor is engine-drawn); eraser crumbs belong to eraser_trial; the cap in Charlie's hand in
  hat_throw frame 0 / hat_shield is already part of the PixelLab hero frames.
- Weak: small caps (hat_boomerang, ground cap) are code redraws without the herringbone weave of the big ones; effects are smoothed + thinned
  versions of the old shapes, not new designs; frame sizes follow the OLD chibi scale, so the canopy/trampoline are sized for the old cast.
