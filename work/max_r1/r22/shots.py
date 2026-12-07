# r22/shots.py TAG OUT : r22 blink judge shots (from r21/shots.py). OUT/_w.json whole 1280: kinds open/half(.5)/c6(.75)/blink(head_front_blink shapes)
# at yaw 35-60/5 both sides x pitch -15/0/15 (144); OUT/_b.json blink progression closure 0..8/8, eye cam, yaw 45/60 both sides x 3 pitches (12 strips).
# Names: w_{kind}_{L|R}{yaw:03d}_p{p:+03d} (L=+yaw); b_{L|R}{yaw:03d}_p{p:+03d}_c{0..8}
import sys, os, json
W = '/home/jade/Documents/vibesong/work/max_r1'; TAG, OUT = sys.argv[1:3]; os.makedirs(OUT, exist_ok=True)
sh = {s['name']: s for s in json.load(open(f'{W}/build/{TAG}_shots.json'))}
ex = {x['name']: x['shapes'] for x in json.load(open(f'{W}/build/{TAG}_expr_shots.json'))}
b = dict(sh['head_profile_l']); b.pop('roll', None); CT = [0.0, 1.445, 0.045]; EC = [0.0, 1.486, 0.084]
E = {'open': None, 'half': {'u_eye-left-closure': .5, 'u_eye-right-closure': .5}, 'c6': {'u_eye-left-closure': .75, 'u_eye-right-closure': .75}, 'blink': ex['head_front_blink']}
def mk(n, y, p, eye=False, shapes=None):
    s = dict(b, name=n, yaw=float(y), pitch=float(p), roll=0.0, target=EC if eye else CT, ortho=.151 if eye else .4624, res=[768, 768] if eye else [1280, 1280])
    if shapes: s['shapes'] = shapes
    return s
w, bl = [], []
for side, sg in (('L', 1), ('R', -1)):
    for p in (-15, 0, 15):
        for k, shp in E.items():
            for y in range(35, 61, 5): w.append(mk(f'w_{k}_{side}{y:03d}_p{p:+03d}', sg * y, p, shapes=shp))
        for y in (45, 60):
            for c in range(9):
                bl.append(mk(f'b_{side}{y:03d}_p{p:+03d}_c{c}', sg * y, p, eye=True, shapes={'u_eye-left-closure': c / 8, 'u_eye-right-closure': c / 8}))
for n, L in (('w', w), ('b', bl)): json.dump([dict(L[0], name='zz_settle')] + L, open(f'{OUT}/_{n}.json', 'w'), indent=1)
print(len(w), len(bl))
