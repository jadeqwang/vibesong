# Brief: half-2 concept build, round 12 (queued 2026-12-03 night; starts after the mocap fm3 agent finishes)

Jade's concepts-r2 answers (bottom of docs/decisions.md, 2026-12-03) are all YES. Build them:
1. Room test with the completion rules: puzzles RAISE, music CLEANS, dance COLOURS (Room A, `--look drawn`, native Godot).
2. Model the five stationery bugs (Pin, Clip, Nib, Link, Bulb) as real-material 3D objects against the drawn world; each one's fault
   is a physical stuck object (a classic software bug), NO labels. Skin-swap onto the existing bug proxies (Quaternius UBC rig).
3. Model the refined Eraser (block shape, sleeve, size) in real materials.
4. Crowd = the rest of the string of lights. Desk shows at the edges only: the two books, plus the stage readable as a tape roll.
Read first: docs/handoff_2026-12-03_round11.md, docs/art_direction_half2_brief.md, docs/art_direction_half2_world.md (§9, §10),
docs/pages/concepts_half2_local (cards + media = the target look), engine/checkpoints/drawn_look.md.
Rules: the face/character agent (r12) has GPU priority; batch renders in few lock holds. Prefer library models (Poly Haven etc.,
licence + credits in docs/credits_models.md) over hand-modelling where a real object exists. $0 unless approved. Reusable code goes in
playthru. Checkpoint engine/checkpoints/concepts_build_r12.md. Deliverable: 540p clips + stills on a new page version (open decisions
only). Don't commit.
