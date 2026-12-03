#!/usr/bin/env bash
# Godot hand close-ups for several test casts in one GPU-lock hold: grip_shots.sh <times> <variant>...  (cast_test/jade_<v>.json -> gs_<v>/)
O=/home/jade/Documents/vibesong/bakeoff/motion_canon/out/cf_mc2; T=$1; shift
cd /home/jade/Documents/vibesong/bakeoff/godot_native
flock /tmp/vibesong-gpu.lock sh -c "for v in $*; do mkdir -p $O/gs_\$v; timeout 600 ~/opt/godot-4.7.2/Godot_v4.7.2-stable_linux.x86_64 --position 7680,2160 --path . res://tools/jade_hand_shots.tscn -- --cfg $O/cast_test/jade_\$v.json --t $T --out $O/gs_\$v > $O/gs_\$v/log.txt 2>&1; done"
cd $O; for v in "$@"; do /home/jade/Documents/vibesong/.venv/bin/python -c "
from PIL import Image
import glob
fs=sorted(glob.glob('gs_$v/t*_pencil_*_*.png')); S=Image.new('RGB',(4*256,((len(fs)+3)//4)*256))
for i,f in enumerate(fs): S.paste(Image.open(f).resize((256,256)),((i%4)*256,(i//4)*256))
S.save('gs_$v/sheet.png')"; done; echo DONE
