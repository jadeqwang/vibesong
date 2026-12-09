#!/bin/bash
# Each original group starts a new Godot process. This preserves expression settle history.
set -eu
d=$(pwd)
for s in render render_expr; do
 "$d/godot/render.sh" "$1" "$d/../opus_c3/build/oc02_$s.json" "$2" "$3"
done
