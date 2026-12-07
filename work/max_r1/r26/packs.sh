#!/bin/bash
# r26/packs.sh : per-change packs vs r26b (=r25x1). Selection per tag: wh d640>=40, ey 2x crop >=40, blink strips >=40 (arc/taper/skin), far turn strips (50-62/2) >=40 (far);
# from tmp/r26/diff_*.json; packs over 48 pairs are thinned to 48 by even spacing over the sorted (closure, side, yaw, pitch) names. Own seed per pack.
cd /home/jade/Documents/vibesong/work/max_r1
eval $(.venv/bin/python - <<'PY'
import json
TG = dict(f='r26f', a='r26a', t='r26t', k='r26k'); D = {t: json.load(open(f'tmp/r26/diff_{t}.json')) for t in TG.values()}
def cap(L, n=48): return L if len(L) <= n else [L[round(i * (len(L) - 1) / (n - 1))] for i in range(n)]
def sel(t, F): return cap(sorted(f'{t}:{n}' for n, v in D[t]['views'].items() if v[F] >= 40))
def st(t, K): return cap(sorted(f'{t}:{n}' for n, v in D[t][K].items() if v >= 40))
P = {}
for c, t in TG.items():
    P[f'wh{c}'] = sel(t, 'd640'); P[f'ey{c}'] = sel(t, 'crop')
    if c == 'f': P['tff'] = st(t, 'turns')
    else: P[f'bl{c}'] = st(t, 'strips')
for k, v in P.items(): print(f'{k.upper()}={",".join(v)}; N{k.upper()}={len(v)};')
PY
)
i=0; for k in whf eyf wha eya wht eyt whk eyk; do i=$((i+1)); K=${k^^}; N=N$K; M=${k:0:2}; echo $k ${!N}
  [ "${!N}" -gt 0 ] || continue
  .venv/bin/python r26/mkpack.py tmp/r26/pk_$k tmp/r26/o_r26b 'tmp/r26/o_{}' mode=$M seed=26$i names=${!K}; .venv/bin/python r26/prompts.py pk_$k $M ${!N}; done
for k in bla blt blk; do i=$((i+1)); K=${k^^}; N=N$K; echo $k ${!N}; [ "${!N}" -gt 0 ] || continue
  R26_NAMES=${!K} .venv/bin/python r26/strippack.py tmp/r26/o_r26b 'tmp/r26/o_{}' tmp/r26/pk_$k 26$i kind=b; .venv/bin/python r26/prompts.py pk_$k b ${!N}; done
echo tff $NTFF; [ "$NTFF" -gt 0 ] && { R26_NAMES=$TFF .venv/bin/python r26/strippack.py tmp/r26/o_r26b 'tmp/r26/o_{}' tmp/r26/pk_tff 2699 kind=tf; .venv/bin/python r26/prompts.py pk_tff tf $NTFF; }
echo PACKSDONE
