#!/bin/bash
# r4base.sh TAG [extra viewpaint args] : r4 recipe = r3base (m60: xmax=.075) + chin/jaw pass (r4env.sh)
cd /home/jade/Documents/vibesong/work/max_r1; source ./r4env.sh; ./r3base.sh $1 "xmax=0.075 $2"
