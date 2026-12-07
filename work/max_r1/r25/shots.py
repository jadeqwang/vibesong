# r25/shots.py OUT : r25 item-15 judge shots (from r24/shots.py, base tag r24x1 head_profile_l cam). Names L=+yaw.
# _w.json whole 1280: c0 yaw 35..62 (aw10far) + 78..120 (aw10profile) + rear 125..180 (profile rear check) + c8 50-100 (aw10shut) + c6/c7 at 60,70,84,90 (aw10partial)
#   x both sides x pitch -15/0/15
# _b.json eye-cam blink 0..8/8 at yaw 45,55,60,70,84,90; _t.json eye-cam open turn: far yaw 46..62/2 + profile yaw 90..130/4 (both sides x 3 pitches)
# Names: w_c{k}_{L|R}{yaw:03d}_p{p:+03d}; b_{L|R}{yaw:03d}_p{p:+03d}_c{0..8}; t_{L|R}_p{p:+03d}_y{yaw:03d}
import sys, os, json
W = '/home/jade/Documents/vibesong/work/max_r1'; OUT = sys.argv[1]; os.makedirs(OUT, exist_ok=True)
sh = {s['name']: s for s in json.load(open(f'{W}/build/r24x1_shots.json'))}
b = dict(sh['head_profile_l']); b.pop('roll', None); CT = [0.0, 1.445, 0.045]; EC = [0.0, 1.486, 0.084]
def cl(c): return {'u_eye-left-closure': c / 8, 'u_eye-right-closure': c / 8}
def mk(n, y, p, eye=False, shapes=None):
    s = dict(b, name=n, yaw=float(y), pitch=float(p), roll=0.0, target=EC if eye else CT, ortho=.151 if eye else .4624, res=[768, 768] if eye else [1280, 1280])
    if shapes: s['shapes'] = shapes
    return s
C0 = (35, 38, 40, 42, 45, 48, 50, 52, 54, 56, 58, 60, 62, 78, 80, 84, 87, 90, 94, 98, 104, 110, 115, 120, 125, 130, 140, 150, 160, 170, 180)
W_ = [(0, y) for y in C0] + [(8, y) for y in (50, 55, 60, 65, 70, 75, 80, 84, 87, 90, 93, 96, 100)] + [(k, y) for k in (6, 7) for y in (60, 70, 84, 90)]
TY = list(range(46, 63, 2)) + list(range(90, 131, 4))
w, bl, t = [], [], []
for side, sg in (('L', 1), ('R', -1)):
    for p in (-15, 0, 15):
        for k, y in W_:
            if y == 180 and side == 'R': continue
            w.append(mk(f'w_c{k}_{side}{y:03d}_p{p:+03d}', sg * y, p, shapes=cl(k) if k else None))
        for y in (45, 55, 60, 70, 84, 90):
            for c in range(9): bl.append(mk(f'b_{side}{y:03d}_p{p:+03d}_c{c}', sg * y, p, eye=True, shapes=cl(c)))
        for y in TY: t.append(mk(f't_{side}_p{p:+03d}_y{y:03d}', sg * y, p, eye=True))
for n, L in (('w', w), ('b', bl), ('t', t)): json.dump([dict(L[0], name='zz_settle')] + L, open(f'{OUT}/_{n}.json', 'w'), indent=1)
print(len(w), len(bl), len(t))
