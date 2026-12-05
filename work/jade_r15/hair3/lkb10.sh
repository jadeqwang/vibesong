#!/bin/bash
# lkb10.sh RUN 'NAME:k=v;k=v' ['NAME2:...' ...] : r10 batched look / shader test = ONE Godot run (one GPU hold) for several hair-look variants, via the viewer's per-shot "look" override.
# Env: G=glb tag in out/ (default k0q = i20 on q8), VIEWS="head_front head_q34_l head_profile_l" , GDV=viewer dir (default godot10 = private copy). -> out/lk_NAME/<view>.png + tone10 stats. render.sh takes the GPU lock itself.
cd /home/jade/Documents/vibesong/work/jade_r15/hair3; RUN=$1; shift
../.venv/bin/python - "$RUN" "${VIEWS:-head_front head_q34_l head_profile_l}" "$@" <<'P'
import json, sys
run, views = sys.argv[1], sys.argv[2].split(); S = {s['name']: s for s in json.load(open('../build/q8_shots.json'))}
o = [dict(S[views[0]], name='zz_settle')]
for a in sys.argv[3:]:
    n, kv = a.split(':', 1); h = {}
    for x in kv.split(';'):
        if x: k, v = x.split('='); h[k] = json.loads(v)
    for v in views: o.append(dict(S[v], name=f'{n}__{v}', look=dict(hair=h)))
json.dump(o, open(f'out/lkb_{run}_shots.json', 'w'))
P
rm -rf out/lkb_$RUN; nice ${GDV:-godot10}/render.sh out/${G:-k0q}.glb out/lkb_${RUN}_shots.json out/lkb_$RUN ${LK:-out/look8_q8.json} | grep -iE "error|fail" | head -5
for a in "$@"; do n=${a%%:*}; mkdir -p out/lk_$n; for f in out/lkb_$RUN/${n}__*.png; do mv $f out/lk_$n/$(basename ${f#*__}); done; ../.venv/bin/python tone10.py out/lk_$n; done
