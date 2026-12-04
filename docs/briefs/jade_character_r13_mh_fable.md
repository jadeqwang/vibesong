# Brief: Jade 3D character, r13 MakeHuman-base variant (Fable, fresh) — 2026-12-04

Jade's ask: "have another Fable start with the same premise (aiming for the concept art) but start with the MakeHuman base. I wonder if
we'd get better results." This is a head-to-head with r12, which started from a VRoid anime base (hinzka VRoid_V110_Female) reshaped by
script. Your variable: the BASE is MakeHuman (CC0; e.g. MPFB2 for Blender, or the existing MakeHuman head in bakeoff/face_mh).

Read first:
- The r12 brief (same premise, references, canon, deliverables, tool/spend rules, machine rules): docs/briefs/jade_character_r12_fable.md,
  including its addendum: the half-2 concept art (docs/pages/concepts_half2_local/media/*.jpg) is the PRIMARY likeness/style target,
  with Jade's forehead a little bigger (full hair volume, not balding).
- r12's result and log, to learn from (not to copy): docs/pages/jade_char_local (04a/04b), engine/checkpoints/jade_char_r12.md,
  work/jade_r12/godot/out/final_b/sheet.jpg. Coordinator critique of r12: face read younger/simpler than the drawings; flat toon lost cheek
  modelling and smile fullness; hair = stiff hard-edged ribbon clumps; teeth sliver shows with mouth closed.
- Earlier MakeHuman attempt (face-r3/r4, rejected): engine/checkpoints/face_mh_wrap.md. Jade said the SHAPE was OK; she hated the glitchy
  voxel-remnant texture and the jaw-open "missing chin". Don't repeat those: paint the face cleanly, anime style; fix the jaw.

Fair comparison: you MAY reuse r12's outfit (work/jade_r12/outfit/) and skeleton conventions so the comparison isolates head/body base
and face; redo hair if you can beat r12's. Faceit is owned for face shapes. Work in work/jade_r13_mh/ only; don't modify work/jade_r12/.

Deliverable: same render set as r12 (Godot, toon: face front/3-4/side, smile, sing, blink, visemes, turnaround) + a page
docs/pages/jade_char_mh_local (open decisions only; abswitch.js; version label + cache-bust) whose first card is a 3-way side-by-side:
concept art | r12 04b | r13 MakeHuman, same camera framing. Also put the glb at docs/pages/jade_char_local/media/3d/jade_r13mh.glb so
the 3D viewer (docs/pages/jade_char_local/viewer.html) can show it; add a button there for it. Honest verdict: which base is better
and why. $0 unless approved; don't commit; checkpoint engine/checkpoints/jade_char_r13_mh.md.
