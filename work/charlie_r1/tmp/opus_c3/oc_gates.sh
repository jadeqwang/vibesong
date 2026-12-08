#!/bin/bash
# renders: 4 views (+id) and the 13 head portraits (dressed + id) for a tag; bare reused from ac18 (byte-identical bare GLB)
set -u
cd "$(dirname "$0")"; t=$1
./rend_oc.sh build/$t.glb tmp/all8boot.json r_$t > tmp/r_$t.log 2>&1; mkdir -p r_${t}id; for i in 0 1 2 3; do mv r_$t/id_xcc_body_p$i.png r_${t}id/xcc_body_p$i.png; done
for r in render render_expr; do for g in dressed id; do ./ac1_gate.sh $t $r $g > tmp/gate_${t}_${r}_$g.log 2>&1; done; done
rm -rf metric/out/${t}_bare; cp -a ../astra_body/metric/out/ac18_bare metric/out/${t}_bare
echo DONE $t
