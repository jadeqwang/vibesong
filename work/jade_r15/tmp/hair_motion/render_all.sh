#!/bin/bash
# usage: [SUF=_j1b] [MODES=spring] [CH=15] render_all.sh [clip ...]   renders out/<clip>_on and out/<clip>_off in 15-frame chunks, each through gpu_yield (shared GPU gate)
cd "$(dirname "$0")"; CH=${CH:-15}
for c in ${@:-run spin dance}; do
  nf=$(python3 -c "import json,math;c=json.load(open('cfg/$c.json'));print(int(math.floor((c['t1']-c['t0'])*c['fps']+1e-6)))")
  for mode in ${MODES:-spring nospring}; do
    o=out/${c}${SUF}_$([ $mode = spring ] && echo on || echo off)
    for ((f=0; f<nf; f+=CH)); do
      f1=$((f+CH)); [ $f1 -gt $nf ] && f1=$nf
      [ -f $o/bones_$(printf f%04d_f%04d $f $f1).json ] && continue
      ../../../../tools/collab/gpu_yield.sh ./godot_run.sh anim/$c$SUF.glb cfg/$c.json $o $f $f1 $mode | grep -E "heading|done|ERROR" | tr '\n' ' '; echo " [$c $mode $f-$f1]"
    done
  done
done
echo ALLDONE
