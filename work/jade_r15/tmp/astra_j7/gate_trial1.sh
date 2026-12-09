#!/bin/bash
set -euo pipefail
source "$(dirname "$0")/tools_env.sh"
export J7_SCORE_GLB=tmp/trial1.glb
./render.sh "$J7_SCORE_GLB" ../opus_j5/audit/head_shots.json audit/proof/trial1 >tmp/head_trial1.log 2>&1
mkdir -p audit/proof/trial1_masked
cp audit/proof/trial1/head_*.png audit/proof/trial1_masked/
./score.sh trial1
# The trial changed only the jacket atlas on J6, so its garment ID pass is identical.
./score.sh trial1_masked ../astra_j6/audit/id_aj6_core_j1c
