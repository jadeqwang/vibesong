#!/bin/bash
# tmp/collab_ear/rend.sh GLB LOOK OUTDIR SHOTPREFIX [PROJECT] : render every SHOTPREFIX_NN.json batch through the low-priority GPU gate
# (tools/collab/gpu_yield.sh; never render.sh directly). PROJECT defaults to the shared godot project (read-only use).
set -u; cd /home/jade/Documents/vibesong/work/charlie_r1
G=$1; L=$2; O=$3; PRE=$4; P=${5:-godot}; mkdir -p $O
for b in ${PRE}_[0-9][0-9].json; do
  n=$(python3 -c "import json,sys;print(len(json.load(open(sys.argv[1]))))" $b)
  for try in 1 2 3; do
    ../../tools/collab/gpu_yield.sh $P/render.sh $G $b $O $L >> $O/_rend.log 2>&1
    miss=$(python3 -c "import json,sys,os;print(sum(not os.path.exists(f'{sys.argv[2]}/{s[\"name\"]}.png') for s in json.load(open(sys.argv[1]))))" $b $O)
    [ "$miss" = 0 ] && break
    echo "retry $b miss=$miss" >> $O/_rend.log
  done
  echo "$(date +%H:%M:%S) $b n=$n miss=$miss" >> $O/_progress.txt
done
echo DONE >> $O/_progress.txt
