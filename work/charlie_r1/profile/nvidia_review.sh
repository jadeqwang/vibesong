#!/bin/bash
# Queue once behind other teams, yield between short sets of four shots.
set -eu
cd "$(dirname "$0")/.."
tag=$1
dest=$2
mkdir -p "$dest"
.venv/bin/python - "$tag" <<'PY'
import json,sys
t=sys.argv[1]
views=sum([json.load(open(f'build/{t}_{n}.json')) for n in ['shots','expr_shots','extra_shots']],[])
for i in range(0,len(views),4):
    part=views[i:i+4];json.dump([dict(part[0],name='zz_settle')]+part,open(f'profile/{t}_batch{i//4}.json','w'))
PY
for f in profile/"${tag}"_batch?.json; do
  while true; do
    sleep 2
    exec 9>/tmp/vibesong-gpu.lock
    flock 9
    if [[ $(nvidia-smi --query-gpu=memory.used --format=csv,noheader,nounits | head -1) -lt 11500 ]]; then break; fi
    flock -u 9
  done
  nice -n 10 timeout 120 "$HOME/opt/godot-4.7.2/Godot_v4.7.2-stable_linux.x86_64" --position 7680,2160 --path godot -- --glb "$PWD/build/$tag.glb" --shots "$PWD/$f" --out "$PWD/$dest" --look "$PWD/build/${tag}_look.json" >> profile/"$tag"_nvidia.log 2>&1
  flock -u 9
done
