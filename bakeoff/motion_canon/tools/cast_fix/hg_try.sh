#!/usr/bin/env bash
# graft hands onto a rig blend and render rest + Elated-posed close-ups: hg_try.sh <in.blend> <tag> [cfg.json]
set -e; cd "$(dirname "$0")/../.."; B=~/opt/blender-4.5.17-linux-x64/blender; O=$PWD/out/cf_mc2/hg; mkdir -p $O out/cf_mc2/hr
$B -b -P ../common/tools/hand_graft.py -- $1 $O/$2.blend $O/$2.glb $3 2>&1 | grep -E "HANDGRAFT|Traceback|Error" -A4 | cut -c1-900
flock /tmp/vibesong-gpu.lock $B -b -P tools/cast_fix/hand_render.py -- $O/$2.glb out/cf_mc2/hr/$2_rest_L LeftHand 0 0.22 > /dev/null 2>&1
for S in L R; do H=$([ $S = L ] && echo LeftHand || echo RightHand)
ACT_GLB=anim/jade_elated.glb flock /tmp/vibesong-gpu.lock $B -b -P tools/cast_fix/hand_render.py -- $O/$2.glb out/cf_mc2/hr/$2_$S $H 90,156 0.25 > /dev/null 2>&1; done
cd out/cf_mc2/hr; /home/jade/Documents/vibesong/.venv/bin/python -c "
from PIL import Image
import glob,sys
for pre in ['$2_rest_L','$2_L','$2_R']:
  fs=sorted(glob.glob(pre+'_f*_*.png')); ims=[Image.open(f).resize((256,256)) for f in fs]
  S=Image.new('RGB',(256*5,256*((len(ims)+4)//5)))
  for i,im in enumerate(ims): S.paste(im,((i%5)*256,(i//5)*256))
  S.save('sheet_'+pre+'.png')"
