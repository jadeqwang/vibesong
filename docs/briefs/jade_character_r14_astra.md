# Brief: Jade 3D character, r14 (GPT-6.2-Astra via Codex) — 2026-12-04

Jade's ask: give Astra the same task as the two Fables: build Jade as a video-game character, aiming at the half-2 concept art, with the
same tools and image references. You are a third independent attempt; Jade will compare all three.

## The assignment (Jade's words, verbatim, from the original brief)
"Build a video game character model that looks like the anime character reference, judging from not just this still image, but also
the pencil drawings of the same Jade character in this music video. Try to capture her essence. When we look at the 3D face, we should
see Jade. Don't feel like you need to reuse any voxels we've already imported. She's an anime character with curtain bangs, long hair,
and larger-than-typical forehead. She wears baggy pants and a RARE EARTH jacket, and black mock neck crop top under that. Use whatever
tools are best for the job [...] I trust that you have seen what good video game characters look like and can revise accordingly."
Later addendum: the half-2 concept art (docs/pages/concepts_half2_local/media/*.jpg; Jade appears in bugs_d2_3d_with_jade,
battle_stationery_*, world_*, size_chart, stationery_lineup_friends) is "pretty good" and is the PRIMARY likeness/style target; only
correction: Jade's forehead a little bigger, with full hair volume (not balding).

## Read first
- docs/briefs/jade_character_r12_fable.md: the full original brief (references, canon, deliverables, tool and spend rules).
- Canon you must obey: ~/.claude/projects/-home-jade-Documents-vibesong/memory/jade-character-rules.md and 3d-face-direction.md.
- References: inputs/jade_anime.png; assets/sheets/v11/*, assets/sheets/v6/*_v9.png, assets/sheets/party_paper_sheet.png;
  traces ~/Documents/1-music-shipped/orbital-sunrise-video/media/chars/jade_src/jade_trace_*.jpg (drawings only). NEVER use or send
  anything under that folder's photos/, Sheet_*.jpg, or any real photograph of anyone.
- The two previous attempts, to learn from (you may reuse their assets/tools, but you are not bound to their approach):
  r12 VRoid base: docs/pages/jade_char_local (04b), engine/checkpoints/jade_char_r12.md, work/jade_r12/ (outfit in work/jade_r12/outfit/).
  r13 MakeHuman base: docs/pages/jade_char_mh_local, engine/checkpoints/jade_char_r13_mh.md, work/jade_r13_mh/.
  Coordinator critique: r12 read younger/simpler than the drawings, stiff ribbon hair, plain eyes; r13 is softer and more cohesive but
  reads as a generic cute doll (nose almost gone, lips a flat pink band, simple eyes, hair swept back from a very tall forehead with no
  curtain bangs, O/U mouth shapes don't round). Neither yet makes Jade "see Jade".

## Tools available
Blender (path in docs/handoff_2026-12-03_round10.md machine rules), Godot (bakeoff/godot_native, ~/Documents/playthru), repo .venv,
MakeHuman base (bakeoff/face_mh, work/jade_r13_mh), VRoid base (work/jade_r12/dl/hinzka), Faceit (owned), fal.ai key in ~/.config/fal/env
(never print it; ask before more than ~$20), image generation (gpt-image) for concept or texture art. GPU renders: use the GPU lock
(flock) per the machine rules; nothing else is rendering right now.

## Work rules
- Work only in work/jade_r14_astra/ and docs/pages/jade_char_astra_local/; don't modify r12/r13 files.
- Iterate with your own critical eye over several rounds: render, compare to the concept art and the drawings, revise.
- Log timestamped progress to engine/checkpoints/jade_char_r14_astra.md as you go. Don't commit.
- If the sandbox blocks something you need (GPU, network, a path), write the blocker to work/jade_r14_astra/BLOCKED.md and keep going
  with what you can do.

## Deliverable
- A rigged, game-ready glb (humanoid, Mixamo-style bone names like r12 so our retarget can drive it), face shapes (blink, smile, visemes),
  toon/anime shading that works in Godot.
- The same render set as r12/r13 (face front/3-4/side, smile, sing, blink, body turnaround).
- Page docs/pages/jade_char_astra_local/index.html: first card a 4-way side-by-side, all at the same framing: concept art | r12 04b |
  r13 | yours. Copy the r12 and r13 images from their page media folders.
- Copy your glb to docs/pages/jade_char_local/media/3d/jade_r14astra.glb and add an "r14 Astra" button to
  docs/pages/jade_char_local/viewer.html.
- Finish with a short summary in work/jade_r14_astra/REPORT.md: what you built, your honest verdict against r12 and r13, tools to buy if
  any, open problems.
- Every Godot project you create must have window/size/no_focus=true under [display] in project.godot (Jade uses the computer while renders run).
