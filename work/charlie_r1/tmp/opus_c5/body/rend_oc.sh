#!/bin/bash
# Private copy of Opus's patched viewer. Set up once so concurrent callers never rewrite it.
set -eu
D=$(cd "$(dirname "$0")" && pwd)
grep -q 'window/size/no_focus=true' "$D/godot/project.godot"
export TMPDIR="${TMPDIR:-$D/tmp}" XDG_DATA_HOME="$D/tmp/data" PYTHONDONTWRITEBYTECODE=1
exec "$D/../../../../../tools/collab/gpu_yield.sh" "$D/godot/render.sh" "$1" "$2" "$3" "${4:-$D/ac_look.json}"
