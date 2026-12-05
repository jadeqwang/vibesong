#!/bin/bash
# r25h8.sh TAG : r25 hair-lock FINAL recipe (geometry of build/hair3_snap_r25h8.blend) = hm8 recipe + lock on its own uv flag, one wide soft card, no companions. Look = hm8 look + bang_* (build/hair3_look_snap_r25h8.json). TAG must start with r25h.
cd /home/jade/Documents/vibesong/work/jade_r15/hair3; ./r25h.sh $1 sb12_flag=2250 sb12_n=0 sb12_w=0.0060 sb12_soft=0.7 "${@:2}"
