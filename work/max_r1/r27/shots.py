# r27/shots.py OUT : r27 item-17 judge shots (from r26/shots.py, base r26x1 head_profile_l cam). Names L=+yaw.
# _w.json whole 1280: c0 open yaw 0,30,45,50,52,54..58/1,60,62,64,70,90 x pitch -15/0/+8/+15 (aw12occ acts at level/low; +8/+15 = controls)
#   + c4..c7 at 45,50,55,60,65,70,80,90 (aw12sliver acts at 6/8-7/8, 3/4) + c8 at 50,60,70,84,96 x pitch -15/0/15; both sides
# _b.json eye-cam blink 0..8/8 at yaw 45,50,55,60,65,70,84,90; _t.json eye-cam open far turn yaw 50..64/2 x 3 pitches
# Names: w_c{k}_{L|R}{yaw:03d}_p{p:+03d}; b_{L|R}{yaw:03d}_p{p:+03d}_c{0..8}; t_{L|R}_p{p:+03d}_y{yaw:03d}
import sys, os, json
W = '/home/jade/Documents/vibesong/work/max_r1'; OUT = sys.argv[1]; os.makedirs(OUT, exist_ok=True)
sh = {s['name']: s for s in json.load(open(f'{W}/build/r26x1_shots.json'))}
b = dict(sh['head_profile_l']); b.pop('roll', None); CT = [0.0, 1.445, 0.045]; EC = [0.0, 1.486, 0.084]
def cl(c): return {'u_eye-left-closure': c / 8, 'u_eye-right-closure': c / 8}
def mk(n, y, p, eye=False, shapes=None):
    s = dict(b, name=n, yaw=float(y), pitch=float(p), roll=0.0, target=EC if eye else CT, ortho=.151 if eye else .4624, res=[768, 768] if eye else [1280, 1280])
    if shapes: s['shapes'] = shapes
    return s
C0 = (0, 30, 45, 50, 52, 54, 55, 56, 57, 58, 60, 62, 64, 70, 90); CY = (45, 50, 55, 60, 65, 70, 80, 90); C8 = (50, 60, 70, 84, 96); BY = (45, 50, 55, 60, 65, 70, 84, 90)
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
        for y in BY:
            for c in range(9): bl.append(mk(f'b_{side}{y:03d}_p{p:+03d}_c{c}', sg * y, p, eye=True, shapes=cl(c)))
        for y in range(50, 65, 2): t.append(mk(f't_{side}_p{p:+03d}_y{y:03d}', sg * y, p, eye=True))
for n, L in (('w', w), ('b', bl), ('t', t)): json.dump([dict(L[0], name='zz_settle')] + L, open(f'{OUT}/_{n}.json', 'w'), indent=1)
print(len(w), len(bl), len(t))
