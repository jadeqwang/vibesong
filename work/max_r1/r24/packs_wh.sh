#!/bin/bash
# r24/packs_wh.sh MODE(wh|ey) : per-change packs vs r24b (=r23x1). Selection: wh d640>=40, ey 2x crop >=40 (tmp/r24/diff_*.json).
# lidlocal list shuffled (seed 24) split alternately into packs l a/b; reg + rim mixed into one pack rm.
cd /home/jade/Documents/vibesong/work/max_r1; M=$1; F=$([ $M = wh ] && echo d640 || echo crop)
eval $(.venv/bin/python - $F <<'PY'
import json, random, sys
F = sys.argv[1]; r = random.Random(24); D = {t: json.load(open(f'tmp/r24/diff_{t}.json'))['views'] for t in ('r24r', 'r24l', 'r24m')}
L = sorted(f'r24l:{n}' for n, v in D['r24l'].items() if v[F] >= 40); r.shuffle(L)
RM = sorted(f'{t}:{n}' for t in ('r24r', 'r24m') for n, v in D[t].items() if v[F] >= 40)
print(f'LA={",".join(L[0::2])}; LB={",".join(L[1::2])}; RM={",".join(RM)}; NLA={len(L[0::2])}; NLB={len(L[1::2])}; NRM={len(RM)};')
PY
)
echo $M LA $NLA LB $NLB RM $NRM
.venv/bin/python r24/mkpack.py tmp/r24/pk_${M}la tmp/r24/o_r24b 'tmp/r24/o_{}' mode=$M seed=241 names=$LA
.venv/bin/python r24/mkpack.py tmp/r24/pk_${M}lb tmp/r24/o_r24b 'tmp/r24/o_{}' mode=$M seed=242 names=$LB
.venv/bin/python r24/mkpack.py tmp/r24/pk_${M}rm tmp/r24/o_r24b 'tmp/r24/o_{}' mode=$M seed=243 names=$RM
.venv/bin/python r24/prompts.py pk_${M}la $M $NLA; .venv/bin/python r24/prompts.py pk_${M}lb $M $NLB; .venv/bin/python r24/prompts.py pk_${M}rm $M $NRM
