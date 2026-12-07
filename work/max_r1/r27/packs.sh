#!/bin/bash
# r27/packs.sh : per-change packs vs r27b (=r26x1), pattern r26/packs.sh. Selection per tag: wh d640>=40, ey 2x crop >=40, blink strips >=40 (both tags), far turn strips (50-64/2) >=40 (occ);
# from tmp/r27/diff_*.json; packs over 48 pairs thinned to 48 by even spacing over sorted names. Own seed per pack. o=r27o (aw12occ), v=r27v (aw12sliver).
cd /home/jade/Documents/vibesong/work/max_r1
eval $(.venv/bin/python - <<'PY'
import json
TG = dict(o='r27o', v='r27v'); D = {t: json.load(open(f'tmp/r27/diff_{t}.json')) for t in TG.values()}
def cap(L, n=48): return L if len(L) <= n else [L[round(i * (len(L) - 1) / (n - 1))] for i in range(n)]
def sel(t, F): return cap(sorted(f'{t}:{n}' for n, v in D[t]['views'].items() if v[F] >= 40))
def st(t, K): return cap(sorted(f'{t}:{n}' for n, v in D[t][K].items() if v >= 40))
P = {}
for c, t in TG.items():
    P[f'wh{c}'] = sel(t, 'd640'); P[f'ey{c}'] = sel(t, 'crop'); P[f'bl{c}'] = st(t, 'strips')
    if c == 'o': P['tfo'] = st(t, 'turns')
for k, v in P.items(): print(f'{k.upper()}={",".join(v)}; N{k.upper()}={len(v)};')
PY
)
i=0; for k in who eyo whv eyv; do i=$((i+1)); K=${k^^}; N=N$K; M=${k:0:2}; echo $k ${!N}
  [ "${!N}" -gt 0 ] || continue
  .venv/bin/python r27/mkpack.py tmp/r27/pk_$k tmp/r27/o_r27b 'tmp/r27/o_{}' mode=$M seed=27$i names=${!K}; .venv/bin/python r27/prompts.py pk_$k $M ${!N}; done
for k in blo blv; do i=$((i+1)); K=${k^^}; N=N$K; echo $k ${!N}; [ "${!N}" -gt 0 ] || continue
  R27_NAMES=${!K} .venv/bin/python r27/strippack.py tmp/r27/o_r27b 'tmp/r27/o_{}' tmp/r27/pk_$k 27$i kind=b; .venv/bin/python r27/prompts.py pk_$k b ${!N}; done
echo tfo $NTFO; [ "$NTFO" -gt 0 ] && { R27_NAMES=$TFO .venv/bin/python r27/strippack.py tmp/r27/o_r27b 'tmp/r27/o_{}' tmp/r27/pk_tfo 2799 kind=tf; .venv/bin/python r27/prompts.py pk_tfo tf $NTFO; }
echo PACKSDONE
