# r24/shots.py OUT : r24 item-14 judge shots (from r23/shots.py, base tag r23x1 head_profile_l cam). Names L=+yaw.
# _w.json whole 1280: c0 yaw 35,38,40,42,45,48,50,54,58 (aw9reg) + c0 78,80,84,87,90 (aw9rim) + c8 50-100 (aw9lidlocal, rim) + c6/c7 at 70,84,90; x both sides x pitch -15/0/15
# _b.json eye-cam blink 0..8/8 at yaw 45,60,70,84,90 both sides x 3 pitches; _t.json eye-cam open turn yaw 28..58/2 both sides x 3 pitches.
# Names: w_c{k}_{L|R}{yaw:03d}_p{p:+03d}; b_{L|R}{yaw:03d}_p{p:+03d}_c{0..8}; t_{L|R}_p{p:+03d}_y{yaw:03d}
import sys, os, json
W = '/home/jade/Documents/vibesong/work/max_r1'; OUT = sys.argv[1]; os.makedirs(OUT, exist_ok=True)
sh = {s['name']: s for s in json.load(open(f'{W}/build/r23x1_shots.json'))}
b = dict(sh['head_profile_l']); b.pop('roll', None); CT = [0.0, 1.445, 0.045]; EC = [0.0, 1.486, 0.084]
def cl(c): return {'u_eye-left-closure': c / 8, 'u_eye-right-closure': c / 8}
def mk(n, y, p, eye=False, shapes=None):
    s = dict(b, name=n, yaw=float(y), pitch=float(p), roll=0.0, target=EC if eye else CT, ortho=.151 if eye else .4624, res=[768, 768] if eye else [1280, 1280])
    if shapes: s['shapes'] = shapes
    return s
W_ = [(0, y) for y in (35, 38, 40, 42, 45, 48, 50, 54, 58, 78, 80, 84, 87, 90)] + [(8, y) for y in (50, 55, 60, 65, 70, 75, 80, 84, 87, 90, 93, 96, 100)] + [(k, y) for k in (6, 7) for y in (70, 84, 90)]
w, bl, t = [], [], []
for side, sg in (('L', 1), ('R', -1)):
    for p in (-15, 0, 15):
        for k, y in W_: w.append(mk(f'w_c{k}_{side}{y:03d}_p{p:+03d}', sg * y, p, shapes=cl(k) if k else None))
        for y in (45, 60, 70, 84, 90):
            for c in range(9): bl.append(mk(f'b_{side}{y:03d}_p{p:+03d}_c{c}', sg * y, p, eye=True, shapes=cl(c)))
        for y in range(28, 59, 2): t.append(mk(f't_{side}_p{p:+03d}_y{y:03d}', sg * y, p, eye=True))
for n, L in (('w', w), ('b', bl), ('t', t)): json.dump([dict(L[0], name='zz_settle')] + L, open(f'{OUT}/_{n}.json', 'w'), indent=1)
print(len(w), len(bl), len(t))
