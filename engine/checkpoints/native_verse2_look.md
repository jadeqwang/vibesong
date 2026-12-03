# native verse 2 — unit LOOK (Room-2 darkness gap: ambient / IBL / sun shadow terms, Godot k8 vs engine)
## 23:37 start. Brief: W's end-of-log (native_verse2_world.md 23:25-23:35). Plan: single-term A/B at 96.2 (k59) engine probe vs Godot stills (env-only, hemi-only, sun +-shadow, fill-only).
## 23:58 single-term A/B at 96.2 (world_v2a idx 59), region means 0-255 (top = terrace top lit, front = terrace south face, colon = far colonnade, floorL):
  tools: bakeoff/drop_oracle/tools/eng_term_probe.mjs (engine: hooks post.render, zeroes the other terms; 'bare' = look/atmos/AO/DOF/bloom off), Godot stills
  out/v2look_g_<term> (native_main --mode env0 / hemi0 tokens added, # (v2look)); script out/v2look_terms.sh, regions out/v2look_tools/regions.py.
  | term | engine top/front/colon | Godot top/front/colon |
  | none (black floor) | 20 / 20 / 29 | (= Godot env-only) |
  | env (IBL) only | 45.6 / 43.4 / 54.0 | 17.7 / 18.2 / 35.8  <- NOTHING |
  | hemi only | 44.1 / 41.8 / 52.2 | 17.7 / 18.2 / 35.3  <- NOTHING |
  | sun only (shadow) | 97.9 / 27.8 / 53.4 | 88.7 / 22.9 / 51.3 |
  | sun only (no shadow) | 131.2 / 44.9 / 58.4 | 126.5 / 42.7 / 60.5 |
  | fill only | 106.1 / 80.2 / 75.5 | 102.7 / 78.1 / 76.9 |
  | all (as is) | 169 / 127 / 134 | 143 / 81 / 101 |
  => sun / fill match (within ~4-9%); Godot's sky radiance term is ZERO for both the IBL and the hemi (hemi is folded into the same radiance cubemap).
  Hypothesis: a non-finite texel in the Godot sky radiance pass (k8 skyBase pow(dot(dh,sh)*.5+.5, 1.6) with a base slightly < 0 where the texel azimuth is
  opposite the sun's; NaN * u_env_int stays NaN even with env0) poisons the filtered radiance; the engine has exactly this guard (env.js makeEnvironment '(v4)
  one non-finite sky texel poisons the whole PMREM'), the Godot sky shader did not. Room B (keyAz 34) and the drop sun azimuths apparently miss it.
  Fix candidate: port the guard into look/shaders/sky.gdshader (cubemap pass). GPU queue busy (v2f1_world_v2b render of another unit holds the lock).
## 00:05 sky.gdshader: NaN/inf guard added in the AT_CUBEMAP_PASS branch (port of env.js (v4)). BEFORE (v2w1 frames) world dE: k10 13.19, k40 12.84, k70 12.78 (C1),
  k130 12.46, k170 13.11 (C3), k200 15.77 (C4), k250 7.28 (B1), k340 6.21 (K). After-stills queued: out/v2look_after.sh v2look_a1 (v2 frames + drop frames world 20, world_a2 20/70/120).
## 00:12 CONFIRMED: with the sky NaN guard, Godot env+hemi only (96.2) = top/front/colon 72.8 / 74.2 / 87.7 vs engine 76.1 / 74.5 / 84.3 (before: ~17.7 / 18.2 / 35.5 = black).
  Shadow depth: sun-only shadow cost engine 131 -> 98, Godot 126 -> 89 (similar): W's "2x deeper shadows" was the missing ambient. No other term to fix.
## 00:20 AFTER (sky NaN guard) v2a stills out/v2look_a1_world_v2a (k = idx+1): C1 k10 3.83 | k40 4.75 | k70 3.92 (mean 4.17, was 12.94); C3 k130 8.51 | k170 9.85 (9.18, was 12.78);
  C4 k200 13.70 (was 15.77). By eye (c3_cmp.jpg): world brightness / shadows now match the master; the C3/C4 residual is mostly the master's different hero cast
  (voxel figures at other positions, unmasked) + the 绽 overlay edge, not the look.
## 00:31 the coordinator's full render v2f1_world_v2a started 00:14 (after the 23:57 sky edit) = carries the fix: first 114 frames every 3rd vs master:
  C1 3.90 (v2w1 12.97) | C2 3.05 (v2w1 8.37). Waiting for the GPU for the Room B + drop regression stills.
## 00:41 full v2f1_world_v2a (with the fix), every 3rd frame vs master: C1 3.90 | C2 3.07 | C3 8.91 | C4 11.22 | all 5.76 (v2w1: 12.97 | 8.48 | 12.80 | 13.23 | 11.86).
  Drop check world_a2 idx 70 (act3 k270, A2-ish) vs out/drop3b/act3/f0270: mean |diff| 0.59, signed -0.04 (W's no-change baseline at this frame 0.38) -> no shift.
## 00:50 Room B with the fix (stills out/v2look_a1_world_v2b, k250 / k340): B1 2.45 (was 7.28), K 3.32 (was 6.17); vs v2f1 Room B (pre-fix): +17.6 / +13.1 levels -> RE-RENDER Room B (told coordinator).
  Drop regression (stills with the fix vs out/drop3b/act3): world idx20 k170: mean |diff| 0.96 (signed -0.23); world_a2 idx 20/70/120 (k220/270/320) WORLD region (hero mask dilated
  12 px excluded): 1.09 / 0.23 / 0.78, signed -0.32 / 0.14 / -0.10; the hero region differs (2.7-33: other units' cast changes since drop3b, not the sky). => the drop does not move.
## 00:52 coordinator task 2: hero black crack/speckle lines in shot F (k215). native_main: --shadow_b / --shadow_nb debug args (# (v2look), defaults unchanged). A/B stills out/v2look_acne_* (asis / nosh / nb3 / nolook).
## 01:08 hero crack lines (F k215): NOT shadows / post: they persist with --sun_shadow 0, --shadow_nb 3, --mode nolook / noao / nopost (stills out/v2look_acne_*).
  Cause: world.gdshaderinc HERO emission nv = max(dot(NORMAL, VIEW), 0) (no upper clamp): where a fold faces the camera exactly nv rounds to 1+eps, pow(1 - nv, 3.0)
  (hero rim) and pow(1 - nv, 2.6) (k8 rim) of a negative base = NaN -> black dots along the facing loci of every fold (jeans, shirt, jacket, hands; drop too).
  Fix: nv = clamp(dot, 0, 1) (# (v2look)). F k215 still: lines gone; median pixel diff elsewhere 0 (mean 0.63, only the dots change) -> out/v2look_tools/acne_before_after.png.
  Drop world_a2 idx 50 (k250) vs drop3b f0250: Max's shirt dots gone (out/v2look_tools/drop250_before_after.png), world region mean |diff| 0.53 (signed -0.15).
## 01:10 DONE (unit LOOK). Changes: look/shaders/sky.gdshader (NaN guard), look/shaders/world.gdshaderinc (hero nv clamp), native_main.gd debug args only
  (--mode env0 / hemi0, --shadow_b / --shadow_nb; defaults unchanged). Needs re-render: Room B (both fixes) + Room 2 (hero fix) + drop if the hero dots matter there.
