#!/bin/bash
# r25/packs.sh : per-change packs vs r25b (=r24x1). Selection: wh d640>=40, ey 2x crop >=40, blink strips >=40 (partial, shut), turn strips >=40 (far tf, profile tp) from tmp/r25/diff_*.json.
# Packs: whp (partial) whm (shut+profile) whf (far); eyp eyq eysf (shut+far); bl (partial+shut blink strips); tf (far turn 46-62/2); tp (profile turn 90-130/4).
cd /home/jade/Documents/vibesong/work/max_r1
eval $(.venv/bin/python - <<'PY'
import json
D = {t: json.load(open(f'tmp/r25/diff_{t}.json')) for t in ('r25p', 'r25s', 'r25q', 'r25f')}
def sel(tags, F): return sorted(f'{t}:{n}' for t in tags for n, v in D[t]['views'].items() if v[F] >= 40)
def st(tags, K): return sorted(f'{t}:{n}' for t in tags for n, v in D[t][K].items() if v >= 40)
P = dict(whp=sel(['r25p'], 'd640'), whm=sel(['r25s', 'r25q'], 'd640'), whf=sel(['r25f'], 'd640'), eyp=sel(['r25p'], 'crop'), eyq=sel(['r25q'], 'crop'), eysf=sel(['r25s', 'r25f'], 'crop'),
         bl=st(['r25p', 'r25s'], 'strips'), tf=st(['r25f'], 'turns'), tp=st(['r25q'], 'tprof'))
for k, v in P.items(): print(f'{k.upper()}={",".join(v)}; N{k.upper()}={len(v)};')
PY
)
echo whp $NWHP whm $NWHM whf $NWHF eyp $NEYP eyq $NEYQ eysf $NEYSF bl $NBL tf $NTF tp $NTP
i=0; for k in whp whm whf eyp eyq eysf; do i=$((i+1)); K=${k^^}; N=N$K; M=${k:0:2}
  .venv/bin/python r25/mkpack.py tmp/r25/pk_$k tmp/r25/o_r25b 'tmp/r25/o_{}' mode=$M seed=25$i names=${!K}; .venv/bin/python r25/prompts.py pk_$k $M ${!N}; done
R25_NAMES=$BL .venv/bin/python r25/strippack.py tmp/r25/o_r25b 'tmp/r25/o_{}' tmp/r25/pk_bl 257 kind=b; .venv/bin/python r25/prompts.py pk_bl b $NBL
R25_NAMES=$TF .venv/bin/python r25/strippack.py tmp/r25/o_r25b 'tmp/r25/o_{}' tmp/r25/pk_tf 258 kind=tf; .venv/bin/python r25/prompts.py pk_tf tf $NTF
R25_NAMES=$TP .venv/bin/python r25/strippack.py tmp/r25/o_r25b 'tmp/r25/o_{}' tmp/r25/pk_tp 259 kind=tp; .venv/bin/python r25/prompts.py pk_tp tp $NTP
