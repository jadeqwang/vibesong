# Balanced judge pack for the head/body stack: per view one image [LEFT | drawing | RIGHT] (head to waist), orders AB and BA in separate folders.
# usage: judge_stack_pack.py A:body_render_dir B:body_render_dir OUTDIR   (key.json is written NEXT TO the pack folders, not inside)
import sys, json, os, cv2, numpy as np
(A, da), (B, db) = [a.split(':') for a in sys.argv[1:3]]; OD = sys.argv[3]
D = '/home/jade/Documents/vibesong/'; ref = cv2.imread(D + 'assets/concepts/max_turn_r1/body_turn.png')
WIN = dict(front=(40, 440), q34=(425, 770), side=(770, 1060), back=(1060, 1480)); CX = dict(front=236, q34=578, side=905, back=1275)
SHOT = dict(front='body_y+000', q34='body_y+024', side='body_y+085', back='body_y+180'); k = 545.0 / (1024 / 1.85)
def rend(d, v):
    x0, x1 = WIN[v]; w = x1 - x0; r = cv2.imread(f'{d}/{SHOT[v]}.png'); r = cv2.resize(r, None, fx=k, fy=k, interpolation=cv2.INTER_AREA)
    gy = int(round((512 + 0.86 * 1024 / 1.85) * k)); r = cv2.copyMakeBorder(r, 100, 100, 300, 300, cv2.BORDER_REPLICATE); y0 = gy + 100 - (956 - 20); xa = int(round(384 * k)) + 300 - (CX[v] - x0)
    return r[y0 + 10:y0 + 560, xa:xa + w]
for o, (dl, dr) in dict(AB=(da, db), BA=(db, da)).items():
    os.makedirs(f'{OD}/p_{o}', exist_ok=True)
    for v, (x0, x1) in WIN.items():
        t = [rend(dl, v), ref[30:580, x0:x1], rend(dr, v)]; t = [cv2.resize(c, None, fx=1.6, fy=1.6, interpolation=cv2.INTER_CUBIC) for c in t]
        for c, s in zip(t, ('LEFT', 'DRAWING (reference)', 'RIGHT')): cv2.putText(c, s, (10, 30), 0, 0.8, (0, 0, 160), 2, cv2.LINE_AA)
        sep = np.full((t[0].shape[0], 12, 3), 255, np.uint8); cv2.imwrite(f'{OD}/p_{o}/{v}.jpg', np.hstack([t[0], sep, t[1], sep, t[2]]), [cv2.IMWRITE_JPEG_QUALITY, 92])
json.dump({'p_AB': {'LEFT': A, 'RIGHT': B}, 'p_BA': {'LEFT': B, 'RIGHT': A}}, open(OD + '_key.json', 'w'), indent=1); print('PACK', OD)
