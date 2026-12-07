# Charlie’s right ear · aR12

**Candidate for Opus judging, based on p19e3.** The tragus now curls over a recessed concha. A forked antihelix rises from the floor of the bowl, and a curved rear wall carries the outer ear into the side of the head. All 34 original attachment points stay fixed. The candidate keeps **39/39 primary cells**. Right three-quarter and profile LPIPS both improve. [Candidate GLB](tmp/astra_ear/aR12.glb) · [Required p19e3 look](build/p19e3_look.json)

**For a blind review, open the trial viewer first.** It contains 27 orbit views and three drawing comparisons, each presented twice with A and B reversed. For an attributed review, the stills index pairs p19e3 and aR12 at native 2×, every 10° from 20° through 100° on Charlie’s anatomical right, at pitches −15°, 0° and +15°. Negative camera yaw shows this ear. [Blind viewer](tmp/astra_ear/aR12_judge/review.html) · [Judging instructions](tmp/astra_ear/aR12_judge/README.md) · [27 paired stills](tmp/astra_ear/aR12_review/README.md) · [Level orbit](tmp/astra_ear/aR12_review/orbit_+00.jpg)

## Form and placement

Opus covers 11 and 13 supplied the delivered left-ear fit, mask and atlas work as an anatomical and shading reference. Cover 14 established the right flap colour. Cover 19 supplied the pinned head and eye treatment. On that pin the front of the right ear had a broad, almost planar flange across the opening. The clay comparison isolates the new tragus and cartilage relief. In a section through the opening at right three-quarter, the crest-to-floor depth along the camera sightline increases from **5.82 to 11.07 mm**, measured against the same local baseline. [Initial probe](tmp/astra_ear/probe.jpg) · [Clay comparison](tmp/astra_ear/aR12_review/clay.jpg) · [Depth section](tmp/astra_ear/aR12_section.png)

The right three-quarter drawing guided the free rim, tragus and lobule. The profile drawing places the whole ear farther back than the pin, so I registered its cartilage landmarks locally and kept the model’s attachment in place. The visible ear’s centroid shifts 3.30 pixels at front, 3.00 at right three-quarter and 2.19 at right profile on 1024-pixel frames. At close range the original hair cuts a more angular boundary across the top of the ear than the drawing does. A shallow fold remains where the lower lobule meets the cheek. [Drawings alongside both renders](tmp/astra_ear/aR12_drawings.jpg) · [Visible-ear measurements](tmp/astra_ear/aR12_positions.json)

The remodel has 4,827 front and 2,702 rear triangles. Adjacent head triangles were split on their original surface to meet the new edges. Checks across UV splits found zero open, non-manifold or misoriented edges, zero attachment gap at rest, and a maximum gap below 0.000009 mm over 46 individual morphs. The rest-pose triangle check found zero non-adjacent intersections within the ear or between ear and head. Two ear-only materials use the stock skin shader, with skin colour sampled from the drawings and the existing head at the attachment. The candidate preserves the pin’s original materials, freckles, hair, cap, eye and mouth assets. All 14 frozen RGB renders are pixel-identical to p19e3 outside the projected right-ear rectangle with a four-pixel margin. [Mesh audit](tmp/astra_ear/aR12_audit.json) · [Intersection check](tmp/astra_ear/aR12_intersections.json) · [Render and materials verification](tmp/astra_ear/aR12_review_verification.json)

## Frozen scorecard

| Scored view | p19e3 LPIPS | aR12 LPIPS | Change |
|---|---:|---:|---:|
| Front | .04120 | .03913 | −.00207 |
| Right three-quarter | .04903 | .04242 | −.00660 |
| Right profile | .07732 | .07260 | −.00471 |
| High front | .04975 | .04996 | +.00021 |
| Three-quarter sing | .10150 | .10160 | +.00010 |

The primary front and both three-quarter views each pass 13 of 13 cells. High front has the largest LPIPS increase of all 14 renders, **+.000209** against the +.002 allowance. The scorer uses native beauty renders and masks rasterized with the candidate ear geometry. [All scores, including blink, smile and sing](tmp/astra_ear/aR12_scores.json)

## Rebuild and preview

From `work/charlie_r1`, the first command reconstructs aR12 from the local p19e3 GLB and the approved drawings under a fresh tag. The second renders its nine level-pitch ear views with the existing p19e3 look and stock renderer lock.

```bash
bash tmp/astra_ear/build.sh aR12verify
bash tmp/astra_ear/render.sh aR12verify ear_+00
```

A second build reproduced the candidate GLB byte for byte. Its SHA-256 is `f23184a9cd305424c7b5039181a61eb0493ee1e0e7b68e584ae54f266264f156`. The delivered model and page remain on p19e3 pending Opus judging. [Build recipe](tmp/astra_ear/build.sh) · [Input and output hashes](tmp/astra_ear/aR12_sha256.txt)
