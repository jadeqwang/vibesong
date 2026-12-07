# Charlie’s right ear at whole-head scale · aR210

**Candidate for Opus judging.** aR210 keeps the front, right three-quarter and right-profile LPIPS gains from aR12 and passes **39/39 primary cells**. I reviewed the same 30 whole-head cameras that rejected aR12, then checked the ear at native 2×. The delivery pin is p19e3. [Candidate GLB](tmp/astra_ear2/aR210.glb) · [Required p19e3 look](build/p19e3_look.json) · [Rebuild recipe](tmp/astra_ear2/build.sh)

**Start the blind review at whole-head scale.** Each session has the 27 neutral right-orbit views from R020 through R100 at three pitches, plus front neutral, smile R045 and sing R075. Each judge sees the candidate 15 times on each side. The second session reverses every pair in a different order. Separate detail sessions contain 27 ear close-ups and three drawing comparisons. The attributed review includes both native 640-pixel heads on every whole-head sheet. [Blind review and sessions](tmp/astra_ear2/aR210_blind/README.md) · [Side-by-side whole heads and 2× stills](tmp/astra_ear2/aR210_review/README.md) · [Expression comparison](tmp/astra_ear2/aR210_expression_check.jpg)

## What changed

- **Concha and skin tone.** The right three-quarter drawing supplied a single warm hollow with a darker canal under the tragus. Softer antihelix normals and a smoother profile colour transition keep it legible through the turn. Across six whole-head samples from R020 to R100, the median absolute difference in CIELAB chroma between the outer ear and adjacent cheek fell from **2.66 to 0.96**. The model’s projected ear width changed by at most **0.21 px** across the 30 cameras. [Six-view colour measurements](tmp/astra_ear2/aR210_tone.json) · [aR12 comparison](tmp/astra_ear2/aR12_tone.json) · [Drawing comparison](tmp/astra_ear2/aR210_review/drawing/head_q34_r.png)
- **Upper helix.** Two local adjustments tucked the rim under the existing hair. Across all six R020/R030 close-ups, **630 pixels** that showed background over the pin’s upper-ear skin in aR12 fell to **zero**. The same test at 640 pixels went from two to zero. [Upper-rim stills](tmp/astra_ear2/aR210_top_checks.jpg) · [Per-camera counts](tmp/astra_ear2/aR210_gap.json)
- **Lobule and rear join.** The pale notch came from both a fold in the supporting head skin and a colour break across it. I rounded the attachment and carried the surrounding skin tone across it. At the back, a faceted helix normal made a rectangular dark mark, and small hair tips showed through the recessed skin behind it. Smoothing that normal and filling the local skin recess removed the streaks. A shallow fold remains visible beneath the lobule in the early-angle 2× views. [Lobule across three pitches](tmp/astra_ear2/aR210_lobe_checks.jpg) · [Rear join at R080–R100](tmp/astra_ear2/aR210_back_checks.jpg)

## Checks against p19e3

| Frozen LPIPS | p19e3 | aR12 | aR210 |
|---|---:|---:|---:|
| Front | .04120 | .03913 | **.03864** |
| Right three-quarter | .04903 | .04242 | **.04222** |
| Right profile | .07732 | .07260 | **.07031** |

The largest increase relative to p19e3 was **+.000302** at three-quarter sing, inside the +.002 allowance. The pin and candidate used identical shot batches and the scored masks included the actual ear and modified head-support geometry. All 14 scored views and all 30 whole heads matched pixel for pixel outside the projected ear and adjoining edited skin bounds with a seven-pixel margin. [Full frozen scorecard](tmp/astra_ear2/aR210_scores.json) · [Locality and protection checks](tmp/astra_ear2/aR210_preservation.json)

All **34 original attachment points** stayed fixed. The three joins have zero rest-position gap. The original morph deltas, closed ear topology, hair, cap, eyes and mouth are preserved. Rest-pose triangle checks found zero non-adjacent intersections within or between the local head, ear front and ear back. All **28,828 marked freckle texels** match the pin exactly, as do positions and normals on all 335 head-vertex rows belonging to freckled triangles. [Mesh audit](tmp/astra_ear2/aR210_mesh.json) · [Intersection checks](tmp/astra_ear2/aR210_intersections.json)

## Rebuild

From `work/charlie_r1`, the first command builds the candidate under a fresh tag using the existing p19e3 and aR12 files. The second renders its 30 judging views through the stock Godot renderer. The script uses the fitted palette coefficients stored alongside the recipe.

```bash
bash tmp/astra_ear2/build.sh aR210_rebuild
bash tmp/astra_ear2/render.sh aR210_rebuild whole_00 whole_06 whole_12 whole_18 whole_24
```

A second build reproduced the GLB byte for byte. Its SHA-256 is `599b910c9e1ffedb1269475a3cda44d0b02b048d02a7c8f355bf3b3f55a16b9f`. Opus cover 20 supplied the whole-head cameras and the five failure observations. Cover 14 supplied the delivered freckle mask used for the preservation check. [Build settings](tmp/astra_ear2/aR210.json) · [Input and output hashes](tmp/astra_ear2/aR210_sha256.txt)
