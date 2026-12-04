#!/bin/bash
# final_b.sh [base] : r13b final. base -> also rebuild base/mh_b.blend + base/fitted_b.blend from base/cfg_b.json.
# assemble jade_r13b (tools_b, hair_b if present) -> Godot shots_final_b -> overlay -> media b_* on docs/pages/jade_char_mh_local -> viewer glb jade_r13b.glb
set -e; V=/home/jade/Documents/vibesong; R=$V/work/jade_r13_mh; B=/home/jade/opt/blender-4.5.17-linux-x64/blender; cd $R
M=$V/docs/pages/jade_char_mh_local/media; T=$V/assets/concepts/jade_turn_r1; PY=$V/.venv/bin/python
if [ "$1" == "base" ]; then
$B -b --offline-mode -P tools_b/build_base.py -- base/cfg_b.json $R/base/mh_b.blend 2>&1 | grep -E "MISSING|SAVED|Error|Traceback"
$B -b ../jade_r12/build/jade_r12.blend -P tools_b/fit_body.py -- base/fitted_b.blend 2>&1 | grep -E "SAVED|Error|Traceback" | cut -c1-60
fi
python3 tools_b/gen_shots.py
$B -b base/fitted_b.blend -P tools_b/assemble.py -- jade_r13b 2>&1 | grep -E "EXPORTED|Error|Traceback|line [0-9]"
godot/render.sh build/jade_r13b.glb godot/shots_final_b.json godot/out/final_b >/dev/null 2>&1
O=godot/out/final_b
$PY tools_b/overlay.py $O/face_front.png build/jade_r13b_lm.json $O/x
FF="ffmpeg -y -loglevel error -nostdin"
for n in face_front face_q34 face_side expr_sing expr_sing_front expr_smile expr_blink expr_surprised body_front body_q34 body_side body_back vis_A vis_I vis_U vis_E vis_O; do
  [ -f $O/$n.png ] && $FF -i $O/$n.png -frames:v 1 -update 1 -q:v 2 -pix_fmt yuvj444p $M/b_$n.jpg; done
for n in x_ov x_edge x_sbs; do cp $O/$n.jpg $M/b_$n.jpg; done
$FF -i $O/vis_A.png -i $O/vis_I.png -i $O/vis_U.png -i $O/vis_E.png -i $O/vis_O.png -filter_complex "[0][1][2][3][4]hstack=inputs=5" -frames:v 1 -update 1 -q:v 2 $M/b_vis_strip.jpg
for p in turn_face turn_body; do $FF -framerate 24 -start_number 0 -i $O/${p}_%03d.png -vf "scale=trunc(iw/2)*2:trunc(ih/2)*2" -c:v libx264 -crf 18 -pix_fmt yuv420p -g 12 -movflags +faststart -an $M/b_$p.mp4; done
# concept references aligned to the same crop as the overlay (1000 px crop of the portrait), and the turnaround views
$FF -i b/ref_crop.png -frames:v 1 -update 1 -q:v 2 $M/b_ref_crop.jpg
$PY - <<PYEOF
from PIL import Image
import json
R='$R'; O='$O'; M='$M'
# r13a and r13b front renders in the SAME alignment as the concept crop (eye line + inter-eye distance)
import subprocess
for tag, png, lm in (('a', R+'/godot/out/final/face_front.png', None), ('b', R+'/'+O+'/face_front.png', R+'/build/jade_r13b_lm.json')):
    im = Image.open(png).convert('RGB'); W = im.size[0]; ppm = W / 0.34
    if lm: l = json.load(open(lm)); ex = l['eye_x'] * ppm; ey = W / 2 - (l['eye_z'] - 1.465) * ppm
    else: l = json.load(open(R+'/build/jade_r13mh_lm.json')) if __import__('os').path.exists(R+'/build/jade_r13mh_lm.json') else {'eye_x': 0.040, 'eye_z': 1.478}; ex = l['eye_x'] * ppm; ey = W / 2 - (l['eye_z'] - 1.465) * ppm
    s = 295.0 / (2 * ex); cx, cy = 507.5, 478.0
    im.transform((1000, 1000), Image.AFFINE, (1 / s, 0, W / 2 - cx / s, 0, 1 / s, ey - cy / s), Image.BICUBIC, fillcolor=(201, 205, 214)).save(M + '/b_align_' + tag + '.jpg', quality=92)
PYEOF
for n in head_front head_q34_r head_profile_r head_front_smile head_front_sing head_front_blink; do $FF -i $T/$n.png -vf "crop=700:700:162:60,scale=720:720" -frames:v 1 -update 1 -q:v 2 $M/turn_$n.jpg; done
cp build/jade_r13b.glb $V/docs/pages/jade_char_local/media/3d/jade_r13b.glb
echo FINAL_B_DONE
