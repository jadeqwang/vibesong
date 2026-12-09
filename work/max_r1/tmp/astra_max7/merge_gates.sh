#!/bin/bash
set -euo pipefail
source "$(dirname "$0")/env.sh"
s=${1:-}
[[ $s == g || -z $s ]]
tag=eyes_am70$s
baseline=am80$s
[[ -e audit/$baseline ]] || ln -s "../../astra_max8/audit/$baseline" "audit/$baseline"
[[ -e build/$tag.glb ]] || ln -s "../tmp/$tag.glb" "build/$tag.glb"
./gates.sh "$tag" "$baseline" > "audit/${tag}_head.log" 2>&1
