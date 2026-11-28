# engine_gltf: glTF cast (bakeoff/common) in OUR three.js engine, 82-86 walk-dance, 2026-11-26
Brief: new opt-in flag loads bakeoff glTF cast + *_song.glb clips (AnimationMixer, song time), root fit like hero.gd, port hero.gd
layers (leg IK clamp/lock, Spring_* chains, Jade flight gravity, guitar holding), QA dump -> bakeoff-pose-v1 -> bakeoff/qa/check.py,
renders show+trio 81.4-86.4, LOCAL page docs/pages/bakeoff_engine_local/ (cur | Godot v2 | engine+glTF). bakeoff/ READ-ONLY.
No commits, no publish, no paid API. Default engine unchanged. Other agents: godot_fix_guitar.md, godot_fix_thigh.md (port when DONE).

## Log
- start: read bakeoff_godot.md, hero.gd, main.gd, dump_engine.mjs, cast_r10.js, turn.js hero loop (fig.apply per hero at ~L583).
- IMPLEMENTED v1 (22:55): src/core/heromodels/cast_gltf.js (GltfHero: clips via AnimationMixer, root fit, jump, leg IK, springs, guitar,
  hat-throw; stateful layers precomputed at 120 Hz), src/scenes/act3/turn_gltf.js (glue: hides r10 meshes, engine hero material + patchPaint),
  turn.js 3 lines (import, setup after mixSetup, gltfApply after the hero loop), render.js passes ?gltf=. Flag: --gltf v1 (with --cast r10
  --pants v1 --walk mix --phys r15). Assets: engine/tools/gltf_cast/sync.sh -> engine/assets/cast_gltf/ (+MANIFEST.txt).
  First stills OK (scratchpad st/a830, a843): root fit dev jade 0.06 / max 0.51 / charlie 0.20 m (= Godot), landing 84.3530.
- QA tools: engine/tools/gltf_cast/dump_gltf.mjs (in-page dumper mirroring dumper.gd: joints 120 Hz, CPU-skinned surface 30 Hz, guitar pts +
  frame pts + guitar_shape + free_windows, hand extra) and qa.sh <tag> (dump -> check.py --to 86.38 -> compare vs godot_v2). Out: out/dev/engine_gltf/qa/.
- v1 QA: foot-lock pops (lock y snapped to rest height; crossfade lock 40 cm). FIX v2: lock x/z only (y = clamped clip ankle), no lock
  during the 0.3 s cross-fade, 0.1 s release ease; arm reach clamp >= 0.55 x arm length (hero.gd wind-up point sits on the shoulder ->
  elbow 179). v2: pops J 0 / M 0 / C 2 (hat-throw hand 84.88), angles PASS, self 0, g_com 11.01, landing 84.3530.
- NOTE (guitar agent): Godot v1/v2 dumps were PRE-IK; corrected Godot baseline = bakeoff/qa/out/godot_v2g.md. Compare vs that.
- Tools: tools/gltf_cast/{closeup.mjs (bone-aimed close-up stills), trio.mjs (copy of motion_r15 trio.mjs), render.sh <tag> (show+trio
  81.4-86.4, mblur 8 / 0.33, + song -> out/dev/engine_gltf/clips/{show,trio}_<tag>.mp4), make_page.py VER tag (LOCAL page)}.
- v2 show clip rendered + looked (fr/show_v2_sheet.png): heroes sit in the world; Jade thigh holes visible (thigh agent's asset).
  Springs range = Godot (Bun2 0.153-0.197 m from HeadTop in both); Jade det 37 vs Godot 7 = surface sampling of pencil tips (static).
- v2 renders DONE: out/dev/engine_gltf/clips/{show,trio}_v2.mp4 (sheets fr/*_v2_sheet.png). Default-engine identity: stills r15 + default
  (83.0/84.3/120.0) pre vs post edits byte-identical (out/dev/engine_gltf/ident/).
- PAGE v1: docs/pages/bakeoff_engine_local/ VER 2026-11-26eg1 (cur | r15_v2 | Godot v2 | engine+glTF; QA table incl godot_v2g).
- 23:05 thigh agent DONE -> sync.sh pulled new jade.glb + jade anims. QA v3 (now incl. g guitar + h mesh sections): thigh solid in close-up
  (cu/sheet_v3_thigh.png). Guitar section FAILs (palm angles, forearm through neck/body, Max R arm straight) = hero.gd v2 logic -> needs the
  guitar agent's port. Guitar agent: first pass in hero.gd (own 2-bone IK, palm frame, torso-frame guitar, strap ribbon, fingers, cap flight).
- 23:20 guitar agent DONE; coordinator: re-pulled all (sync.sh: max/charlie rebuilt holes 0, anims rebaked). PORTED guitar logic ->
  src/core/heromodels/cast_gltf_guitar.js behind ?gltf=v2 (v1 = Godot v2 logic kept): torso-frame guitar + clearance solve vs CPU-skinned
  torso, sway <=2 cm never into belly, palm-frame analytic arm IK + elbow push + wrist limiter + half roll to forearm, chord fingers, strum
  flick, hat-throw IK blend, strap ribbon, cap split (rigid cap held 84.82->release, then engine boomerang hat; hair dome). Snapshot of
  ported hero.gd: out/dev/engine_gltf/port/hero.gd.done (diff vs snap1 = push always on, applied).
  QA g5 (GV=v2 qa.sh g5): guitar_max PASS, guitar_charlie WARN (1 sample 1.8 cm @84.742, same as Godot v3), angles PASS, self 0,
  pops 0/0/1 (Charlie R elbow 10 cm @84.75 = hero.gd whole-step elbow push at hat-throw start; continuous-push attempts made it worse,
  reverted to faithful), mesh h: holes 0 all.
- formation (coordinator: widen if easy): ?gltf=v2 SPREAD offsets (max z+0.22, charlie z-0.10, jade x+0.06 z+0.12 m) full to 84.3, eased out
  by 84.9 (cast_gltf.js SPREAD). QA g7: all character pairs PASS (were jade-charlie FAIL 6 cm, max guitar into Charlie 11 cm);
  guitar_max vs Charlie WARN 2 frames @84.73 (hat throw); guitar_charlie vs charlie.torso capsule FAIL 8.6 cm = same as Godot v3
  (strapped guitar on the body; guitar QA torso_pen PASS). Rendering g7 next (GV=v2 render.sh g7).
- g7 renders DONE: out/dev/engine_gltf/clips/{show,trio}_g7.mp4 (GV=v2); stills fr/{show,trio}_g7_sheet.png, hands cu/sheet_g7_hands.png
  (fretting hands round the necks, picks on strings, strap, cap held 84.9). Identity re-check after v2: byte-identical.
- PAGE v2: docs/pages/bakeoff_engine_local/ VER 2026-11-26eg2: cur | r15_v2 | Godot v2 | Godot v3 | engine+glTF v1 | engine+glTF v2,
  QA tables (summary + guitar). make_page.py 2026-11-26eg2 g7 --qa g7 --godot3 --etag1 v2 --qa1 v3 --notes notes_g7.html. DONE.
