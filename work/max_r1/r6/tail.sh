#!/bin/bash
# r6/tail.sh BASE TAG : r6 finish = fit_expr on BASE (finish.sh step 1) -> eye tail BASE -> TAG (GLB level) -> neutral + expression scores + judge pairs + orbit sheet. No copies to the viewer (r6/deliver.sh TAG BASE does that).
cd /home/jade/Documents/vibesong/work/max_r1; B=$1; T=$2; export TMPDIR=$PWD/tmp
G='^W0|^I0|^INFO|^WARNING|^E0|^===|third_party|Warn|warn|hair surface'
[ -f build/${B}_expr_shots.json ] || flock /tmp/vibesong-gpu.lock .venv/bin/python r6/m/fit_expr6.py $B 2>&1 | grep -v -E "$G" | tail -3
E6="globe closedsnap csback=.04 csgain=1.04 lids socket=165,180,200 look hmid=11 hw=.5 hmo=50 hmol=56.6 hmor=53.9 hmil=12.4 hmir=14.2 sideh slo=.960 shi=.963 q34cards profbag pfront=40 chip=.418,.306 spots=.4553,.3512;.5282,.3525;.5721,.334 browser openexpr"
nice .venv/bin/python r6/tools/eyetail.py $B $T ${E6OPTS:-$E6} 2>&1 | grep -E "EYETAIL|E6|Error|line [0-9]"
nice -n 10 .venv/bin/python metric/run15_r6m.py $T 2>&1 | grep -v -E "$G" | grep "^head" | cut -c1-200
nice -n 10 .venv/bin/python metric/run15_r6m.py $T build/${T}_expr_shots.json 2>&1 | grep -v -E "$G" | grep "^head" | cut -c1-200
.venv/bin/python metric/judge_pairs.py $T 2>&1 | grep -v -E "$G" | tail -1
nice .venv/bin/python r6/orb.py $T 2>&1 | grep ORB
