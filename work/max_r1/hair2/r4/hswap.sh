#!/bin/bash
# r4/hswap.sh TAG HAIR.blend LOOK.json : M4 clone with ONLY the hair swapped -> build/TAG.glb + TAG_base.npz + TAG_shots.json + TAG_look.json (M4 look, hair block from LOOK), then face cells (metric/run15.py TAG) unless NOSCORE=1
# Does not save a .blend. Clean up: r4/hclean.sh TAG
cd /home/jade/Documents/vibesong/work/max_r1; T=$1; HB=$(realpath $2); LK=$(realpath $3); B=~/opt/blender-4.5.17-linux-x64/blender
export TMPDIR=$PWD/tmp
nice -n 10 $B -b build/M4.blend -P hair2/r4/hswap.py -- $HB $T 2>&1 | grep -E "^HSWAP|Error|line [0-9]" | cut -c1-200
.venv/bin/python -c "
import json,os;S=json.load(open('build/M4_shots.json'));K=json.loads(os.environ.get('KEYSHAPES','{}'))
for sh in S:
    for k,w in K.get(sh['name'],{}).items(): sh.setdefault('shapes',{})[k]=w
json.dump(S,open('build/${T}_shots.json','w'),indent=1)"
.venv/bin/python -c "import json,sys;a=json.load(open('build/M4_look.json'));a['hair']=json.load(open('$LK'))['hair'];json.dump(a,open('build/${T}_look.json','w'),indent=1)"
[ "$NOSCORE" = "1" ] || nice -n 10 .venv/bin/python hair2/r4/run15h.py $T 2>&1 | grep -E "^head_" | cut -c1-200
