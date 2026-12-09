#!/usr/bin/env bash
# Recreate final from oc7 and the saved fit. Use separate outputs to retain the delivered build.
set -euo pipefail
cd "$(dirname "$0")/.."
mkdir -p tmp build
. ./env.sh
py=../../.venv/bin/python
"$py" scripts/build.py ac9x_replay_base --chest
"$py" scripts/rebind.py ac9x_replay_wide ac9x_replay_base 3.5 ac9x7_base.json
"$py" scripts/finish.py ac9x_replay_wide ac9x_replay
cmp build/ac9x_replay.glb build/ac9_final.glb
cmp build/ac9x_replay_views.json build/ac9_final_views.json
cmp build/ac9x_replay_turn.json build/ac9_final_turn.json
