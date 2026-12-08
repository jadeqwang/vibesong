#!/bin/bash
# usage: run_audit.sh TAG GLB [sets...]  -> audit/out/TAG/<set>/  (renders through the low-priority GPU gate, isolated Godot copy)
D=/home/jade/Documents/vibesong/work/max_r1/tmp/collab_clothes
TAG=$1; GLB=$2; shift 2; SETS=${@:-scored orbit body}
LOOK=${XMC_LOOK:-/home/jade/Documents/vibesong/work/max_r1/build/r24x1_look.json}   # XMC_LOOK: r24x1 look + matte MaxShirt/MaxJeans/MaxShoes (audit/xmc_look.json)
for s in $SETS; do
  mkdir -p $D/audit/out/$TAG/$s
  /home/jade/Documents/vibesong/tools/collab/gpu_yield.sh $D/godot_xmc/render.sh $GLB $D/audit/$s.json $D/audit/out/$TAG/$s $LOOK
  echo "AUDIT_DONE $TAG $s $(ls $D/audit/out/$TAG/$s | wc -l)"
done
