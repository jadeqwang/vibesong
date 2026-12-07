#!/bin/bash
# r23/packs.sh : mixed-candidate packs vs r23b (=r22x1). Selection: whole head d640>=40 (r21 rule, tmp/r23/diff_*.json); 2x crop changed px>=40 (tmp/r23/cropdiff.json);
# strips >=40 changed px over 9 frames at 200 px. Each list shuffled (seed 23) and split alternately into a/b packs.
cd /home/jade/Documents/vibesong/work/max_r1
eval $(.venv/bin/python - <<'PY'
import json, random
r = random.Random(23); D = {t: json.load(open(f'tmp/r23/diff_{t}.json')) for t in ('r23l', 'r23e', 'r23c', 'r23m')}; C = json.load(open('tmp/r23/cropdiff.json'))
wh = [f'{t}:{n}' for t in D for n, v in D[t]['views'].items() if v['d640'] >= 40]
ey = [f'{t}:{n}' for t in C for n, v in C[t].items() if v >= 40]
bl = [f'{t}:{n}' for t in D for n, v in D[t]['strips'].items() if v >= 40]
for k, L in (('WH', wh), ('EY', ey), ('BL', bl)):
    L = sorted(L); r.shuffle(L); print(f'{k}A={",".join(L[0::2])}; {k}B={",".join(L[1::2])}; {k}N={len(L)};')
PY
)
echo WH $WHN EY $EYN BL $BLN
for x in a b; do X=${x^^}; eval W=\$WH$X E=\$EY$X Bl=\$BL$X
  .venv/bin/python r23/mkpack.py tmp/r23/pk_wh$x tmp/r23/o_r23b 'tmp/r23/o_{}' mode=wh seed=$((23+${#x}+$([ $x = a ] && echo 0 || echo 1))) names=$W
  .venv/bin/python r23/mkpack.py tmp/r23/pk_ey$x tmp/r23/o_r23b 'tmp/r23/o_{}' mode=ey seed=$((23+${#x}+$([ $x = a ] && echo 0 || echo 1))) names=$E
  R23_NAMES=$Bl .venv/bin/python r23/strippack.py tmp/r23/o_r23b 'tmp/r23/o_{}' tmp/r23/pk_bl$x 23 kind=b
done
