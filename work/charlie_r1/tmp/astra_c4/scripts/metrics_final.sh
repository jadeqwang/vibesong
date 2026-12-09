#!/bin/bash
set -eu
cd "$(dirname "$0")/.."
source env.sh
tag=$1
p=../../.venv/bin/python
PYTHONPATH="$PWD/shoes:$PYTHONPATH" "$p" scripts/combined_measures.py "$tag"
"$p" ../opus_c3/scripts/oc_headmeas.py oc02 "$tag" > "${tag}_hair.json"
"$p" sleeve/stitch_measure.py drawing r_oc02 "r_$tag" > "${tag}_cuff.json"
"$p" scripts/outline_sheet.py "$tag"
