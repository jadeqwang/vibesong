#!/bin/bash
# neck29.sh TAG [OUT] [EDGE] : r26 chin fork. View-gated drawn tone of the lower chin / jaw underside / neck (tools/neck29.py; paint_skin.gdshader c29_*), LOOK ONLY: no rebuild, the glb and
# skin texture are untouched. Run on a FINISHED, scored build (after the profile tone step: tone A / B change the front / 3-4 renders this solve reads; the term itself is exactly off in
# profile, so the pjtone26 solve does not see it and the order of the two solves is free). Solve it per shipped variant (TAGA and TAGB each).
#   pass 1: c29 off, score, solve on TAG's renders (front texture from head_front only; 3/4 textures per camera side), apply with the soft front contour (edge), score
#   pass 2: 'again rim=0' refinement on those renders, apply, score
# -> build/neck29_OUT_{f,ql,qr}.png + .json (frozen source), build/TAG_c29{f,ql,qr}.png (referenced by build/TAG_look.json paint.c29*_tex: keep them with the look, like TAG_eyewarp.png)
# Off again: look paint.c29_amount = 0 (bit for bit the build without the term). Takes the GPU lock itself (never wrap it).
cd /home/jade/Documents/vibesong/work/jade_r15; export TMPDIR=$PWD/tmp; C=$1; O=${2:-$1}; E=${3:-0.8}; V=${C29_VIEWS:-views=head_front,head_q34_l,head_q34_r,head_q34_high,head_q34_low}
python3 - $C <<'P'
import json,sys; p=f'build/{sys.argv[1]}_look.json'; l=json.load(open(p)); l['paint']['c29_amount']=0.0; l['paint']['c29_edge']=0.0; json.dump(l,open(p,'w'),indent=1)
P
.venv/bin/python metric/run15.py $C > log/score_$C.log 2>&1
flock /tmp/vibesong-gpu.lock .venv/bin/python tools/neck29.py solve $C $O $V $C29_ARGS 2>&1 | grep -E "NECK29 solve|Error|line [0-9]" | cut -c1-260
.venv/bin/python tools/neck29.py apply $C $O edge=$E > /dev/null; .venv/bin/python metric/run15.py $C > log/score_$C.log 2>&1
flock /tmp/vibesong-gpu.lock .venv/bin/python tools/neck29.py solve $C $O again rim=0 $V $C29_ARGS 2>&1 | grep -E "Error|line [0-9]"
.venv/bin/python tools/neck29.py apply $C $O edge=$E | cut -c1-200; .venv/bin/python metric/run15.py $C > log/score_$C.log 2>&1; grep -E "^head_" log/score_$C.log | cut -c1-215
echo NECK29DONE $C
