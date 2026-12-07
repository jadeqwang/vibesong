#!/bin/bash
cd /home/jade/Documents/vibesong/work/max_r1/tmp/collab_clothes
until grep -q "AUDIT_DONE xmc3 body" audit/run1.log; do sleep 15; done
./audit/run_audit.sh xmc5 $PWD/build/xmc5.glb
