#!/bin/bash
# Render canonical frames, then give the GPU back before queuing the scorer.
set -eu
cd "$(dirname "$0")"
source env.sh
"$PY" setup_review.py
./render.sh "$2" out/canon.json "proof/$1" ../../jade_r15/tmp/opus_j5/audit/aj_look.json
./score_render.sh "$1" "$2"
