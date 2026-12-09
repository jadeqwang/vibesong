#!/usr/bin/env bash
# Recreate private runtime copies from the oc7 validation installation.
set -euo pipefail
cd "$(dirname "$0")/.."
mkdir -p tmp proof/tmp proof/build proof/metric/out
for dst in . proof; do
  if [[ ! -d "$dst/godot" ]]; then cp -R ../opus_c7/body/godot "$dst/godot"; fi
  if [[ ! -f "$dst/gpu.sh" ]]; then cp ../opus_c7/body/gpu.sh "$dst/gpu.sh"; fi
  grep -qx 'window/size/no_focus=true' "$dst/godot/project.godot"
done
if [[ ! -d proof/ac_jolt ]]; then cp -R ../opus_c7/body/ac_jolt proof/ac_jolt; fi
grep -qx 'window/size/no_focus=true' proof/ac_jolt/project.godot
for name in ac_cells.py ac_masked.py ac_run15.py ac_look.json; do
  if [[ ! -f proof/$name ]]; then cp "../opus_c7/head/$name" "proof/$name"; fi
done
if [[ ! -e proof/metric/ref ]]; then ln -s "$(realpath ../opus_c7/head/metric/ref)" proof/metric/ref; fi
