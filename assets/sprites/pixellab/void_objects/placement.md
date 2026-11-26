# Void objects: placement proposal for Act II (41.0-77.8 s)

Units: world = game px of the 320x180 scene (y up), as in `engine/src/scenes/act2/plan.js`. Sprites are authored on the
640x360 grid, so 1 sprite px = 0.5 world unit (a 96 px sprite is 48 units tall; heroes are ~42). Anchors are bottom-centre.
Everything is drawn behind heroes, built level, hanzi, prompt box and HUD. Never more than 3 objects on screen.

## What the camera allows (read from chorus.js `camera()`)
| time | shot | view (world) | room for set dressing |
|---|---|---|---|
| 41.0-44.6 | page sky, zoom 1 | x -860..-540, y 160..340 | corners only (pages + readers fill the middle) |
| 44.6-47.0 | descent to the editor floor | same x, y slides down to 22..202 | left and right columns |
| 47.0-55.9 | huddle under the prompt, zoom 1.6 | x -800..-600, y 37..149 | floor right of Max only |
| 55.9-61.3 | fixtures / functions / oh-oh-oh | x -850..-530, y -26..174 | none (hatch flood, block letters, switches, wires) |
| 61.3-62.9 | S1 Charlie, zoom 1.5 | x -877..-663, y 70..190 | top-left behind Charlie |
| 62.9-67.8 | S2 Max, S3 Jade, S4 pull-back | up to x -773..-347 | none (rings, 99 hat islands) |
| 67.8-77.8 | build run, gate | always right of x = -150 | none: seam rule, and the gate shot is already full |

So the dressing lives in 41-55 s plus one beat at 61.3. From 67.78 on the camera never sees x < -150 again (the cut lands
on the pit at x = -96), so the run and the gate stay exactly as they are and the 77.757 seam is clean by construction.

## Placements (strict: nothing in the build zone, nothing near hanzi/HUD)
| # | object | when | where | layer / motion | story |
|---|---|---|---|---|---|
| 1 | `terrain_slab3` | 41.0-44.6 | screen top-right (640 grid: 508,20) | parallax 0.5, drifts down-left 3 px/s, 1 px bob | The last slabs of the Act I floor, one end already rubbed out by the Eraser, still hanging over the edge they jumped from. |
| 2 | `terrain_column` | 41.0-44.6 | screen bottom-left (14,258) | parallax 0.5, falls slowly (6 px/s) | A column that came off the map with them. Same tiles, lights off. |
| 3 | `terrain_bits_b` | 41.0-44.6 | screen top-centre (296,22) | parallax 0.25 | Far debris, so the two big pieces don't read as placed props. |
| 4 | `terrain_slab_missing` + `spinner` | 44.9-47.0 | world x -834, y 150 (spinner 4 units above the checker tile) | back, scroll 1x; spinner 8 fps; both blink out at 47.0 | Hand-off from "old map" to "program": a chunk of floor whose middle tile never loaded (missing-texture checker), still spinning. |
| 5 | `terrain_ghost` | 44.9-47.0 | world x -565, y 172 | back; fades by dither 46.5-47.0 | The Eraser got almost all of this one; the last trace of Act I disappears as they reach the editor. |
| 6 | `bug_side` | 46.4-47.0 | floor y 60, runs x -590 -> -535 and off frame right | prop, 2-frame scuttle at 12 fps | They land, something small scuttles away. The only bug before the bridge. |
| 7 | `rubber_duck` | 47.0-55.9 | world x -616, floor y 60 | prop; 1 px bob on the beat; hidden by the graphite hatch wipe at ~55.9 | "I just ask myself what it is that I need" is rubber-duck debugging: the duck is who they ask. Gone before the fixtures are drawn. |
| 8 | `brace_open_giant` | 61.3-62.9 | world x -860, base y 136 (spans x -876..-844) | back, static, pops in on the cut | An unclosed `{` as tall as Charlie, behind his throwing arm: the block they opened and haven't closed. Only this shot sees x < -850. |

On-screen count: 41-44.6 = 2 + far bits; 44.9-47 = 2 (+ the bug for 0.6 s); 47-55.9 = 1; 61.3-62.9 = 1.

## Optional (each bends one rule; say yes or no)
- **TODO gets done** (`todo_sign`, 63.9-66.1, world x -300, y 60): the sign stands in the empty void where Jade's ground has
  not landed yet; the hat chunk lands under it just before she runs past. Best gag in the set, but it sits on the build line
  (the rule says nothing where the heroes build). Mocked as `void_in_context_66_jade_run_OPTION.png`.
- **The `}`** (`brace_close_fallen`): the payoff for #8. There is no compliant place for it in this act; it would work on the
  first ground of Act III or in the bridge.
- **`axis_gizmo`**: world origin marker; fits at 46-47 on the floor line at x -852, but that is the first fixtures column.
- **`missing_texture_cube`**: could replace one of the two wireframe cubes in the gate shot (x 60, y 140), which would add
  nothing new to the frame at the seam; needs Act III to agree.

## Mockups (previews/)
`void_in_context_45_page_sky.png` (#1-3), `_46_descent.png` (#4-5), `_55_huddle.png` (#7), `_62_charlie.png` (#8),
`_66_jade_run_OPTION.png` (option), `_76_gate_clean.png` (unchanged: nothing added), `void_in_context_before_after.png`.
Old heroes are left in the frames (not swapped for PixelLab rotations: they overlap pages and tiles in most of these shots).
Zoomed shots (55, 62, 66) show the sprites nearest-scaled x1.6 / x1.5, as the engine camera would.
