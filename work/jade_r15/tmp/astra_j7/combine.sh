#!/bin/bash
set -euo pipefail
here=$(cd "$(dirname "$0")" && pwd)
export TMPDIR="$here/tmp" PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=2
mkdir -p "$TMPDIR"
exec "$here/../../.venv/bin/python" "$here/badge.py" "$@"
