#!/bin/bash
# One fresh reader with read-only access, told which anonymous plates to inspect.
set -euo pipefail
source "$(dirname "$0")/env.sh"
folder=$(realpath "$1")
label=$(basename "$folder")
focus=$2
(
 cd "$folder"
 claude -p --no-session-persistence --tools Read --allowedTools Read -- "Independently read each numbered plate in this directory, using Read on its absolute path. The directory is $folder and the filenames are $(find . -maxdepth 1 -type f -iname "*.png" -o -iname "*.jpg" | sort | xargs). Do not examine any other files. Each plate shows option A, approved drawing, option B. Judge closeness to drawing for $focus. Return JSON with filename, winner A/B/tie, confidence 1-5, and one concrete visual observation per plate. Identical images must tie. Treat visually indistinguishable choices as ties."
) > "audit/${label}_verdict.txt"
