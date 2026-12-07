# r21/shots.py TAG OUT : r21 eye judge shots. Writes OUT/_w.json (whole 1280: neutral yaw 40-100/5 both sides x pitch -15/0/15 = 78
# + half/blink/smile/sing at 45/60/75 both sides x 3 pitches = 72), OUT/_s.json (eye cam strips yaw 40-100/4 both x 3 pitches, 768,
# ortho .151 target [0,1.486,.084] as Astra), OUT/_b.json (blink progression closure 0..1 /8 at 9 angles, eye cam).
# Names: w_{kind}_{L|R}{yaw:03d}_p{p:+03d} (L=+yaw); t_{yaw:+04d}_p{p:+d}; b_{L|R}{yaw:03d}_p{p:+03d}_c{0..8}
import sys, os, json
W = '/home/jade/Documents/vibesong/work/max_r1'; TAG, OUT = sys.argv[1:3]; os.makedirs(OUT, exist_ok=True)
sh = {s['name']: s for s in json.load(open(f'{W}/build/{TAG}_shots.json'))}
ex = {x['name']: x['shapes'] for x in json.load(open(f'{W}/build/{TAG}_expr_shots.json'))}
b = dict(sh['head_profile_l']); b.pop('roll', None); CT = [0.0, 1.445, 0.045]; EC = [0.0, 1.486, 0.084]
E = {'half': {'u_eye-left-closure': .5, 'u_eye-right-closure': .5}, 'blink': ex['head_front_blink'], 'smile': ex['head_front_smile'], 'sing': ex['head_front_sing']}
def mk(n, y, p, eye=False, shapes=None):
    s = dict(b, name=n, yaw=float(y), pitch=float(p), roll=0.0, target=EC if eye else CT, ortho=.151 if eye else .4624, res=[768, 768] if eye else [1280, 1280])
    if shapes: s['shapes'] = shapes
    return s
w, s, bl = [], [], []
for side, sg in (('L', 1), ('R', -1)):
    for p in (-15, 0, 15):
        for y in range(40, 101, 5): w.append(mk(f'w_open_{side}{y:03d}_p{p:+03d}', sg * y, p))
        for k, shp in E.items():
            for y in (45, 60, 75): w.append(mk(f'w_{k}_{side}{y:03d}_p{p:+03d}', sg * y, p, shapes=shp))
        for y in range(40, 101, 4): s.append(mk(f't_{sg*y:+04d}_p{p:+d}', sg * y, p, eye=True))
for side, y, p in (('L', 45, 0), ('R', 45, 0), ('L', 60, 0), ('R', 60, 0), ('L', 75, 0), ('R', 75, 0), ('R', 45, 15), ('L', 60, 15), ('R', 65, -15), ('R', 55, 0)):
    for c in range(9):
        bl.append(mk(f'b_{side}{y:03d}_p{p:+03d}_c{c}', (1 if side == 'L' else -1) * y, p, eye=True, shapes={'u_eye-left-closure': c / 8, 'u_eye-right-closure': c / 8}))
for n, L in (('w', w), ('s', s), ('b', bl)): json.dump([dict(L[0], name='zz_settle')] + L, open(f'{OUT}/_{n}.json', 'w'), indent=1)
print(len(w), len(s), len(bl))
