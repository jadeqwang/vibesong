# oj_pk: cargo pockets (Opus subagent, 2026-12-08)

Build: `build/oj_pk.glb` = aj12 with only JadePants2 (POSITION, NORMAL, JadePants2_tex) and JadeCargoWebbing (POSITION, NORMAL) changed. All other meshes and images are byte-identical (checked).
Patch: `../../.venv/bin/python pockets/make_oj_pk.py IN.glb OUT.glb` (run from WB). It works on any GLB that carries aj12's pants and webbing: it maps each vertex to its source npz vertex and asserts that the positions match.
Sources: `pockets/pants_pk.py` and `pockets/webbing_pk.py` are Astra's pants.py and webbing.py with a PK json of parameters. With an empty PK they reproduce garm/pants.npz, webbing.npz and both textures bit-exactly. Final params are in `pockets/oj_pk.json` (= v7). Outputs: `pockets/oj_pk_{pants,webbing}.{npz,png}`.
Rebuild: `pockets/variant.sh NAME "$(cat pockets/oj_pk.json)"`.
Renders: `pockets/render_oj_pk`, `pockets/chroma_oj_pk`. Baseline renders from the same session: `pockets/render_aj12`, `pockets/chroma_aj12`.
Sheets: `pockets/crops_aj12_oj_pk.jpg` (crops.py: drawing | aj12 | oj_pk) and `pockets/legs_aj12_oj_pk(_b).jpg` (full legs, rows 480+).

## What changed (pants_pk PK keys)
- Pocket bulge cut from 11+5 mm (smooth 8 mm ramps) to 7+4 mm with 2.5/2 mm ramps (`bd`, `br`, `cd`, `cr`). The whole patch is set into a wide 11 mm dip (`sink`, `sinkm` .05), so the pocket face sits on the old leg line and no longer pushes the silhouette out.
- Cloth twist and knee undulation are switched off under the pockets (`flat` 1). This makes the pocket faces taut, flat patches instead of cushions.
- Seams are thinner (`lw` .8), darker (`ek` 1.5) and have a brighter inner highlight (`hk` 3). There is also a flap drop shadow (`fshadow`), faint top-stitching and a slightly lighter face (`face`).
- Thigh pocket runs z .455-.742 (was .466-.742) to match the drawing's bottom edge. The calf pocket moved down 9 mm (.142-.341) and its front edge is narrower (ww .086, xo .054).
- Fabric: twill weave amplitude went from .024 to .05 at a coarser period, plus 2 mm slub grain (`weave`, `wfx`, `wfz`, `grain2`).
- Webbing (`webbing_pk`): the bridge follows the new pocket z (`bridge` .331/.483). It also gets a smooth 3 mm clearance envelope over the cloth (`clear`). Without it, the now-flat pockets let the leg poke through the strap at the thigh-pocket bottom (v3/v4 kink). Straps stay continuous and sewn on.

## Numbers (panel px, 1.85 mm/px; drawing measured by hand from zooms; renders = metrics.py / pocket_dims.py)
| | drawing | aj12 | oj_pk |
|---|---|---|---|
| silhouette overshoot at thigh-pocket rows, front / back | 0 / 0 | 11.2 / 10.5 | 4.6 / 5.3 |
| silhouette overshoot at calf-pocket rows, front / back | 0 / 0 | 9.9 / 9.9 | 1.2 / 2.3 |
| below-collar IoU (rows 229+): front | | .8685 | .8787 |
| q34 | | .8125 | .8197 |
| profile | | .8780 | .8784 |
| back | | .8313 | .8436 |
| edge crispness (p97 grad / contrast, cloth px): front thigh / calf | .496 / .467 | .363 / .327 | .621 / .671 |
| profile thigh / calf | .524 / .492 | .317 / .269 | .452 / .485 |
| profile thigh pocket W x H (H/W) | 72 x 135 (1.88), x 167-239 | 90 x 148 (1.64), x 150-240 | 84 x 154 (1.82), x 156-240 |
| profile calf pocket W x H (H/W) | 81 x 108 (1.33), y 742-850 | 106 x 107 (1.01), y 738-845 | 93 x 107 (1.15), y 743-850 |
| front thigh W x H | 52 x 145 | ~51-57 x 149 | 52 x 155 |
| front calf W x H | 47 x 108 | ~55 x 108 | 42 x 108 |
| back-view visible pocket width thigh / calf | ~25 / ~35 | 24 / 18 | 24 / 9 (loss) |
| fabric fine-texture HF std, front / back | 1.48 / 1.56 | 0.98 / 0.65 | 1.68 / 1.28 |

ROM (Astra's rom.py via pockets/rom_pk; pants/webbing verts inside the body): rest 0/0, crouch 0/0, twist25 53/0 (same as aj12), lean_side15 4/0 (aj12 190/0, but worst depth 12.6 mm vs 8.5). All other poses 0/0 in both. JSON: pockets/rom_aj12.json, pockets/rom_oj_pk.json.

## Honest limits
- The profile pocket width can't reach the drawing's 72 px without breaking the front view. In the drawing, the thigh pocket fills 52 px of the front view and still starts 15 px behind the leg's front edge in profile. aj12's pants have a flat-fronted, boxy cross-section, so one pocket placement can't satisfy both views. Narrowing the front edge (v1) shrank the front-view pocket from 47 to 28 px, so I reverted it. Narrowing the back edge (v3-v5) hid the pocket in the back view, so I reverted that too. The real fix would be a rounder front-lateral leg cross-section, which is outside this tag's scope.
- Back-view calf pocket visibility dropped from 18 to 9 px because its front edge was narrowed for the front and profile views.
- The new strap clearance costs about 2-3 px of thigh silhouette compared with v6, which had no envelope but a wavy strap.
- There is a faint light smudge just below the thigh pocket where the sink ramps back to the leg (reduced in v7 with sinkm .05).
- Variants v1-v7 are in pockets/v*.json and tmp/pockets_v*; the steps are in LOG.md.
