#!/bin/bash
# tmp/collab_ear/score.sh TAG [SRC=p19e3] : COLLAB copy of tmp/p15/nv.sh. TAG glb = tmp/collab_ear/TAG.glb (hardlinked to build/TAG.glb), base npz + look from SRC
# (geometry unchanged). Scored render goes through the low-priority GPU gate; scoring on CPU. Then: .venv/bin/python tmp/p14/lp.py p19e3 TAG ; .venv/bin/python tmp/p9/cells.py TAG
set -eu
cd /home/jade/Documents/vibesong/work/charlie_r1; export TMPDIR=$PWD/tmp OMP_NUM_THREADS=2 OPENBLAS_NUM_THREADS=2
T=$1; S=${2:-p19e3}
case "$T" in xc*) ;; *) echo "xc tags only" >&2; exit 2;; esac
ln -f tmp/collab_ear/$T.glb build/$T.glb; ln -f build/${S}_base.npz build/${T}_base.npz; cp build/${S}_look.json build/${T}_look.json
cp build/o510_shots.json build/${T}_shots.json; cp build/matched_expr_shots.json build/${T}_expr_shots.json; cp build/matched_extra_shots.json build/${T}_extra_shots.json
.venv/bin/python - $T <<'PY'
import json,sys
t=sys.argv[1]
v=sum([json.load(open(f'build/{t}_{p}.json')) for p in ['shots','expr_shots','extra_shots']],[])
json.dump([dict(v[0],name='zz_settle')]+v,open(f'tmp/collab_ear/{t}_all.json','w'))
PY
mkdir -p metric/out/$T
../../tools/collab/gpu_yield.sh godot/render.sh build/$T.glb tmp/collab_ear/${T}_all.json metric/out/$T build/${T}_look.json > tmp/collab_ear/${T}_render.log 2>&1
nice -n 19 .venv/bin/python profile/cpu_score.py run15.py $T > tmp/collab_ear/${T}_neutral.log 2>&1
nice -n 19 .venv/bin/python profile/cpu_score.py run15.py $T build/${T}_expr_shots.json > tmp/collab_ear/${T}_expr.log 2>&1
echo done $T
