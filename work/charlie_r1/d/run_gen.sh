#!/bin/bash
# run_gen.sh PRESET : one fal multi-view call (key from ~/.config/fal/env, never printed)
set -a; . ~/.config/fal/env; set +a
cd "$(dirname "$0")"; mkdir -p gen
uv run --quiet --with fal-client python gen3d.py "$1" > gen/$1.log 2>&1
