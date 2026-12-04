# Desk set (Eraser, tape-roll stage, SYNTAX / MANUAL books): sources and licences

Checked 2026-12-03 via the Poly Haven public API (api.polyhaven.com); Poly Haven publishes every asset under CC0 1.0
(polyhaven.com/license): commercial use, no credit required, no AI-use clause.

| Asset | Source URL | Licence | Used for |
|---|---|---|---|
| Book Encyclopedia Set 01 (`book_encyclopedia_set_01`, 2k glTF, volume `book01` only) | https://polyhaven.com/a/book_encyclopedia_set_01 | CC0 1.0 | Mesh shape of both giant books (rounded spine, boards, page block). Its leather/foil textures and printed "ENCYCLOPEDIA" spines are discarded. |
| Rough Linen (`rough_linen`, 2k diffuse) | https://polyhaven.com/a/rough_linen | CC0 1.0 | Weave of the book cloth (greyscale, re-tinted, re-tiled at 2.5 m) and its normal map. |
| HDRI `qwantani_late_afternoon_puresky` (renders only, not in any glb) | https://polyhaven.com/a/qwantani_late_afternoon_puresky | CC0 1.0 | Verification renders. |

Made here, no third-party content:
- Eraser mesh, sleeve, flaps, rig, crumbs: procedural (build/build_eraser.py).
- Eraser face drawings (sleepy, awake) and ghost-drawing grime tiles: generated $0 with gpt-image through Codex CLI
  (plan tokens), prompts in out/codex_job.md (gitignored scratch; copy of the prompt text is in build/codex_textures_prompt.md).
  Two small pixel "runner" figures in the first grime tile were painted out (too close to a famous game mascot).
- Rubber pores, sleeve paper / blue band / pencil star, page lines, masking-tape crepe and layer lines, cardboard core, deck
  boards, book titles + edge wear: procedural (build/prep_textures.py; titles set in DejaVu Serif Bold, DejaVu fonts licence
  = Bitstream Vera licence, free incl. commercial use; letters are rasterised into the texture, the font is not embedded).
- Tape stage geometry: procedural (build/build_tape_stage.py).
