# collab_ear/shots.py TAG OUTDIR [set=orbit|quick] : writes OUTDIR/b{NN}.json batches (<=27 shots + settle) for the ear-junction orbit.
# Whole head, ortho .4624, CT=[0,1.445,.045], res 1280 (downsample -> 640 whole head; native crops = 2x).
# Names: {L|R}{yaw:03d}_p{pitch:+03d} (L = +yaw = model's left ear toward camera), x{smile|sing}_{L|R}{yaw:03d}.
import sys, os, json
W = '/home/jade/Documents/vibesong/work/max_r1'
TAG, OUT = sys.argv[1], sys.argv[2]; A = dict(a.split('=', 1) for a in sys.argv[3:] if '=' in a)
SET = A.get('set', 'orbit'); R = int(A.get('res', 1280)); os.makedirs(OUT, exist_ok=True)
sh = {s['name']: s for s in json.load(open(f'{W}/build/{TAG}_shots.json'))}
ex = {x['name']: x['shapes'] for x in json.load(open(f'{W}/build/{TAG}_expr_shots.json'))}
b = dict(sh['head_profile_l']); b.pop('roll', None); CT = [0.0, 1.445, 0.045]
zs = []
def add(n, y, p, shapes=None):
    s = dict(b, name=n, yaw=float(y), pitch=float(p), target=CT, ortho=0.4624, res=[R, R])
    if shapes: s['shapes'] = shapes
    zs.append(s)
if SET == 'orbit':
    YAWS = [0, 10] + list(range(20, 121, 5)) + [130, 140, 150, 160]
    PITCH = (-15, 0, 15)
    EXY = (30, 45, 60, 75, 90)
elif SET == 'quick':
    YAWS = [20, 45, 55, 65, 75, 90, 110, 140]; PITCH = (0,); EXY = (60,)
for side, sg in (('L', 1), ('R', -1)):
    for y in YAWS:
        if y == 0 and side == 'R': continue
        for p in PITCH: add(f'{side}{y:03d}_p{p:+03d}', sg * y, p)
for e in ('smile', 'sing'):
    for side, sg in (('L', 1), ('R', -1)):
        for y in EXY: add(f'x{e}_{side}{y:03d}', sg * y, 0, ex[f'head_front_{e}'])
N = 27
for i in range(0, len(zs), N):
    part = zs[i:i + N]
    json.dump([dict(part[0], name='zz_settle')] + part, open(f'{OUT}/b{i // N:02d}.json', 'w'), indent=1)
print(len(zs), 'shots in', (len(zs) + N - 1) // N, 'batches')
