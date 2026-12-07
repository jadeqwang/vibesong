# r26/shots.py OUT : r26 item-16 judge shots (from r25/shots.py, base tag r25x1 head_profile_l cam). Names L=+yaw.
# _w.json whole 1280: c0 open yaw 0,30,45,46..62/2,70,90 x pitch -15/0/+8/+15 (aw11far; +8 = gate ramp, audit only)
#   + c4/c5 (aw11taper) and c6/c7 (aw11arc; c7 also aw11skin >82%) at 45,55,60,70,80,84,90,96 + c8 (aw11skin) 50..100 x pitch -15/0/15; both sides
# _b.json eye-cam blink 0..8/8 at yaw 45,55,60,70,84,90 (= r25); _t.json eye-cam open far turn yaw 46..62/2 x 3 pitches (packs use 50-62 at +15)
# Names: w_c{k}_{L|R}{yaw:03d}_p{p:+03d}; b_{L|R}{yaw:03d}_p{p:+03d}_c{0..8}; t_{L|R}_p{p:+03d}_y{yaw:03d}
import sys, os, json
W = '/home/jade/Documents/vibesong/work/max_r1'; OUT = sys.argv[1]; os.makedirs(OUT, exist_ok=True)
sh = {s['name']: s for s in json.load(open(f'{W}/build/r25x1_shots.json'))}
b = dict(sh['head_profile_l']); b.pop('roll', None); CT = [0.0, 1.445, 0.045]; EC = [0.0, 1.486, 0.084]
def cl(c): return {'u_eye-left-closure': c / 8, 'u_eye-right-closure': c / 8}
def mk(n, y, p, eye=False, shapes=None):
    s = dict(b, name=n, yaw=float(y), pitch=float(p), roll=0.0, target=EC if eye else CT, ortho=.151 if eye else .4624, res=[768, 768] if eye else [1280, 1280])
    if shapes: s['shapes'] = shapes
    return s
C0 = (0, 30, 45) + tuple(range(46, 63, 2)) + (70, 90); CY = (45, 55, 60, 70, 80, 84, 90, 96); C8 = (50, 55, 60, 65, 70, 75, 80, 84, 87, 90, 93, 96, 100)
w, bl, t = [], [], []
for side, sg in (('L', 1), ('R', -1)):
    for p in (-15, 0, 8, 15):
        for y in C0:
            if y == 0 and side == 'R': continue
            w.append(mk(f'w_c0_{side}{y:03d}_p{p:+03d}', sg * y, p))
        if p == 8: continue
        for k in (4, 5, 6, 7):
            for y in CY: w.append(mk(f'w_c{k}_{side}{y:03d}_p{p:+03d}', sg * y, p, shapes=cl(k)))
        for y in C8: w.append(mk(f'w_c8_{side}{y:03d}_p{p:+03d}', sg * y, p, shapes=cl(8)))
        for y in (45, 55, 60, 70, 84, 90):
            for c in range(9): bl.append(mk(f'b_{side}{y:03d}_p{p:+03d}_c{c}', sg * y, p, eye=True, shapes=cl(c)))
        for y in range(46, 63, 2): t.append(mk(f't_{side}_p{p:+03d}_y{y:03d}', sg * y, p, eye=True))
for n, L in (('w', w), ('b', bl), ('t', t)): json.dump([dict(L[0], name='zz_settle')] + L, open(f'{OUT}/_{n}.json', 'w'), indent=1)
print(len(w), len(bl), len(t))
