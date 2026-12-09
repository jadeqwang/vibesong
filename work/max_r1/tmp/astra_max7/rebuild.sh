#!/bin/bash
set -euo pipefail
source "$(dirname "$0")/env.sh"
if ! PYTHONPATH="$TMPDIR/lib:$PYTHONPATH" "$PY" -c 'import fcl' 2>/dev/null; then
  uv pip install --no-cache --python "$PY" --target "$TMPDIR/lib" --no-deps python-fcl==0.7.0.11
fi
dest_dir=${1:-build}
mkdir -p "$dest_dir"
"$PY" tailor.py fabric
for pair in "om42a stand am70" "am60 guitar am70g"; do
  read -r base style tag <<< "$pair"
  "$PY" tailor.py "../astra_max5/build/$base.glb" "tmp/$style.glb"
  "$PY" clearance.py "tmp/$style.glb" "tmp/${style}_fit.glb"
  ./trial_shape.sh "$style"
  suffix=""; [[ $style != guitar ]] || suffix=g
  "$PY" finish_fabric.py "build/am78${suffix}.glb" "tmp/loom${suffix}.glb" "tmp/am77${suffix}_pattern.npz"
  "$PY" drawing_fabric.py "build/am78${suffix}.glb" "tmp/loom${suffix}.glb" "tmp/cloth${suffix}.glb"
  "$PY" elbow_gusset.py "build/am78${suffix}.glb" "tmp/cut${suffix}.glb" "tmp/am77${suffix}_pattern.npz"
  "$PY" front_fit.py "tmp/cut${suffix}.glb" "tmp/sewn${suffix}.glb"
  final="$dest_dir/$tag.glb"
  [[ $style != stand ]] || final=tmp/standing_textured.glb
  "$PY" finish_gusset.py "tmp/sewn${suffix}.glb" "tmp/cloth${suffix}.glb" "$final" "tmp/am77${suffix}_pattern.npz"
  if [[ $style == stand ]]; then
    "$PY" pin_standing.py "$final" "$dest_dir/$tag.glb" tmp/standing_textured_pattern.npz
  fi
done
