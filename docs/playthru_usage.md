# Using playthru from vibesong (wired 2026-11-28)

Toolkit: `~/Documents/playthru` (public repo jadeqwang/playthru). Project data lives here; nothing project-specific goes into the toolkit.
Python with numpy+scipy: `.venv/bin/python`. Below `PT=~/Documents/playthru`, `V=~/Documents/vibesong`, `PY=$V/.venv/bin/python`.

## What is wired (all new files, nothing old changed)
| file | purpose |
|---|---|
| `playthru.project.json` | project index: song, paths, cast, qa (mesh globs, arm checks from 82.4, fret data from 81.6, gait for max+charlie) |
| `bakeoff/common/tools/cfg/{max,charlie,jade}.playthru.json` | cast build configs in the toolkit schema (old `<id>.json` kept). NOT yet run through `cast/build.py`; build into a scratch out dir and diff before trusting. Charlie P13 `cheekfix` / `cheek_relax` are not in the schema (dropped) |
| `bakeoff/common/motion_bakes.json`, `motion_picks.json` | `motion/bake.py` input (replaces `tools/bake_anims.sh`; not re-run, needs Blender) and the clips credited at picture lock |
| `bakeoff/godot2/` | run / shots / cast / instruments / presets (v6, v7) for the toolkit Godot runner; see its README (set scene still missing) |

## QA (parity with the old tools: confirmed)
```
cd $PT/qa
$PY run.py <dump.pose.json> --project $V --to 86.38 --out <prefix>      # -> <prefix>.md/.json (replaces bakeoff/qa/check.py)
$PY tools/verdict_diff.py <old.json> <new.json> --values                  # verdict + numeric diff
$PY tools/fret_report.py --project $V label=dump.json ... --out <prefix>  # replaces bakeoff/qa/fret_qa.py
$PY tools/arm_report.py <dump> --from 82.4 --to 86.38 --characters max,charlie --skip charlie:84.6,85.45   # old defaults are now args
```
Results 2026-11-28 (new vs the saved old-tool outputs): godot v7 123 verdicts + 1824 numbers identical; engine v7 (`engine/out/dev/v7/v7.pose.json`)
123 + 1707 identical; engine `current` 26 + 1561 and `r15_v2` 26 + 1152 identical; fret tables (godot v7 and engine v7) all 224 / 280 numeric leaves
identical (only the column header says "character" instead of "hero"); arm_report text byte-identical for godot v7 and engine v7.
"Only in new" sections are the new plugins (gait advisory, mesh, fret `j_fret` when the project has fret data), not mismatches.
For a Godot dump the whole chain is `$PT/godot/tools/dump_qa.sh` (headless dump + qa); strap v2 needs a windowed run (GPU: wrap in `flock /tmp/vibesong-gpu.lock`).

## Review pages: `review.py` instead of page_patch scripts
```
R=$PT/review/review.py
python3 $R new docs/pages/<name>_local --title "..." --group show:"show cam" v6=bakeoff/godot/out/v6/show.mp4:"v6" v7=bakeoff/godot/out/v7/show.mp4:"v7"
python3 $R add-version docs/pages/<name>_local --group show v8=bakeoff/godot/out/v8/show.mp4:"v8" --default \
        --qa-json bakeoff/qa/out/godot_v8.json --qa bakeoff/qa/out/godot_v8.md --note "what changed"
python3 $R add-section ... ; python3 $R build PAGE ; python3 $R check PAGE [--browser]   # --browser: PLAYTHRU_PUPPETEER=$V/engine
```
Each add-version bumps the version label (`2026-11-28b`...), re-links media with version suffix, records history, rebuilds `index.html`
(never hand-edit it; edit via the commands). Verified on a scratch page: new (2 variants) -> add-version to an existing group (+ QA badge/markdown)
-> add-version creating a second group with `--default`; `check` 0 problems, `check --browser` all videos ready, switching OK, cache-busted.
Caveat: only pages created with `review.py new` have a `review.json` spec. The existing hand-built pages in `docs/pages/*` do not, and
`add-version` on them stops with a FileNotFoundError traceback (tried on a scratch copy of `turn_join_local`). Re-create such a page with `new` to continue it.
Media are hard-linked when on the same filesystem, else copied.

## Run the configs headless (scratch project, no world yet)
```
S=<scratch>; mkdir -p $S; ln -sfn $PT/godot/addons $S/addons; cp $PT/godot/addons/playthru/examples/project.godot.example $S/project.godot
printf '[gd_scene format=3]\n\n[node name="Set" type="Node3D"]\n' > $S/set_82_86.tscn
G=~/opt/godot-4.7.2/Godot_v4.7.2-stable_linux.x86_64; $G --headless --path $S --import
$G --headless --path $S --fixed-fps 120 -- --run $V/bakeoff/godot2/run.json --fps 120 --cam show --from 81.4 --to 86.38 --preroll 0.2 \
   --dump $S/out.pose.json --surf_every 4 --guitar natural --walk real --spread engine --fret hold --carriage vB2    # ~14 s
```
(`--strap v2` additionally needs a windowed run, ~6 min, GPU: `flock /tmp/vibesong-gpu.lock`.) Result of a full v7 run (windowed, preset v7 flags) vs
`bakeoff/godot/out/v7/godot.pose.json`: playthru qa 129 verdicts, 0 differ (2072 common numeric leaves, 320 differ at noise level, e.g. feet slide
2.69 -> 2.76 cm; the last dump sample is 86.35 instead of 86.375); joint positions at identical times: mean 0.41 mm max, 0.36 mm charlie, 2.8 mm jade
(max 21 / 20 mm; jade has ONE frame at 82.308 with RightToeBase off by 407 mm, p99 54 mm: probably the flight/foot-lock path, worth a look).
Without `--strap v2` (headless) 8 strap rows differ, as expected.

## Not done / open
- `cast/build.py`, `motion/bake.py` runs on the real assets (Blender) to confirm the new configs rebuild the shipped glbs/clips.
- Charlie hair `variants` P13 extra keys (cheekfix) have no schema slot.
- godot2 needs the set scene from the world port; then the first real Godot-vs-old-project parity run.

## Installed tools (2026-12-03)

Blender binary: `/home/jade/opt/blender-4.5.17-linux-x64/blender` (not on PATH). Add-ons live in `~/.config/blender/4.5/extensions/user_default/` and are enabled in the user prefs, so every `blender -b` picks them up. Running Blender processes are unaffected until restarted.

- **Faceit 2.3.73** (paid, bought by Jade): `~/.config/blender/4.5/extensions/user_default/faceit/` (extension id `bl_ext.user_default.faceit`; source zip `~/Downloads/faceit-release-v2.3.73.zip`). Headless: `blender -b file.blend --python script.py`, then call `bpy.ops.faceit.*` (174 operators exposed). Licence: GPL-3.0-or-later per its manifest (paid purchase; keep the zip private anyway).
- **Ucupaint 3.0.2**: `~/.config/blender/4.5/extensions/user_default/ucupaint/` (id `bl_ext.user_default.ucupaint`); download kept in `~/opt/dl/ucupaint/` (from extensions.blender.org, sha256 verified). Headless: enabled automatically; in a script check `bpy.context.preferences.addons.keys()` for `bl_ext.user_default.ucupaint`; it prints "Ucupaint 3.0.2 is registered!". Licence: GPL-3.0-or-later.
- **Rhubarb Lip Sync 1.14.0**: `/home/jade/opt/rhubarb-lip-sync/rhubarb` (zip in `~/opt/dl/rhubarb/`, from the official DanielSWolf GitHub release). Call: `/home/jade/opt/rhubarb-lip-sync/rhubarb -r phonetic -f json -o out.json in.wav` (`-r phonetic` needs no speech model and ignores language; the default recogniser, pocketSphinx, is English only). Tested only on a generated sine wav. Licence: MIT.

- **Auto-Rig Pro 3.79.25** (paid, bought by Jade; extension id `bl_ext.user_default.auto_rig_pro`): installed with `blender -b --command extension install-file -r user_default --enable ~/Downloads/auto_rig_pro_3.79.25.zip`; unzipped copy for inspection in `~/opt/dl/arp/`. Headless: enabled via the user prefs, 170 `bpy.ops.arp.*` operators are visible (`dir(bpy.ops.arp)`). A harmless "Cannot read ARP prefs" line prints at startup. Licence: manifest says GPL-2.0-or-later plus Royalty Free and CC0, but it is a paid product, so keep the zip private.
  - **ARP AI ("Smart" detection) 1.23**: `~/opt/arp_ai/` (`info.dat`, `inference/` with `front/side/top/fingers/facial` binaries and `*_model.pth`). Confirmed from ARP's code (`src/auto_rig_smart.py` `get_AI_path`, `src/auto_rig_prefs.py` "Install AI files..."): ARP reads the folder in the add-on pref `ai_presets_path` (default `~/Documents/AI`, which ARP's installer fills by unzipping into it). I set `ai_presets_path = ~/opt/arp_ai` in the user prefs; `AI_files_fingers_checked()` and `AI_files_check_version(1.23)` both return True. The `inference_*` binaries were chmod u+x and were NOT run (ARP launches them itself from `arp.smart` / `arp.guess_fingers`, so a first real run is untested). Licence: proprietary "Auto-Rig Pro AI" EULA (Lucas Veber EURL): one device at a time, no redistribution, no use to train competing models. Keep `~/opt/arp_ai/` out of git.
  - **Proxy Picker 1.1.11** (ARP's picker add-on, GPL-2.0-or-later): installed and enabled, id `bl_ext.user_default.proxy_picker`; zip contents are only `__init__.py` and `proxy_picker.py`.
  - **Not installed: `rig_tools_3.79.20.zip`** ("Auto-Rig Pro Tools", the lite product). Its own manifest says "Do not install it if the Auto-Rig Pro addon is already installed"; it registers the same `arp.*` operators as ARP full (e.g. `arp.clear_root_motion`), and ARP's `rig_functions.py` already has a workaround for "errors when rig_tools and arp are installed together". Skipped to avoid duplicate operators. Extracted to `~/opt/dl/arp_rigtools/` for reference only.
  - **Not installed: `io_scene_gltf2.zip`**: a bundle of three older glTF exporter add-on zips (`io_scene_gltf2_36/40/41.zip`, for Blender 3.6, 4.0, 4.1; the 4.1 one is glTF IO 4.1.63, June 2024). They would shadow Blender 4.5's built-in `io_scene_gltf2`. ARP's code does not reference them, but ARP's changelog shows it hooks the exporter (`gather_actions_hook`), so the bundle is most likely for older Blender versions' compatibility with ARP's glTF export; with 4.5 it is not needed. Blender's built-in exporter is untouched. Extracted to `~/opt/dl/arp_gltf/`.
  - ARP's docs URL: https://www.lucky3d.fr/auto-rig-pro/doc/ (I did not read the glTF page; the above is from the add-on's code and changelog).

- **UVPackmaster 4.1.4 PRO** (paid, bought by Jade): add-on `~/.config/blender/4.5/extensions/user_default/uvpackmaster4/` (id `bl_ext.user_default.uvpackmaster4`, installed from `~/Downloads/uvpackmaster4-addon-4.1.4.zip`); engine `~/opt/uvpm-engine/` (installed with `sh uvpm-engine-pro-4.1.4-linux-x86_64.run --accept --nox11 --target ~/opt/uvpm-engine`, no sudo; the vendor's default is `/opt/uvpackmaster/engine4`, which needs root, and its guide allows another path set via "Set Engine Path"). I accepted the engine's EULA through `--accept` since Jade bought it. Engine path was set with `bpy.ops.uvpackmaster4.set_engine_path(filepath="~/opt/uvpm-engine/release-4.1.4.uvpmi")` and saved in the user prefs, so every `blender -b` reports `engine_initialized=True` ("UVPackmaster Engine: 4.1.4 PRO"). The UI is in the N panel of the UV editor, not the 3D view. Verified headless on the default cube: after smart-unwrapping and shrinking the islands, this packed them back to fill the tile:
  ```
  bpy.context.scene.tool_settings.use_uv_select_sync = True   # in edit mode, all faces selected
  bpy.ops.uvpackmaster4.pack('EXEC_DEFAULT', mode_id='pack.single_tile')   # needs mode_id, else "Scenario id not found"
  ```
  Licence: proprietary engine EULA (`~/opt/uvpm-engine/EULA.rtf`, third-party notices in `THIRD-PARTY-LICENSES.txt`); add-on manifest says GPL-2.0-or-later. CPU only was tested; GPU packing was not tried.
- **NexTopo**: not installed. The download was the Windows build (`bin/nextopo_engine.exe`); waiting for the Linux build.
- **Instant Meshes** (BSD): official prebuilt Linux binary `~/opt/instant-meshes/"Instant Meshes"` (from wjakob README zip; download in `~/opt/dl/instant-meshes/`); batch CLI works with no display: `-o out.obj -f N -r 4 -p 4 -d -b in.obj` (pure-quad `-f` is x4 quads; `-D` for ~N). Spike results in `engine/checkpoints/instant_meshes_spike.md`, `bakeoff/remesh_spike/`. Blender QuadriFlow works headless only after Voxel -> Decimate on a closed mesh. QuadWild-BiMDF binaries downloaded to `~/opt/dl/quadwild/`, not yet run.
