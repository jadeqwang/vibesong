#!/bin/bash
# round 2 render+proof chain: round2.sh BARE_TAG DRESSED_TAG [steps]  (log audit/r2_BARE.log). All Godot through gpu_yield, identical shot lists.
D=/home/jade/Documents/vibesong/work/max_r1/tmp/collab_clothes; N=$D/neck_fable; B=$1; C=$2; ST=${3:-body base proof dressed}; PY=$D/../../.venv/bin/python; Y=/home/jade/Documents/vibesong/tools/collab/gpu_yield.sh
L24=/home/jade/Documents/vibesong/work/max_r1/build/r24x1_look.json; cd $N
$PY xmn_tiltshots.py $D/audit/body_x63.json audit/body_$B.json build/${B}_rigbody.json cam; $PY xmn_tiltshots.py $D/audit/body_x63.json audit/bodypose_$B.json build/${B}_rigbody.json pose
$PY xmn_tiltshots.py $D/audit/scored_x63.json audit/scored_$B.json build/${B}_rigbody.json head
r() { mkdir -p audit/out/$1/$2; $Y $D/godot_xmc/render.sh build/$1.glb $3 audit/out/$1/$2 $4 | tail -3; echo "R2_RENDER $1 $2 $(ls audit/out/$1/$2 | wc -l)"; }
sc() { (cd /home/jade/Documents/vibesong/work/max_r1 && $Y flock /tmp/vibesong-gpu.lock .venv/bin/python "$@" 2>&1 | grep -vE "^W0|^I0|INFO|WARN|^E0|third_party|===" | tail -4); }
for s in $ST; do case $s in
body) r $C body audit/body_$B.json $D/audit/xmc_look.json; r $B body audit/body_$B.json $L24;;
base) [ -d audit/out/xmn10/scored_x63 ] || r xmn10 scored_x63 $D/audit/scored_x63.json $L24;;
proof) r $B scored audit/scored_$B.json $L24
  $PY $D/audit/xmc_maxdiff.py $N/audit/out/xmn10/scored_x63 $N/audit/out/$B/scored $N/audit/${B}_scored_diff_xmn10.json | tail -16
  sc $D/audit/xmc_score.py $N/audit/out/$B/scored $N/audit/out/$B/scores_head.json; echo BARE; $PY $D/audit/xmc_cells.py $N/audit/out/$B/scores_head.json | tail -2;;
dressed) r $C scored audit/scored_$B.json $D/audit/xmc_look.json; r $C scored_id audit/scored_$B.json $D/audit/xmc_look_id.json
  $PY $D/audit/xmc_headproof.py $N/audit/out/$C/scored $N/audit/out/$C/scored_id $N/audit/out/$B/scored $N/audit/${C}_headproof_pixels.json | tail -16
  sc $D/audit/xmc_score.py $N/audit/out/$C/scored $N/audit/out/$C/scores_head.json; echo UNMASKED; $PY $D/audit/xmc_cells.py $N/audit/out/$C/scores_head.json | tail -2
  sc $D/audit/xmc_score_masked.py $N/audit/out/$C/scored $N/audit/out/$C/scores_head_masked.json $N/audit/out/$C/scored_id; echo MASKED; $PY $D/audit/xmc_cells.py $N/audit/out/$C/scores_head_masked.json | tail -2;;
esac; done
echo R2_DONE $B $C
