# r27 copy of r26/strippack.py: env R27_NAMES; kind=tf far turn 50-64/2 (8 frames, one row)
# r26 copy of r25/strippack.py: env R27_NAMES; kind=tf far turn 50-62/2 (7 frames, one row) | b blink 0..8/8
# r25 copy of r24/strippack.py: env R27_NAMES; kind=tf far turn 46-62/2 (9 frames, rows of 5) | tp profile turn 90-130/4 (11 frames, 2 rows of 6) | b blink
# r24 copy of r23/strippack.py: kind=b blink (9 frames) or t open turn (16 frames, 2 rows of 8), both from R24_NAMES TAG:STRIP
# r23 copy of r22 copy. # r21/strippack.py BASEDIR CANDDIR OUT SEED kind=t|b : eye-cam strips. t = far-eye turntable (yaw 40-100/4 per side x pitch, 2 rows of 8);
# b = blink progression closure 0..8/8 (one row of 9) per angle. Build 1 block on top, build 2 below; p1/p2 swapped; exactly half pin-top in p1.
# env R21_SKIP=name,name drops strips (r21: blink 75 strips dropped, diff <70 px over 18 frames = invisible)
# Key -> OUT/../keys/<pack>.json {pairNN: {name, p1_left}} (p1_left = which build is '1'/top in p1).
import sys, os, json, random, glob, numpy as np, cv2
A, B, out, seed, kind = sys.argv[1:6]; kind = kind.split('=')[1]; rnd = random.Random(int(seed))
for p in ('p1', 'p2'): os.makedirs(f'{out}/{p}', exist_ok=True)
sets = {}
for tn in os.environ['R27_NAMES'].split(','):  # r24: TAG:STRIP mixed packs, B is a template tmp/r24/o_{}; t = open-eye turn yaw 28..58/2 (r24/shots.py)
    t, n = tn.split(':'); sg = 1 if n[0] == 'L' else -1
    sets[tn] = [(f't_{n}_y{y:03d}', f'{sg*y:+d}') for y in range(50, 65, 2)] if kind == 'tf' else [(f't_{n}_y{y:03d}', f'{sg*y:+d}') for y in range(90, 131, 4)] if kind == 'tp' else [(f'b_{n}_c{c}', f'{c}/8') for c in range(9)]
names = [n for n in sets if n not in os.environ.get('R21_SKIP', '').split(',')]; rnd.shuffle(names); key = {}
def block(D, fr, per):
    t = [cv2.resize(cv2.imread(f'{D}/{n}.png'), (200, 200), interpolation=cv2.INTER_AREA) for n, _ in fr]
    for k, (_, lab) in enumerate(fr): cv2.putText(t[k], lab, (4, 16), 0, .5, (255, 255, 255), 2); cv2.putText(t[k], lab, (4, 16), 0, .5, (0, 0, 0), 1)
    rows = [t[i:i + per] for i in range(0, len(t), per)]; rows = [r + [np.full_like(t[0], 255)] * (per - len(r)) for r in rows]
    return np.vstack([np.hstack(r) for r in rows])
def lab(g, s):
    bar = np.full((30, g.shape[1], 3), 255, np.uint8); cv2.putText(bar, s, (8, 23), 0, .8, (0, 0, 255), 2); return np.vstack([bar, g])
for i, n in enumerate(names):
    per = 6 if kind == 'tp' else 8 if kind == "tf" else 9; ga, gb = block(A, sets[n], per), block(B.format(n.split(':')[0]), sets[n], per); L = 'AB'[i % 2]
    top, bot = (ga, gb) if L == 'A' else (gb, ga)
    for p, (u, d) in (('p1', (top, bot)), ('p2', (bot, top))):
        cv2.imwrite(f'{out}/{p}/pair{i:02d}.jpg', np.vstack([lab(u, '1 (top)'), np.full((14, u.shape[1], 3), 255, np.uint8), lab(d, '2 (bottom)')]), [cv2.IMWRITE_JPEG_QUALITY, 92])
    key[f'pair{i:02d}'] = {'name': n, 'p1_left': L, 'diff_px': int((np.abs(ga.astype(int) - gb).sum(2) > 12).sum())}
pk = os.path.basename(out.rstrip('/')); os.makedirs(f'{os.path.dirname(out.rstrip("/"))}/keys', exist_ok=True)
json.dump(key, open(f'{os.path.dirname(out.rstrip("/"))}/keys/{pk}.json', 'w'), indent=1); print('PACK', out, len(names))
