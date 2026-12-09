# Opus round c7: Charlie body only (start oc5u)

**Result: new build `oc7_final` (tag oc75).** It changes the leg poses in the four turnaround views, tapers the lower jeans at the knee and calf, and pushes the tee forward at the belly. It won 22–0–8 in blind judging against oc5u. Nothing changed above the collar.

- GLB: `tmp/opus_c7/build/oc7_final.glb`
- Turnaround views (per-view poses): `tmp/opus_c7/build/oc7_final_views.json`
- Sheet: `tmp/opus_c7/oc_jade_sheet.jpg`. Top row is the drawing and oc7. Bottom row is outlines: green for the drawing, red for the model, oc5u on the left and oc7 on the right.
- Work and renders: `tmp/opus_c7/body/` (`r_oc75`, `view/`, `scripts/`). Log: `tmp/opus_c7/LOG.md`.
- Intermediate tags: oc71 is the pose refit only; oc72 and oc73 are taper tries; oc74 is the oc73 taper plus a pose refit; oc75 is oc74 plus the tee belly push.

## Main finding: the turnaround legs were in impossible poses
The C4/C5 per-view fits bent the knees along the camera axis, where a straight-on camera can't see it:
- Front view: the left knee was **hyperextended 36°**, sitting 11 cm behind the hip–ankle line.
- Back view: both knees bent **backwards** by 30° and 26°.
- Front right and q34: forward bends of 28–43°.

The skinned jeans bulged and splayed around these knees. That is the "wider, splayed legs" seen on the sheet. The feet also sit 2–6 cm above rest in front, q34 and back (0.10–0.14 m vs 0.079 m in profile). So some knee bend is needed to keep the boots on the drawn feet. That is a leg-length vs camera mismatch I did not touch, because moving the root or cameras would change the head pixels.

Fix (`body/scripts/legfit.py`):
- A CPU silhouette refit of each view's UpLeg (x, y, z) and Leg (x), scored on jeans plus boots for rows ≥ 600.
- Each Foot is counter-rotated so its global orientation stays the same.
- Hyperextension is penalised, so every knee now bends forward: front 43°/43°, q34 25°/29°, back 16°/21°, profile unchanged at 4°/2°.

## Numbers (turnaround px; drawing / oc5u / oc7)

| measure | front | q34 | profile | back |
|---|---|---|---|---|
| legs+boots silhouette IoU (rows ≥ 600) | 1 / .881 / .900 | 1 / .775 / .898 | 1 / .886 / .909 | 1 / .877 / .897 |
| jeans IoU | 1 / .854 / .895 | 1 / .731 / .885 | 1 / .866 / .893 | 1 / .869 / .889 |
| boot IoU | 1 / .834 / .868 | 1 / .880 / .879 | 1 / .850 / .863 | 1 / .846 / **.832 (loss)** |
| boot area px² | 9715 / 10544 / 9922 | 11534 / 11576 / 11574 | 8320 / 7806 / 7992 | 7264 / 6818 / 7595 |
| jeans width at row 740 (L/R) | 64,68 / 74,69 / 68,66 | 64,66 / 71,83 / 61,70 | 75 / 90 / 82 | 67,66 / 69,71 / 65,65 |
| jeans width at row 790 (L/R) | 66,65 / 73,70 / 64,61 | 64,69 / 71,74 / 61,63 | 72 / 84 / 71 | 66,67 / 69,72 / 61,63 |

Jeans taper (`taper.py`; oc73 parameters, kept in oc75):
- Radial shrink toward the shin axis of ×0.87 around the knee, released to ×0.98 at the hem.
- It never comes closer than 6 mm to the body proxy or the boots, checked per angular sector.
- 1,304 of 3,744 vertices move, by at most 12 mm.
- The first try, oc72 (×0.88 all the way down), over-narrowed the ankles (57–61 px vs 65–70 drawn) and was replaced.

Profile torso (`teepush.py`):
- The tee front is pushed forward 8 mm below y = 1.05 m, ramping to 0 by y = 1.13 m. This only moves cloth away from the body.
- Profile front edge x at rows 360/380/…/480: drawing 72/70/68/67/65/63/62; oc5u 73/74/73/71/69/68/66; oc7 71/70/69/66/65/64/62. In short, it was 4–5 px behind the drawing and is now within about 1 px.
- Profile tee IoU went .796 → .811. q34 tee IoU dipped .902 → .900; front was −.0005.

## Items not changed (the numbers did not confirm them)
- **Arms "thin":** perpendicular arm-width profiles match the drawing within about 1 px in front (upper arm 42.5 vs 42), back, and profile (46/40/41/41 vs 44/39/42/41). Only the q34 near upper arm is 4–5 px thin. Refitting the q34 arm pose gained +.019 skin IoU from about a 1° change, and a girth increase would push the other three views past the drawing. Skipped.
- **Hands "large":** fingertip rows match (588–594 vs 587–596). Hand-region skin area is 4,428 vs 4,757 px in front, so the model's hands are *smaller* by area. The difference is pose: the model's fingers are straight and splayed, the drawing's are curled. A shared finger-curl fit (`handfit.py`) gained only +.005 IoU. Skipped. A hand-pose change for the look is a judgement call for Jade, not a silhouette fix.
- **Front tee hem 6 px high:**
  - Across the hem width, front is 491 vs 501 (10 px high). But q34 is about 5 px low (507 vs 502) and back is 4 px low (505 vs 501).
  - Profile, which shows the true front-to-back hem height, matches: front 504 vs 502, back 495 vs 496.
  - So this is a disagreement between the views (cameras), not a hem-geometry error. Any hem drop helps front and hurts q34 and back. C5's 6–8 mm drops also failed ROM `sit`. Not attempted.
- **Profile chest depth:** the chest is still 7–9 px deeper than drawn (121 vs 112 at row 320). Pulling the tee in would go through the body proxy, so it was not done.

## Gates (oc7_final)
- **Head scorer:** canonical scorer 39/39 unmasked and 39/39 garment-masked (`tmp/opus_c7/head/oc7f.score.log`).
- **Head pixels:** all 32 head images (13 portraits, 3 settle frames and their 16 ID renders) are **byte-identical to oc5u, 0 px changed**. The face proof is therefore 0, and is identical to oc5u's log.
- **Turnaround:** 0 changed px above row 300 in all four beauty and ID views. The first changed row is 326 or lower (the collar is at about row 290).
- **ROM:** 0 visible proxy px in all 8 motion poses.
- **Boot pairs:** Jolt boot pairs 0/12. No skin pixels visible on the legs in any turnaround view.
- The ROM montage (`body/view/rom_oc75.jpg`) looks clean, including `sit` and `stride`.

## Blind judges (oc75 vs oc5u, drawing in the middle, sides swapped between readers)

| trial | R1 | R2 | R3 | R4 | total W–L–same |
|---|---|---|---|---|---|
| front full | W | same | W | W | 3–0–1 |
| q34 full | W | same | W | W | 3–0–1 |
| profile full | same | same | W | W | 2–0–2 |
| back full | W | same | W | W | 3–0–1 |
| front legs ×2 | W | W | W | W | 4–0–0 |
| q34 legs ×2 | W | same | W | W | 3–0–1 |
| profile torso ×2 | same | same | W | W | 2–0–2 |
| back legs ×2 (round 2 only) | – | – | W | W | 2–0–0 |
| **total** | 5–0–2 | 1–0–6 | 8–0–0 | 8–0–0 | **22–0–8** |
| byte-identical control | **FAIL (called A)** | same | same | same | 3/4 |

How much to trust this:
- Reader 1 failed its control, so its 5 wins are weak evidence.
- Reader 2 saw almost no difference at figure scale.
- Round 2 readers 3 and 4 passed their controls and preferred oc7 on every trial, mostly calling oc5u "knock-kneed / bowed with flared hems". Reader 3 also checked its calls with pixel diffs.
- No reader preferred oc5u on any trial.
- Files: `tmp/opus_c7/judge/` and `tmp/opus_c7/judge2/` (panels, key.json, votes).

## Open / untested
- Back-view boot IoU fell .846 → .832 and back boot area is now 7,595 vs 7,264 drawn (oc5u was under at 6,818). The old value came from the hyperextended pose; heavier boot weighting in the refit made it worse.
- The front pose still needs about 43° forward knee bends to keep the boots on the drawn feet. The root cause is the leg-length or camera mismatch between front/back and profile. This needs a camera/scale decision, and any such change would touch the head pixels.
- The front q34/back hem disagreement and the profile chest depth are unchanged (see above).
- The new taper is not checked against the guitar-specific poses beyond `guitar_approx`.
