#!/bin/bash
# run_ov.sh MODEL [NOCAP]: two-pass overlay eval (pass 1 at drawing threshold -> supervised cap/skin threshold -> pass 2)
cd "$(dirname "$0")"; M=$1; PY="uv run --quiet --with pillow --with numpy python"
if [ "$2" = nocap ]; then NOCAP=1 $PY ov.py eval/$M tex 0 > eval/$M/ov.log; cat eval/$M/ov.log; exit; fi
$PY ov.py eval/$M tex 1.28 > /dev/null; t=$($PY thr.py eval/$M 2>/dev/null); $PY ov.py eval/$M tex $t > eval/$M/ov.log; echo "== $M thr $t"; cat eval/$M/ov.log
