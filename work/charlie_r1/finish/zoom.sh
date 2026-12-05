#!/bin/bash
set -eu
cd "$(dirname "$0")/.."
t=$1
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=2
.venv/bin/python profile/zoom.py "$t"
.venv/bin/python - "$t" <<'PY'
import json,sys
t=sys.argv[1];s=json.load(open(f'profile/{t}_zooms.json'))[1:]
for j in (0,1):
    p=s[:4] if j==0 else s[4:];json.dump([dict(p[0],name='zz_settle')]+p,open(f'finish/{t}_z{j}.json','w'))
PY
for id in 0 1;do
 sleep 2
 exec 9>/tmp/vibesong-gpu.lock;flock 9
 while [[ $(nvidia-smi --query-gpu=memory.used --format=csv,noheader,nounits | head -1) -ge 11500 ]];do flock -u 9;sleep 4;flock 9;done
 nice -n 10 timeout 100 "$HOME/opt/godot-4.7.2/Godot_v4.7.2-stable_linux.x86_64" --position 7680,2160 --path godot -- --glb "$PWD/build/$t.glb" --shots "$PWD/finish/${t}_z$id.json" --out "$PWD/metric/out/$t/region" --look "$PWD/build/${t}_look.json" >> finish/"$t"_zoom.log 2>&1
 flock -u 9
done
nice -n 10 .venv/bin/python profile/zoom.py "$t" score > finish/"$t"_regions.log 2>&1
