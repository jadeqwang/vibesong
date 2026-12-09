#!/bin/bash
set -euo pipefail
src=$(realpath "$1"); dst=$(realpath -m "$2")
source "$(dirname "$0")/env.sh"
"$PY" combine.py "$src" "$dst"
