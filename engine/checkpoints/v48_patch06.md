# v48_patch06 checkpoint (2026-10-22) — Jade: "06=v4.7 but fix the weird floatiness of the arm patch"
## STATE: DONE, idle. $0. Nothing running.
- paper_inserts.js CARDS_V47.p06 = 'v47p' (LIVE) -> media/cutscenes/paper_0223/paper_0223_v47p.mp4; 'v47' = the v4.7 patch (paper_0223_v47.mp4, untouched).
  Same take + timing as v4.7 (v47_06b_cur2 upscale, S0 143.025, lag −0.09, window 143.40-146.197); frames outside the patch identical (mean diff 0.7 = encode noise).
  Backup engine/out/bak_v48/v48_patch06/paper_inserts.js.pre. node --check OK.
## Diagnosis (v4.7, pb_patchtrack47)
Rigid, always-upright round disc (scale 1.0, rot 0 every frame), pasted ~15% larger than the drawn label and template-matched + median/mean smoothed:
it never rotates with the arm (the drawn label's text tilts 17° -> 34° as she lowers it), never foreshortens (the label becomes an oval), its rim
hangs past the label over the orange band, flat lighting, hard edge, and during the hand pass it was just hidden (garbled label shows by the fingers).
## Fix: NEW tools/cutscenes/pb_sewn48.py
Pose from the drawn label itself every frame: keyframe-chained ECC affine registration of the label+ring (median cc .98; re-keyed when the label is
redrawn, re-anchored on the label's own ring fit + text-rotation match where ECC drops, e.g. after the hand); rest pose at frame 0 = ring inner
ellipse (x1.25 = the asset's ring lands on the drawn ring, so it covers exactly) + text rotation 17.4° (asset text matched to the drawn strokes).
Smoothing only centred median 3 + Gaussian 0.7 frames (no lag). Sleeve shading = low-passed light of the drawn label relative to its median
(0.88-1.04), paper grain, 0.45 px soften, ~1 px alpha edge; occluders (hand, pencil) = any colour that can't be label white / ink / orange band,
masked (no fades). Output media/cutscenes/_work/v48/patch06/v47_up_sewn.mp4 (77 fr, 24 fps) -> pb_slot -> paper_0223_v47p.mp4.
Tracks kept: media/cutscenes/_work/v48/patch06/track_{ecc,rot}.json.
## Other cards (3x crops, engine/out/review/v48/v48_patch06/check_05_outro.jpg)
05 t1 (pb_trio47_patch, ellipse-tracked): sits on the band and foreshortens with the arm; no float. Minor: last ~10 frames the squashed patch sits right on the
sleeve silhouette edge. Outro jacket (pb_spread47_jacket, label-following + arm rotation): stays on the band, follows; no float. Not changed.
## Review
Clips engine/out/review/v48/v48_patch06/06_v47_old.mp4 (shadow tree, p06 'v47') and 06_v47p_new.mp4 (live tree), 540p + audio 141.5-148, exit 0, 0 page errors.
Strip engine/out/review/v48/v48_patch06/strip_old_vs_new.jpg (12 frames, ~3x). Page src docs/pages/v48_patch06/ (new / v4.7, loop 143.2-146.4,
Copy "v4.8 patch 06: …"), 1.7 MB, NOT published: pass index.html + v/06_v47p_new.mp4, v/06_v47_old.mp4, v/strip.jpg.
## ROUND 2 (Jade: "floats over hair; part of the disc should become invisible and face away from the camera") — IN PROGRESS
- B probes SUBMITTED (video edit, then composite only the sleeve region): pruna/p-video-replace (~$0.15) + runwayml/aleph-2 (~$1.08), 720p of the v4.7 upscale
  (media/cutscenes/_work/v48/patch06/b_src720.mp4). ids _work/v48/patch06/jobs.txt; wait log wait.log. Both failed on 10-19 (aleph creds, pvr 7003 on video data URIs).
- A (cylinder decal + hair matte): building tools/cutscenes/pb_cyl48.py.
## ROUND 2 DONE (10-22 16:05). Spend $0 (both B probes errored upstream, unbilled). Live unchanged: p06 'v47p'.
- B (video edit): pruna/p-video-replace -> "7003 User Input Error" again; runwayml/aleph-2 -> "2047 Invalid User Credentials" again (same as 10-19). Not usable; no keyframe/image-edit
  fallback attempted (different method, flicker risk). Specs media/gen/specs/v48_patch06_{pvr1,aleph1}.json.
- A (cylinder): NEW tools/cutscenes/pb_cyl48.py IN TRACK_DIR OUT [--rfac=1.35]. Per frame: label pose from pb_sewn48 tracks (track_ecc.json/track_rot.json);
  the arm's outer silhouette next to the label (thin dark outline strokes, RANSAC, constrained to the outer side) = axis direction + limb; R = 1.35 x the
  patch's true (axial) radius; sin(theta_c) = (R - d_out)/R (d_out ~38 px, theta_c ~16-26 deg); decal rendered by inverse cylinder mapping (front surface
  only, squashes toward the limb), light limb darkening normalised at the centre; old label erased by radial extension (band/jacket/outline continue
  across the gap); lighting from the jacket just outside the label; grain borrowed from the jacket; white level matched to the jacket (227 vs 233);
  matte = dark strokes connected to the dark mass outside the label (hair, outline) + their continuation across the drawn ring, plus hand/pencil colour.
  Silhouette found 75/77 frames. Slot media/cutscenes/paper_0223/paper_0223_v47c.mp4 (switch value 'v47c'; not live).
  Finding: on this take the drawn label sits ~38 px from the limb with a ~41 px radius, so on a plausible arm the decal compresses on the limb side but
  never wraps fully out of view; the visible gains are hair/outline staying on top and no overhang past the edge.
- My call: A is better than 'v47p' on hair and the edge but the difference is modest at card size -> NOT switched live; Jade decides.
- Review: engine/out/review/v48/v48_patch06/06_v47c_cyl.mp4 (shadow tree, 540p + audio 141.5-148, exit 0, 0 page errors); strips strip_v47c.jpg,
  strip_r2.jpg (rows cylinder / sewn / v4.7, 12 frames incl. the hand pass and the hair-contact frames); zooms zoom_raw_cyl.jpg, hair_zoom.jpg.
- Page docs/pages/v48_patch06/ updated in place (cylinder / sewn / v4.7 + strip2 + a line on B). Republish: pass index.html, v/06_v47c_cyl.mp4,
  v/06_v47p_new.mp4, v/06_v47_old.mp4, v/strip2.jpg; null v/strip.jpg.
## ROUND 3 DONE (10-22). Spend $0. Live unchanged: p06 'v47p'.
- C (label-shaped): NEW tools/cutscenes/pb_label48.py IN TRACK_DIR OUT (TRACK_DIR = track_ecc/track_rot from pb_sewn48 + cyl_pose.json from pb_cyl48, kept in
  media/cutscenes/_work/v48/patch06/). Per frame the label's visible interior = white px inside its own drawn ring (component nearest the centre, holes filled);
  the whole text field inside the ring (minus hair/outline/hand/pencil mattes) is cleared with the label's own white (normalised blur) + borrowed grain; "1420 MHz"
  strokes from inputs/sleeve_patch_1420MHz.png mapped on the arm cylinder (pb_cyl48 pose), clipped to the visible interior, ink = the ring's darkest fifth.
  The drawn ring/half-circle/hair/hand are never touched; frames where the hand hides the label (~u27-30, u75-76) are left as drawn.
  Slot media/cutscenes/paper_0223/paper_0223_v47l.mp4 (switch 'v47l', not live). Clip engine/out/review/v48/v48_patch06/06_v47l_label.mp4 (shadow tree, exit 0, 0 page errors).
  Known nit: a few pale specks at the ring's inner edge on 1-2 frames (144.67).
- D (generative): grok-imagine-video edit = unsupported on this ZDR account (needs output.upload_url presigned PUT; gen.py refuses); flux-3-video v2v only CONTINUES a clip
  (start_video -> new frames after it), no edit mode -> not applicable; gemini-omni-flash / -1.1-flash: schema OK (video + reference_images + text), est $1.50/s ->
  $4.8-7.5 per try at 3.2 s (gen.py assumes 5 s) vs a $6 round cap -> NOT submitted. Specs media/gen/specs/v48_patch06_{omni1,omni11,grok1}.json.
- Coordinator recommendation: C (label) is best on the strips: it keeps the drawing's own label, so shape/half-circle/hair always agree; switch p06 -> 'v47l' if Jade agrees.
- Strip engine/out/review/v48/v48_patch06/strip_r3.jpg (rows label / cylinder / sewn / v4.7). Page docs/pages/v48_patch06/ updated: pass index.html, v/06_v47l_label.mp4,
  v/06_v47c_cyl.mp4, v/06_v47p_new.mp4, v/06_v47_old.mp4, v/strip3.jpg; null v/strip2.jpg (and v/strip.jpg if still published).
## ROUND 4 DONE (10-22). $0. 'v47l' is now LIVE (paper_inserts.js CARDS_V47.p06 = 'v47l'; 'v47p' restores; backup engine/out/bak_v48/v48_patch06/paper_inserts.js.pre_v47l).
- Jade: "trim some of the white space around it so that the original black ring is not blocked". pb_label48.py r4 (r3 backup engine/out/bak_v48/v48_patch06/pb_label48.py.r3):
  writable region = convex hull of the label's white interior (old text strokes touching the ring left bays the hole-fill missed), eroded --erode=3 px inside
  the ring's inner edge, minus hair/hand mattes; any dark px outside that core (the ring, hair) is never written; feathered write mask; text --tscale=0.9.
  The r3 overspill (rr<0.80 of the tracked ellipse) and the pale specks at 144.67 are gone.
- Slot paper_0223_v47l.mp4 rebuilt in place (r3 kept as paper_0223_v47l_r3.mp4). Clip engine/out/review/v48/v48_patch06/06_v47l_label.mp4 (shadow tree, exit 0,
  0 page errors; r3 clip kept as 06_v47l_label_r3.mp4). Strip r3 vs r4: strip_label_r3_vs_r4.jpg.
- Page docs/pages/v48_patch06/ updated: label marked live, strip4.jpg. Republish: pass index.html, v/06_v47l_label.mp4, v/strip4.jpg (others unchanged:
  v/06_v47c_cyl.mp4, v/06_v47p_new.mp4, v/06_v47_old.mp4); null v/strip3.jpg (and v/strip2.jpg, v/strip.jpg if still published).
## ROUND 5 DONE (10-22). $0. Live stays 'v47l' (rebuilt in place; r4 kept as media/cutscenes/paper_0223/paper_0223_v47l_r4.mp4; tool backup engine/out/bak_v48/v48_patch06/pb_label48.py.r4).
- Jade: "trim a little bit more white so that the white doesn't directly cut into the orange stripe and we can see the original black border".
- pb_label48.py r5: write mask = label interior (convex hull of the label's white incl. enclosed white pockets between old strokes and the ring, computed on
  the unclipped white so the jacket never counts) at >= --margin=5 px from the barrier (bright orange V>=130; the drawn border = dark strokes reaching
  outside the hull, only its <=3 px edge band; hair matte only at the edge; hand/pencil by saturated colour), feathered inward only (0 at 5 px -> 1 at 6.5).
  Old-text stubs inside the margin band are painted out with label white only, >= 2 px from the border and >= 5 px from orange. Text --tscale=0.82.
  Bugs fixed on the way: dark ink read as 'orange' (hue 4-24, high S at low V), grey anti-aliasing read as a colour occluder, hair matte swallowed old text.
- Proof (exact, pre-encode, from --debug proof_*.npz): engine/out/review/v48/v48_patch06/r5_changed_px.jpg (143.5 / 144.7 / 145.5: original | new | red = changed):
  changed px on orange 0 / 0 / 0, on border 0 / 0 / 0; min distance to orange 5.0 / 5.2 / 5.4 px, to the border 2.0 px (stub paint-out only).
- Clip engine/out/review/v48/v48_patch06/06_v47l_label.mp4 (shadow tree, exit 0, 0 page errors; r4 clip = 06_v47l_label_r4.mp4). Strip strip_label_r4_vs_r5.jpg (rows labelled).
- Page docs/pages/v48_patch06/: header rewritten ("round 5", what changed, proof image), rows "label (round 5, live)" / "cylinder (round 2)" / "sewn disc (round 1)" / "v4.7 original".
  Pass: index.html, v/06_v47l_label.mp4, v/strip5.jpg, v/proof5.jpg (unchanged: v/06_v47c_cyl.mp4, v/06_v47p_new.mp4, v/06_v47_old.mp4).
  Null: v/strip4.jpg (and v/strip3.jpg, v/strip2.jpg, v/strip.jpg if any are still published).
- 10-22 17:28 Jade approved r5 ('good, this works'). DONE.
