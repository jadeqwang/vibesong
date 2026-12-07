# r23/shots.py OUT : r23 item-13 judge shots (from r22/shots.py, base tag r22x1 cams). OUT/_w.json whole 1280: closure k/8 for k in 0,4,5,6,7,8
# (kinds c0=open,c4..c8) at yaw 35-60/5 both sides x pitch -15/0/15 (216); OUT/_b.json blink progression 0..8/8, eye cam, yaw 45/55/60 both sides x 3 pitches (18 strips).
# Names: w_c{k}_{L|R}{yaw:03d}_p{p:+03d} (L=+yaw); b_{L|R}{yaw:03d}_p{p:+03d}_c{0..8}
import sys, os, json
W = '/home/jade/Documents/vibesong/work/max_r1'; OUT = sys.argv[1]; os.makedirs(OUT, exist_ok=True)
sh = {s['name']: s for s in json.load(open(f'{W}/build/r22x1_shots.json'))}
b = dict(sh['head_profile_l']); b.pop('roll', None); CT = [0.0, 1.445, 0.045]; EC = [0.0, 1.486, 0.084]
def cl(c): return {'u_eye-left-closure': c / 8, 'u_eye-right-closure': c / 8}
def mk(n, y, p, eye=False, shapes=None):
    s = dict(b, name=n, yaw=float(y), pitch=float(p), roll=0.0, target=EC if eye else CT, ortho=.151 if eye else .4624, res=[768, 768] if eye else [1280, 1280])
    if shapes: s['shapes'] = shapes
    return s
w, bl = [], []
for side, sg in (('L', 1), ('R', -1)):
    for p in (-15, 0, 15):
        for k in (0, 4, 5, 6, 7, 8):
            for y in range(35, 61, 5): w.append(mk(f'w_c{k}_{side}{y:03d}_p{p:+03d}', sg * y, p, shapes=cl(k) if k else None))
        for y in (45, 55, 60):
            for c in range(9): bl.append(mk(f'b_{side}{y:03d}_p{p:+03d}_c{c}', sg * y, p, eye=True, shapes=cl(c)))
for n, L in (('w', w), ('b', bl)): json.dump([dict(L[0], name='zz_settle')] + L, open(f'{OUT}/_{n}.json', 'w'), indent=1)
print(len(w), len(bl))
