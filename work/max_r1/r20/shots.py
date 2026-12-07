# r20/shots.py TAG OUT : whole-head orbit for the ear judge (1280 px, ortho .4624, CT [0,1.445,.045]).
# yaw 0..180 step 10 both sides x pitch -15/0/+15 (+ 75/85 at p0 for the card pop) + blink/smile/sing at 45/75 both sides (p0).
# Names {L|R}{yaw:03d}_p{pitch:+03d} (L = +yaw), e{expr}_{L|R}{yaw:03d}. Writes OUT/_shots.json (with settle shot).
import sys, os, json
W = '/home/jade/Documents/vibesong/work/max_r1'; TAG, OUT = sys.argv[1:3]; os.makedirs(OUT, exist_ok=True)
sh = {s['name']: s for s in json.load(open(f'{W}/build/{TAG}_shots.json'))}
ex = {x['name']: x['shapes'] for x in json.load(open(f'{W}/build/{TAG}_expr_shots.json'))}
b = dict(sh['head_profile_l']); b.pop('roll', None); CT = [0.0, 1.445, 0.045]; zs = []
def add(n, y, p, shapes=None):
    s = dict(b, name=n, yaw=float(y), pitch=float(p), target=CT, ortho=0.4624, res=[1280, 1280])
    if shapes: s['shapes'] = shapes
    zs.append(s)
for side, sg in (('L', 1), ('R', -1)):
    for y in range(0, 181, 10):
        if side == 'R' and y in (0, 180): continue
        for p in (-15, 0, 15): add(f'{side}{y:03d}_p{p:+03d}', sg * y, p)
    for y in (75, 85): add(f'{side}{y:03d}_p+00', sg * y, 0)
for e in ('blink', 'smile', 'sing'):
    for side, sg in (('L', 1), ('R', -1)):
        for y in (45, 75): add(f'e{e}_{side}{y:03d}', sg * y, 0, ex[f'head_front_{e}'])
json.dump([dict(zs[0], name='zz_settle')] + zs, open(f'{OUT}/_shots.json', 'w'), indent=1); print(len(zs))
