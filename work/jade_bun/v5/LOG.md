# v5 log (fuller face-framing locks, messier back bun; pencils and face = v4 pixels)
- 12-08 setup: v5/in = v4 drawing crops + padded v4 picks as edit bases. Scripts copied/adapted from v4.
- round 1 launched: 7 views x takes a,b (refs: v4 pick, origin crop, paper crop)
- pencil mask: hand-read pencil pieces on v4 grids (pencils.json) -> capsules (pmask.py; half-width 24 px). All v4 yellow/pink/blue pencil pixels above ear-middle fall inside the mask except forehead skin tones (checked on dbg).
- comp.py v5: hard v4 pixels in face core, jacket, pencil mask; round 1 all 14 composited: face_core_changed 0, pencil_changed 0 everywhere.
- round 1 review: profile_l a REJECT (drew a back view; align score 233). Front b fullest (origin-like); profile_r b and back b messiest buns. Others usable.
- round 2 launched: c,d for high_front, q34_l, q34_r, profile_l, profile_r with 4th ref = front b composite (match locks); back c,d with 4th ref = profile_r b (same messy bun).
- picks: front a, high_front c, q34_l d, q34_r c, profile_l d, profile_r d, back c. final.py: face_core_changed 0, pencil_changed 0, jacket 0, extra pencil px 0 in all 7. sheet + audit written.
- seam fix: the wide capsule left straight seams (old v4 hair beside new hair at the pencil ends). pmask2.py -> tight pencil-body mask (in/ptight_*); comp.py keeps v4 pixels exactly in the tight mask and also in the capsule wherever the take painted pencil colours (ghost); new hair elsewhere. Re-composited picks; pencil (tight) changed 0, face core 0.
- NOTES.md v5 section + page v5 section written (ts ).
