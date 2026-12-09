#!/bin/bash
# rend.sh TAG : render build/TAG.glb with build/TAG_views.json into r_TAG (+ r_TAGid links)
set -eu
cd "$(dirname "$0")"
export TMPDIR="$PWD/tmp"
t=$1
./rend_oc.sh "build/$t.glb" "build/${t}_views.json" "r_$t" > "tmp/rend_$t.log" 2>&1
mkdir -p "r_${t}id"
for i in 0 1 2 3; do test -s "r_$t/id_xcc_body_p$i.png"; ln -sf "../r_$t/id_xcc_body_p$i.png" "r_${t}id/xcc_body_p$i.png"; done
echo done $t
