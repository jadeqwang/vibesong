# JadeHair r15: hairline / face-clearance fix

Output: `hair.blend` (one object `JadeHair`; material `JadeHair.001`, UVMap, `Flow` colours, 29 vertex groups, every vert weighted, custom normals; no modifier/parent, so re-add the Armature modifier when appending).
Full-character test export: `final/jade_r15_hairfix.glb`. Godot renders at the 5 neutral f6 cameras: `final/render/`. Reference-over-render sheet: `final/d2_sheet.jpg`, close-ups `final/d2_crops.jpg`, loss map (red = reference face hidden) `final/d2_loss.jpg`.
`build/jade_r15.blend` was only read, never saved.

## What the hair mesh actually is
Not strips: one connected single-layer shell (54 000 tris, 27 677 verts) standing 1.5 to 4.5 cm off the scalp like a hood, with an open rim around the face, folded lobes in front of the ears and spike locks across them.

## What was changed (fix.py, final parameters in out/d2_log.json)
1. Reference hairline on the head: `field.py` samples the head skin (145 k points) and labels each "hair-covered" or "skin" by projecting it into the six turnaround views (visibility-tested, parting line removed from the masks). Points the same-side profile shows as face (more than 9 px inside its outline) are forced to skin.
2. Lobes and spike locks in front of / over the ear and cheek deleted (2 911 tris).
3. Forehead/temple band of the shell (down to ear-top height): rim slid along the scalp onto the reference hairline (rim error 5.3 mm mean / 22.7 max -> 2.3 mean / 7.3 max) and the stand-off reduced to 4 mm at the hairline, growing back to the original stand-off 4.5 cm inside it. Parting notch closed by the same slide.
4. Shell that still lay over the reference face in any of the 5 views deleted (2 629 tris); shell in front of the model's own ear (side, 3/4, front, 4 mm margin) deleted (1 182 tris); saw-teeth and islands removed; cut edge smoothed.
5. Verts closer than 2 mm to the skin pushed out to 2.5 mm; the few tris still cutting the skin deleted.
6. Custom normals rebuilt on the reshaped part (7 244 verts), kept elsewhere (the stale ones gave lumpy shading).
Tri count 54 000 -> 46 559 (-13.8 %). Largest vertex move 82 mm (parting notch). UVs, Flow colours and weights of surviving verts untouched.

## Before / after
Coverage = share of the reference's face region that is also visible face in the Godot render (cov.py):

| view | before (f6) | after |
|---|---|---|
| front | 99.5 | 99.6 |
| q34_l | 96.0 | 98.5 |
| q34_r | 97.1 | 99.4 |
| profile_l | 66.3 | 92.0 (92.3 on a second render) |
| profile_r | 74.0 | 90.6 |

About 2.5 points of the remaining profile loss are the jacket collar over the neck, not hair; the rest is a thin band along the hairline.

Hair tris wholly above z 1.36 with a vertex / edge midpoint / centroid inside the head: 144 -> 0; with an edge crossing the skin: 31 -> 0.

## Still wrong / limits
- Front view: the forehead frame is about 1.5 cm wider per side than the reference at brow level (the curtains no longer cover the brow tails). The turnaround disagrees with itself there: the front view puts the curtain edge about 2 cm further forward on the head than the profiles (and the 3/4 views side with the profiles). A shell hugging the head cannot show both; the reference's curtains hang free in front of the temples. Profile clearance was given priority. `zero=` in fix.py moves the trade (zero=50: profiles 87.7 / 87.2, front frame only slightly narrower).
- The wider frame exposes hair that is painted into the Body skin texture (dark block at the outer brow tails, thin dark lines and lighter strips along the old curtain edge; about 4 600 dark pixels on bare skin around the ear/temple in profile_l). That is the skin texture, not hair geometry; Body was not touched.
- No free-hanging curtain locks or sideburn wisps: the edge is a clean shell edge, slightly stepped at the temple and ragged just above the ear in profile.
- Behind/above the ear you look into the open underside of the shell (flat dark, reads as hair). The diagonal ridge lock behind the ear and the bulky mass beside the ears in front view are original geometry, unchanged.
- Hair below the jaw (long lengths, the lock in front of the neck at the collar) untouched.
- Only the rest pose at the 5 neutral cameras was checked; no head-turn or spring-bone test.

## Re-run
`./run.sh TAG zlo=1.46 zhi=1.50 relax=0 zero=9` (Blender, no GPU) then `./rend.sh TAG` (Godot, takes the GPU lock).
