# Charlie fringe and sideburns · aF11

**aF11 is ready for Opus blind judging against p19e3.** It passes 39/39 primary cells. At R+15°, the pin uncovers 545.65 px² of iris between 66° and 66.5°. The same step in aF11 uncovers 4.09 px². The profile scores improve on both sides. The delivery pin is p19e3. [Candidate GLB](tmp/astra_fringe/aF11.glb) · [Matching look](tmp/astra_fringe/aF11_look.json) · [Rebuild recipe](tmp/astra_fringe/aF11_recipe.md)

## Visible result

At whole-head scale the right sideburn ends in a group of curved tips in front of the ear. Its lower lock stays seated across 65–66°, covering the peach-colored patch that appeared when it retracted too early. The front curl releases the iris independently. In the left profile the frontal return reaches the forehead and closes the wedge of background between the pin’s curl and brow. Both profile brows are visible. At 2× the left frontal curl is still heavier than the finest strands in the drawing, and the lower right lock carries considerable volume around 70°. Those are the two views I would weigh most heavily in the blind review. [Registered drawings, pin and candidate](tmp/astra_fringe/aF11_review/registered_profiles.jpg) · [Right hand-over in half-degree steps](tmp/astra_fringe/aF11_review/right_critical.jpg)

## Frozen scores

| Gate | p19e3 | aF11 |
|---|---:|---:|
| Primary cells | 39/39 | 39/39 |
| Front LPIPS | .04120 | .04120 |
| Left three-quarter LPIPS | .05730 | .05730 |
| Right three-quarter LPIPS | .04903 | .04903 |
| Left profile LPIPS | .06368 | **.06053** |
| Right profile LPIPS | .07732 | **.07125** |

The frozen scorer used matched native renders, the project reference processing and the same pin mask for both images. The largest increase outside the profiles was .0000042 on three-quarter smile. Some temple-edge pixels differ in the nonprofile renders. [All 14 frame measurements](tmp/astra_fringe/aF11_metrics.json)

A second check recomputed hair visibility from the actual posed triangles. On skin visible in both builds, left LPIPS went from .06499 to .06467 and right from .07397 to .07377. With each model scored on its own visible area, the scores rose from .06892 to .07362 and .08293 to .08595 respectively. The candidate exposed more reference face area in both views, particularly on the right, where coverage increased from 80.2% to 83.3%. [Posed-mask results and coverage](tmp/astra_fringe/aF11_posed_scores.json)

## Motion and attachment

Each side and pitch has 45 neutral frames from 60° through 82° inclusive. The independent 192 px diagnostic measures visible iris pigment after the renderer’s depth test. Values below are the largest absolute iris-area change, in px², over a single half-degree step anywhere in that sweep.

| Pitch | L pin | L aF11 | R pin | R aF11 |
|---|---:|---:|---:|---:|
| −15° | 37.15 | 37.15 | 18.90 | 18.90 |
| 0° | 35.03 | 35.03 | 18.35 | 18.30 |
| +15° | 30.49 | 30.49 | **545.65** | **23.85** |

The largest R+15° eye-centroid step fell from 6.45 px to 1.74 px. Each of the 12 free ends has a closed cross-section and an embedded root. All 1,104 root-inside-volume checks passed, sampled every half degree from 54.5° through 100°. The four new hair surfaces add 26,726 triangles and have zero open edges, nonmanifold edges or degenerate faces in their deployed pose. [Pin motion tracks](tmp/astra_fringe/p19e3_continuity.json) · [Candidate motion tracks](tmp/astra_fringe/aF11_continuity.json) · [Attachment tests](tmp/astra_fringe/aF11_attachments.json)

## Model and pigment

The depth probe traced the straight profile cuts to the scalp shell and some smaller fragments to the UV-split ringlets. I fitted two closed hair volumes against the registered drawing contours, shaped the tips to turn back into the head, and bound the twelve free ends into those volumes. The new hair seats between 54.5° and 63°. The frontal bend runs from 60.5° to 78°. The lower sideburn bends between 66.6° and 78.5°.

A no-hair diagnostic showed the old temple shadow on the underlying skin. The localized skin repair uses neighbouring lit skin and drawn skin grain. The drawn hair pigment is confined to the new hair geometry. All 28,828 marked freckle texels match the pin in the base skin and profile overlay. The original eye, brow, mouth, ear and cap geometry and their material settings are preserved. The original HatOff, Blink and BlinkBare weight tracks retain every authored value with zeroes added for the new channels. [Mesh, material and animation audit](tmp/astra_fringe/aF11_audit.json)

The starting build includes Opus’s judged fringe trim, restored brow fade and cap treatment, plus the delivered aE19 eye hand-over. Cover 21 kept p19e3 after judging aR210. This candidate uses that pin’s ear. Rebuilding independently from p19e3 reproduced both files byte for byte. The GLB SHA-256 is `40d498245ec7e30dd110f7821ebc5b2a01e1966415ba0305d8fab601b8ca5768`. [Rebuild log](tmp/astra_fringe/aF11_rebuild.log)

## Review pack

The unblinded set includes 60 matched 640 px whole heads, 60 exact 2× pairs, 60 higher-magnification pairs and six 45-frame sweep strips. Both sides are represented at pitches −15°, 0° and +15°. The stills extend to 100°. [Whole-head sheets, magnified pairs and sweep index](tmp/astra_fringe/aF11_review/README.md)

The blind pack opens with the whole head. Each of two sessions contains 60 whole-head trials, 60 native 2× trials and six static motion sheets. Every view reverses A/B positions between sessions, and each side/pitch group balances the whole-head and 2× trials five to five. Independent preference judging is pending. [Blind instructions](tmp/astra_fringe/aF11_blind/README.md) · [Offline viewer](tmp/astra_fringe/aF11_blind/viewer.html) · [Pack verification](tmp/astra_fringe/aF11_pack_check.json)
