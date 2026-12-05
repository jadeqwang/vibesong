# h13judge.py BASE CAND SEED [SEED ...] : r13 blind A/B packs from out/h14x_BASE and out/h14x_CAND (h13r.sh renders). Each trial = LEFT render | approved DRAWING (middle) | RIGHT render, same framing;
# left / right = BASE / CAND, side balanced and shuffled per seed. Trials: hair zooms in every view (crown x5, side mass x8, temple x6, profile ear x2) + the 5 full views (upper 62 %).
# -> out/jr14_CAND_sSEED/trial_NN.jpg, key out/jr14_key_CAND_sSEED.json (outside the pack dir)
import sys, os, json, random, glob, cv2, numpy as np
H = '/home/jade/Documents/vibesong/work/jade_r15/hair3/out'; base, cand = sys.argv[1:3]
T = sorted(os.path.basename(f)[:-4] for f in glob.glob(f'{H}/h13ref/*.png')); T = [t for t in T if not t.startswith(('lowR', 'lowL', 'plow'))]
def trip(t):
    ims = [cv2.imread(f'{H}/h14x_{base}/{t}.png'), cv2.imread(f'{H}/h13ref/{t}.png'), cv2.imread(f'{H}/h14x_{cand}/{t}.png')]
    if t.startswith('head_'): ims = [im[:640] for im in ims]
    return ims
for seed in map(int, sys.argv[3:]):
    rnd = random.Random(seed); order = list(range(len(T))); rnd.shuffle(order); sw = [j % 2 == 0 for j in range(len(T))]; rnd.shuffle(sw); d = f'{H}/jr14_{cand}_s{seed}'; os.makedirs(d, exist_ok=True); key = []
    for n, (k, s) in enumerate(zip(order, sw), 1):
        b, r, c = trip(T[k]); h = 600; f = lambda im: cv2.resize(im, (int(im.shape[1] * h / im.shape[0]), h), interpolation=cv2.INTER_AREA)
        L, Rr = (c, b) if s else (b, c); tiles = [f(L), f(r), f(Rr)]; gap = np.full((h, 16, 3), 255, np.uint8); im = np.hstack([tiles[0], gap, tiles[1], gap, tiles[2]]); bar = np.full((44, im.shape[1], 3), 255, np.uint8); x = 0
        for lab, tl in zip(('A', 'DRAWING (reference)', 'B'), tiles): cv2.putText(bar, lab, (x + tl.shape[1] // 2 - 12 * len(lab) // 2 - 20, 32), cv2.FONT_HERSHEY_SIMPLEX, 0.9, (0, 0, 0), 2); x += tl.shape[1] + 16
        cv2.imwrite(f'{d}/trial_{n:02d}.jpg', np.vstack([bar, im]), [cv2.IMWRITE_JPEG_QUALITY, 90]); key.append(dict(trial=n, shot=T[k], cand='A' if s else 'B'))
    json.dump(key, open(f'{H}/jr14_key_{cand}_s{seed}.json', 'w'), indent=1); print(d, len(key), 'cand side A:', sum(k['cand'] == 'A' for k in key))
