# Max, overnight round 4 (Opus, tags om4x) · 9 December 2026

**One change won: om42a (standing).** It makes the hands shorter, the forearms thicker and longer, and the rolled cuffs come down with the forearm. The sleeve-seam tag lost twice and is stopped. The collar V and profile items are findings for you, not changes. The guitar build stays **am59**: om42a has **not** been ported to it yet (see "Not done").

- Standing: [om42a.glb](tmp/opus_max4/build/om42a.glb), built from am50s.
- Guitar: [am59.glb](tmp/astra_max3/build/am59.glb), unchanged.
- [Sheet: drawing vs newest](tmp/opus_max4/om_jade_sheet.jpg) (om42a standing, am59 playing). [Work log](tmp/opus_max4/LOG.md)

All numbers are registered drawing pixels in Astra's standing cameras, written **drawing / am50s / new**.

## 1. Sleeve panel (armhole too far inboard): stopped after two losses

**Why the stripes bent in Astra's cuts.** The shirt fabric is a procedural paint baked from 3D positions in the *rest* (A-pose) shape. Each sleeve and body panel is a separate UV island. Astra's seam slides moved vertices but left each one's UV in place. That stretched the texture unevenly, so the stripes kinked at the cut. "Resampling the fabric" lost for a second reason: anything computed in rest space rotates with the arm into the standing pose. Stripes that were vertical at rest come out diagonal on the cap.

**What I built** ([seam3.py](tmp/opus_max4/seam3.py)) moves the seam in the **texture only**, with zero vertex moves:
- Sleeve texels within D(θ) of the old armhole are repainted as body fabric. θ is the angle around the armhole; D is about 40 mm in front, 11 mm at the back and 0 at the underarm and shoulder top.
- The stripe phase in that strip is a Poisson extension of the neighbouring body panel's *measured* phase, worked out in the posed standing space. Its anchors along the armhole are unwrapped by whole cycles first; these unwrap jumps were the cause of the jagged breaks in early tries.
- The old painted seam line is erased and a new one is drawn. Normals are averaged across the old seam, and the atlas padding is widened locally around the armhole.

To measure caps I built [part-mask GLB renders](tmp/opus_max4/maskglb.py) and a [cap measurement](tmp/opus_max4/capmeasure.py). They reproduce Astra's am50s caps.

| Row 290 | Drawing | am50s | om40r |
|---|---|---|---|
| Front caps | 26, 26 | 46, 47 | 28, 27 |
| Three-quarter caps | 13, 48 | 20, 67 | 10, 42 |
| Profile | 74 | 93 | 75 |
| Back caps | 31, 32 | 35, 38 | 29, 33 |

All eight shoulder spans (rows 282/300) are **identical** to am50s.

**Blind results:**
- om40p: 5–7 against am50s. A second reader picked A on every plate, including both controls, so I discarded that read as position bias.
- om40r (stronger seam line): **1–11 and 2–10**. All four controls tied.
- The readers agreed on the reason: the new seam **kinks, zigzags or crumples where it rejoins the old armhole at the underarm**. The side views slightly preferred the new rounder arc.

**What I learned:**
- Moving the seam in texture fixes the stripes, but not the underarm join.
- The model's cap is also bulbous, so body stripes on it still curve.
- A clean result likely needs a real geometric re-cut of the panels. Their boundary edges would be re-meshed (split triangles along the new seam), and both panels would get fresh UVs from the same posed-space phase field. The cap would also need to be flattened toward the drawn shoulder.
- The texture tool and the mask measurement can be reused for that.

## 2. Collar V: finding only, no change

I measured the skin-run width per row at the neck ([vmeasure.py](tmp/opus_max4/vmeasure.py)).

- **Front:** the model's V is *not* deeper or wider. It ends about 10 px higher than drawn (row ~277 vs ~287), and every row is no wider than the drawing.
- **Three-quarter:** the model is about 13 px wider at rows 215–235 (55 vs 42) and about 5 px deeper.
- **Guitar views:** the V depth matches.

The "big open V" read comes from the **collar leaves splaying away from the neck**, which hides the collar stand that the drawing shows hugging the neck. Changing only V depth or width would not address that, and the fix would touch collar-leaf geometry, which lost before (xmc111/xmm8). So I left it for your call.

## 3. Hands and forearms: om42a wins

Measured with [handmeasure.py](tmp/opus_max4/handmeasure.py), wrist to fingertip and mid-forearm width:

| Front (left, right) | Drawing | am50s | om42a |
|---|---|---|---|
| Hand length | 88, 90 | 98, 99 | 90, 95 |
| Mid-forearm width | 30, 30 | 25, 27 | 27, 30 |
| Visible forearm | 57, 57 | 52, 54 | 56, 55 |

Three-quarter near hand: 84 / 96 / 93.

The change ([handfix.py](tmp/opus_max4/handfix.py) with 0.92 0.10 0.07):
- Hands scaled ×0.92 about the wrist. Mesh, finger-joint rests and inverse binds all move together, so posed fingers stay consistent.
- Forearm thickened 10% radially, tapered at both ends.
- Forearm lengthened 7%, and the shirt cuffs carried along.

**Blind results:**
- First try, om41 (hand-only shrink): **lost 4–12**. Reader 1 noted the drawn fingertips sit lower, so the forearm, not the hand, was short.
- om42a: **won 8–0 and 8–0**, with all four controls tied, but at **low confidence (1–3)**.
- Both readers decided on the **rolled cuffs**: fuller and sitting lower, like the drawing. That cuff change came from the forearm stretch and thickening also acting on the cuff vertices. So the win is "cuffs + forearm" more than hand length.

**Gates:** 39/39 raw and 39/39 masked. **0 changed pixels above the collar** in all 13 canonical views (0 changed in total there). Spans and caps are unchanged.

## 4. Profile head forward: finding only, no change

Measured in the registered side view ([om_profile.py](tmp/opus_max4/om_profile.py)):
- Face front edge (rows 140–180): within 3 px of the drawing.
- Eye level: matches.
- Ear: about 10 px *further back* than drawn.
- Torso front/back (rows 260–450): within 2 px.

So it is **not the camera, the head placement or the spine**. At collar level (row 230) the model's front edge is 12 px *behind* the drawing (882 vs 870). The open collar falls back and exposes the throat, while the drawn collar stands forward. That makes the head look forward. It shares its root with item 2 (collar leaves). There is no fix below the collar line that wouldn't be a collar change.

## Not done / untested

- **Guitar port of om42a.** Shrinking the hands and stretching the forearms moves the fretting fingertips and the pick pinch. It needs Astra's full hold re-solve (am_play.sh chain: seat, strap physics, pads, nails), then the garment and contact checks. Until then am59 has the old hands and cuffs.
- The sleeve re-cut described in item 1.
- No changes to eyes, hair, ear or face.

Readers were fresh general-purpose subagents. Sides were mirrored between readers, each reader got two identical-pair controls, and the drawing sat in the middle. Verdicts, keys and tallies are in `tmp/opus_max4/audit/*_verdicts.json`, `*_key.json` and [tally.py](tmp/opus_max4/tally.py). Plates are in `tmp/opus_max4/blind/`.
