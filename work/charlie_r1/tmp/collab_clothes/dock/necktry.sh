#!/bin/bash
# neck review renders + sheet for a docked body tag: dock/necktry.sh TAG "header"
cd /home/jade/Documents/vibesong/work/charlie_r1/tmp/collab_clothes; T=$1; P=../../.venv/bin/python
$P male/xcc_posefix.py ../../build/p29x1.glb build/xcc_$T.glb male/shots_neck_old.json male/shots_neck_$T.json >/dev/null && $P male/xcc_posematch.py ../../build/p29x1.glb male/shots_neck_old.json build/xcc_$T.glb male/shots_neck_$T.json male/shots_neck_$T.json >/dev/null && $P dock/skinreview.py build/xcc_$T.glb build/xcc_${T}_skin.glb >/dev/null && cp build/xcc_${T}_base.npz build/xcc_${T}_skin_base.npz
./rend.sh build/xcc_$T.glb male/shots_neck_$T.json r_$T ../../build/p29x1_look.json > rend_$T.log 2>&1
./rend.sh build/xcc_${T}_skin.glb male/shots_neck_$T.json r_${T}_skin ../../build/p29x1_look.json > rend_${T}s.log 2>&1
$P dock/necksheet.py $T view/neck_$T.jpg "$2"
