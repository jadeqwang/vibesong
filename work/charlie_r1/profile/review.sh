#!/bin/bash
set -eu
cd "$(dirname "$0")/.."
tag=$1
where=metric/out/$tag
mkdir -p "$where"
export OMP_NUM_THREADS=2 OPENBLAS_NUM_THREADS=2
.venv/bin/python - "$tag" <<'PY'
import json,sys
t=sys.argv[1]
views=sum([json.load(open(f'build/{t}_{p}.json')) for p in ['shots','expr_shots','extra_shots']],[])
json.dump([dict(views[0],name='zz_settle')]+views,open(f'profile/{t}_review.json','w'))
PY
bash profile/render_cpu.sh "$tag" "profile/${tag}_review.json" "$where" > profile/"$tag"_sw.log 2>&1
nice -n 10 .venv/bin/python profile/cpu_score.py run15.py "$tag" > profile/"$tag"_neutral.log 2>&1
nice -n 10 .venv/bin/python profile/cpu_score.py run15.py "$tag" build/"${tag}_expr_shots.json" > profile/"$tag"_expressions.log 2>&1
