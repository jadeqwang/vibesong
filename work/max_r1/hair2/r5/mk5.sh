#!/bin/bash
# r5/mk5.sh TAG k=v.. : gen4 on build/M4.blend (params_final + corr_c2 + overrides) -> out/TAG_hair.blend/.npz -> CPU probe (no GPU)
cd /home/jade/Documents/vibesong/work/max_r1/hair2; T=$1; shift
nice -n 10 ~/opt/blender-4.5.17-linux-x64/blender -b ../build/M4.blend -P r5/gen5.py -- $T $(cat params_final.txt) corr=$PWD/corr_c2.npz "$@" > out/${T}_gen.log 2>&1; grep -E "^GEN|^NAPE|^TEMPLE|^CROWN|^SB|^BK" out/${T}_gen.log || { tail -6 out/${T}_gen.log; exit 1; }
nice ../.venv/bin/python r4/cpu4.py $T
nice ../.venv/bin/python r5/arc5.py $T
