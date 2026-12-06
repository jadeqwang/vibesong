# jade_turn_r2_bun: Jade with an updo bun and two pencils (hair variant of jade_turn_r2)

Purpose: reference images for building the bun + pencils as a 3D hair variant. Modelling refs only, not shown on screen,
so no line was added to docs/credits_models.md (add one if any of these ever appear in the video).

## How r2 was made, and how this was made
- r2: `openai/gpt-image-2/edit` on fal.ai, image edit of each r1 view, prompts in work/jade_turn_r1/prompts/jade_r2/,
  tool work/jade_turn_r1/gen.py (found in assets/concepts/jade_turn_r2/README.md + ledger.json + raw/*.json).
- This set: the SAME model, `openai/gpt-image-2`, through the Cloudflare unified catalog (tools/gen/cf.py), quality high.
  Codex was not used (Jade's change: the Codex plan is reserved for Astra).
- Method: image edit of each r2 view. Each r2 file was padded with 256 px of background ON TOP (work/jade_bun/in/*_pad.png)
  so the bun and pencils fit; refs = [padded r2 view, bun master, pencil drawing strip cropped from assets/sheets/refs/jade_bun_pencils.jpg].
  Only drawings/renders were sent, no photos.
- Bun master: head_profile_l (take b). Every other view used it as the second reference so the bun is the same bun.
  Body sheet take b used a strip of four bun head views (work/jade_bun/in/bun_views_ref.png) instead.
- Prompts: work/jade_bun/prompts/ (_base + view + _frame); script work/jade_bun/gen.py; full prompt per take in raw/*.json.

## Framing (for the metric cameras)
Every file here is 1024x1280 (body_turn 1536x1280). **The bottom 1024 rows are the r2 frame**: r2 pixel (x, y) = this file's (x, y+256).
The model re-scaled the figure in most takes (0.8-0.97x), so each take was scaled and shifted back onto the r2 frame
(work/jade_bun/tools/align.py, edge correlation of face/neck/jacket below the eye line; overlays checked by eye):

| file | take | scale | shift | aligned on |
|---|---|---|---|---|
| head_front | a | 1.03 | -24, 0 | face+jacket |
| head_q34_l | a | 1.18 | -112, -160 | face+jacket (eyes ghost ~10 px: head turned a little more than r2) |
| head_q34_r | b | 1.11 | -84, -28 | face+jacket (same small yaw difference) |
| head_profile_l | b | 1.17 | -80, -132 | face+jacket |
| head_profile_r | a | 1.24 | -108, -180 | face+jacket |
| head_back | b | 1.11 | -66, -131 | by hand on the EARS; the model drew the head ~10% narrower relative to the shoulders, so the shoulders/epaulets are ~10% wider than r2 here. Trust the head, not the jacket, in this view |
| head_high_front | a | 1.05 | -32, -36 | face+jacket (r2's high_front was never normalised either) |
| body_turn | b | 0.99 | +12, +20 | whole sheet (side figure is a few px off) |

Raw takes (unaligned, with request json) are in raw/.

## Takes and regenerations (12 calls, about $2.71 at list-price estimates, logged in media/genlog.jsonl, tags jade_bun_*)
- head_profile_l a: pencils short, top of head a little flat. Prompt tightened (pencils show a third of their length,
  3D diagonal X defined, keep the top-of-head height) -> take b = master.
- head_q34_r a: pencil sides swapped (pink on the back side). Regenerated -> b passes.
- head_back a: head drawn far too small for the shoulders (ears 20% too close). Regenerated with a size check -> b (still ~10% small, aligned on the ears).
- body_turn a: came out as one big profile head (copied the master ref). Regenerated with a four-view strip ref and "same full-body sheet" first -> b.
- All other views: one take.

## Bun spec used (same in every prompt)
All hair up, no hair down the back or in front of the shoulders; same high centre-parted hairline and soft-black strand style;
both ears clear. One neat round twisted bun, about 40-50% of the head width, high on the back of the crown (above the skull top from the front).
Two yellow pencils as hair sticks crossing diagonally in 3D, crossing hidden inside the bun, erasers UP, tips down/hidden:
PINK/ORANGE eraser leans up to HER RIGHT and slightly FORWARD; BLUE eraser leans up to HER LEFT and slightly BACKWARD.
So: front = pink image-left, blue image-right; back = blue image-left, pink image-right; profiles = pink toward the face.

## Audit (2-4x crops of bun/pencils and face)
| view | erasers up, one blue + one pink | sides correct | X / not parallel, tips hidden | no loose long hair | face/jacket as r2 | result |
|---|---|---|---|---|---|---|
| head_front | yes | yes | V above the bun, tips hidden | yes | yes, freckles faded out (canon: none) | PASS |
| head_q34_l | yes | yes | yes | yes | yes (slight yaw change) | PASS |
| head_q34_r (b) | yes | yes | yes | yes | yes (slight yaw change) | PASS |
| head_profile_l (b) | yes | yes | yes | yes | yes | PASS |
| head_profile_r | yes | yes | yes | yes | yes | PASS |
| head_back (b) | yes | yes | yes | yes, bare nape | head ~10% small vs shoulders (see framing) | PASS with note |
| head_high_front | yes | yes | yes | yes | yes | PASS |
| body_turn (b) | yes | front/3-4/back yes; side figure shows the two pencils almost overlapping and leaning BACK | side figure near-parallel | yes | yes | PARTIAL: take the bun from the head views |

Pencil cores/tips are hidden in every view (as the canon asks), so the rainbow vs graphite core is not visible; the pencil strip reference fixes it for the modeller.

## Open for Jade
- Bun height: these put it high on the crown (a top-knot from the front). A lower bun at the back of the head would hide more of it in the front view; say if she wants that.
- Bun size and pencil length vary ~15% between views (back view pencils longest); the modeller should take head_profile_l (master) for size and angle.
