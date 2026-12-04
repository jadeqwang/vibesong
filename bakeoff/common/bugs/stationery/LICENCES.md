# Stationery bugs (Pin, Clip, Nib, Link, Bulb): credits and licences

## Meshes: all hand-modelled, procedural (build/build_stationery.py). No third-party mesh, texture or image is in any glb.
- Every part is generated in code from exact simple shapes (binder clip plates + rolled edges + wire handles, dome push pin, hexagonal
  pencil with the real cone-meets-hex scalloped paint line, crimped aluminium ferrule, Gem paper clip centreline, globe bulb lathe +
  screw base + coiled filament, pencil-cap erasers, map pins, googly eyes, pencil-shaving fans). Materials are constant PBR values
  (no textures).

## Skeleton: the proxy dancer skeleton, imported from ../build/build_bugs.py
- Quaternius "Universal Base Characters" (CC0 1.0) as the hierarchy donor; see ../LICENCES.md for the full verification.

## Library models evaluated and NOT used (downloaded to _dl/, gitignored)
- Poly Haven "Stationery Supplies" by Mateusz Sadek, CC0 1.0
  (https://polyhaven.com/a/stationery_supplies ; file https://dl.polyhaven.org/file/ph-assets/Models/gltf/1k/stationery_supplies/stationery_supplies_1k.gltf).
  Rejected: its texture atlas prints brand text and grade marks on the pencils/eraser ("HB", maker names) and Jade's rule is no
  labels/text anywhere; the pencils are thin 8-sided cylinders built for 1:1 desk scale, too coarse for a 0.9 m hero object.
- Poly Haven "Lightbulb 01" by Josh Dean, CC0 1.0
  (https://polyhaven.com/a/lightbulb_01 ; file https://dl.polyhaven.org/file/ph-assets/Models/gltf/1k/lightbulb_01/lightbulb_01_1k.gltf).
  Rejected: an A19 household bulb, not a fairy-light globe; its texture prints a brand mark ("Lumen") on the glass.
- Searched the Poly Haven model API (https://api.polyhaven.com/assets?type=models) for pencil / eraser / paper clip / binder clip /
  push pin / bulb: no other match. Nothing from Sketchfab, Quaternius or Kenney was needed.
=> No line added to docs/credits_models.md (no library model is used).
