#!/bin/bash
set -eu
cd "$(dirname "$0")/.."
. ./env.sh
export XDG_DATA_HOME="$TMPDIR/data" XDG_CACHE_HOME="$TMPDIR/cache"
mkdir -p "$3"
grep -q 'window/size/no_focus=true' godot/project.godot
exec ../../../../tools/collab/gpu_yield.sh godot/render.sh "$1" "$2" "$3" ../opus_c7/body/ac_look.json
