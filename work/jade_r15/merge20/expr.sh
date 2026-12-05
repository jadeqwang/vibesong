#!/bin/bash
# expr.sh TAG : expression renders + scores for TAG (x_ keys; shots = the g6 expression shots copied by prep18). NOT finish.sh: its fit_expr.py line is the pre-r16
# unit-key solve and OVERWRITES build/TAG_expr_shots.json (and finish.sh copies the glb to the deliverable).
# r20: the expression shots take the NEUTRAL FRONT gaze of build/TAG_shots.json (KEEPXGAZE=1 keeps the g6 gazes): the g6 gazes (pitch up to 8 deg) were solved while an opaque
# front eye card hid the eyeball, i.e. they were never constrained; with the r20 eyes they turn the eyeball under the cards (iris off, eyeball poking through the lash card).
cd /home/jade/Documents/vibesong/work/jade_r15; export TMPDIR=$PWD/tmp; T=$1; G='^W0|^I0|^INFO|^WARNING|^E0|^===|third_party|Warn|warn|hair surface'
python3 - $T <<'P'
import json, sys, os
W='/home/jade/Documents/vibesong/work/jade_r15'; T=sys.argv[1]; s=json.load(open(f'{W}/build/g6_expr_shots.json'))
g=[x['gaze'] for x in json.load(open(f'{W}/build/{T}_shots.json')) if x['name']=='head_front'][0]
if not os.environ.get('KEEPXGAZE'):
    for x in s: x['gaze']=g
json.dump(s, open(f'{W}/build/{T}_expr_shots.json','w'), indent=1)
P
.venv/bin/python metric/run15.py $T build/${T}_expr_shots.json 2>&1 | grep -v -E "$G" | cut -c1-200
