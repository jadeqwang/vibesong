# gazesweep.py TAG [nocards] [views=head_front,head_q34_l,head_q34_r] [expr] : r21 eyes probe. Godot renders of TAG with the gaze turned away from the fitted gaze
# (yaw -15/0/+15 x pitch -10/0/+10) per view, x4 eye crops in one sheet: log/gazesweep_TAG[_nocards][_expr].jpg. 'expr' = front view with x_smile / x_sing / blink shapes
# (shots from build/g6_expr_shots.json with the neutral gaze). Shows eyeball poking through lids/cards and skin paint sliding into the opening. Own scratch dir per PID.
import sys, os, json, subprocess, numpy as np, cv2
W = '/home/jade/Documents/vibesong/work/jade_r15'; TAG = sys.argv[1]; A = dict(a.split('=') for a in sys.argv[2:] if '=' in a); nc = 'nocards' in sys.argv; ex = 'expr' in sys.argv
VW = A.get('views', 'head_front,head_q34_l,head_q34_r').split(','); OFF = [(dy, dp) for dp in (10, 0, -10) for dy in (-15, 0, 15)]
out = f'{W}/tmp/r21_eyes/sweep_{TAG}_{os.getpid()}'; os.makedirs(out, exist_ok=True); S = json.load(open(f'{W}/build/{TAG}_shots.json')); g0 = [s for s in S if s['name'] == 'head_front'][0]['gaze']
if ex: base = [dict(s, gaze=g0) for s in json.load(open(f'{W}/build/g6_expr_shots.json')) if s['name'] in A.get('xviews', 'head_front_smile,head_front_sing,head_front_blink').split(',')]
else: base = [s for s in S if s['name'] in VW]
shots = [dict(base[0], name='zz_settle')]
for s in base:
    for k, (dy, dp) in enumerate(OFF): shots.append(dict(s, name=f"{s['name']}__{k}", gaze=[s['gaze'][0] + dy, s['gaze'][1] + dp]))
json.dump(shots, open(f'{out}/shots.json', 'w')); look = json.load(open(f'{W}/build/{TAG}_look.json'))
if nc: look['_env']['hide_lash'] = True
json.dump(look, open(f'{out}/look.json', 'w')); subprocess.run([f'{W}/godot/render.sh', f'{W}/build/{TAG}.glb', f'{out}/shots.json', out, f'{out}/look.json'], check=True)
RI = [33, 246, 161, 160, 159, 158, 157, 173, 133, 155, 154, 153, 145, 144, 163, 7, 263, 466, 388, 387, 386, 385, 384, 398, 362, 382, 381, 380, 374, 373, 390, 249]; rows = []
for s in base:
    v = s['name']; mp = f'{W}/metric/ref/{v}_mp.npy'; lm = np.load(mp if os.path.exists(mp) else f'{W}/metric/ref/head_front_mp.npy'); y = int(lm[RI, 1].mean()); x0 = int(lm[RI, 0].min()) - 30; x1 = int(lm[RI, 0].max()) + 30
    tiles = [cv2.resize(cv2.imread(f'{out}/{v}__{k}.png')[y - 40:y + 36, x0:x1], (780, int(76 * 780 / (x1 - x0))), interpolation=cv2.INTER_CUBIC) for k in range(9)]
    for k, t in enumerate(tiles): cv2.putText(t, '%s y%+d p%+d' % (v[5:], OFF[k][0], OFF[k][1]), (6, 16), cv2.FONT_HERSHEY_SIMPLEX, .45, (0, 255, 0), 1)
    rows.append(np.vstack([np.hstack(tiles[r * 3:r * 3 + 3]) for r in range(3)]))
p = f'{W}/log/gazesweep_{TAG}' + ('_nocards' if nc else '') + ('_expr' if ex else '') + '.jpg'; cv2.imwrite(p, np.vstack(rows)); print('GAZESWEEP wrote', p)
subprocess.run(['rm', '-rf', out])
