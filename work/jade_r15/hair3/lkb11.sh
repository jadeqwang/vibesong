#!/bin/bash
# lkb11.sh RUN 'NAME:k=v;k=v' ... : r11 = lkb10.sh with shots from shots8.json (zoom shots allowed: VIEWS may name hairline_head_front, pear_head_profile_l, ...) and a hard stop when the shot list cannot be written
# (r11 FOUND: a missing shots file makes the viewer hang WITH the GPU lock held until the 900 s timeout). Env G (glb tag), VIEWS, GDV, LK as lkb10.sh.
cd /home/jade/Documents/vibesong/work/jade_r15/hair3; RUN=$1; shift; rm -f out/lkb_${RUN}_shots.json
../.venv/bin/python - "$RUN" "${VIEWS:-head_front head_q34_l head_profile_l}" "$@" <<'P' || { echo "lkb11: shot list failed, not rendering"; exit 1; }
import json, sys
run, views = sys.argv[1], sys.argv[2].split(); S = {s['name']: s for s in json.load(open('shots8.json'))}
o = [dict(S[views[0]], name='zz_settle')]
for a in sys.argv[3:]:
    n, kv = a.split(':', 1); h = {}
    for x in kv.split(';'):
        if x: k, v = x.split('='); h[k] = json.loads(v)
    for v in views: o.append(dict(S[v], name=f'{n}__{v}', look=dict(hair=h)))
json.dump(o, open(f'out/lkb_{run}_shots.json', 'w'))
P
[ -s out/lkb_${RUN}_shots.json ] && [ -s out/${G:-k0q}.glb ] && [ -s ${LK:-out/look8_q8.json} ] || { echo "lkb11: missing input"; exit 1; }
rm -rf out/lkb_$RUN; nice ${GDV:-godot10}/render.sh out/${G:-k0q}.glb out/lkb_${RUN}_shots.json out/lkb_$RUN ${LK:-out/look8_q8.json} | grep -iE "error|fail" | head -5
for a in "$@"; do n=${a%%:*}; mkdir -p out/lk_$n; for f in out/lkb_$RUN/${n}__*.png; do mv $f out/lk_$n/$(basename ${f#*__}); done; done
