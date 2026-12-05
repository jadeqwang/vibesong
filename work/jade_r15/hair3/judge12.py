# judge12.py BASE CAND SEED [SEED ...] : r12 blind A/B packs. Each trial = LEFT render | approved DRAWING (middle) | RIGHT render, same framing; left / right = BASE / CAND, side balanced and shuffled per seed.
# Trials: temple + temple2 8x (front, 3/4 l, 3/4 r), profile eye-temple 4x (l, r), head crops of the 5 primary views. -> out/jr12_sSEED/trial_NN.jpg, key in out/jr12_key_sSEED.json (outside the pack dir)
import sys, os, json, random, cv2, numpy as np
W = '/home/jade/Documents/vibesong/work/jade_r15'; R2 = '/home/jade/Documents/vibesong/assets/concepts/jade_turn_r2'; base, cand = sys.argv[1:3]
def trip(t):
    kind, reg, v = t
    if kind == 'z': return [cv2.imread(f'{W}/metric/out/{x}/{"region_z8" if reg.startswith("temple") else "region"}/{reg}_{v}{s}.png') for x, s in ((base, ''), (base, '_ref'), (cand, ''))]
    c = lambda im: cv2.resize(im[140:600, 130:894], None, fx=1.25, fy=1.25, interpolation=cv2.INTER_CUBIC)
    return [c(cv2.imread(f'{W}/metric/out/{base}/{v}.png')), c(cv2.imread(f'{R2}/{v}.png')), c(cv2.imread(f'{W}/metric/out/{cand}/{v}.png'))]
T = [('z', r, v) for r in ('temple', 'temple2') for v in ('head_front', 'head_q34_l', 'head_q34_r')] + [('z', 'peye', 'head_profile_l'), ('z', 'peye', 'head_profile_r')] + [('f', '', v) for v in ('head_front', 'head_q34_l', 'head_q34_r', 'head_profile_l', 'head_profile_r')]
for seed in map(int, sys.argv[3:]):
    rnd = random.Random(seed); order = list(range(len(T))); rnd.shuffle(order); sw = [j % 2 == 0 for j in range(len(T))]; rnd.shuffle(sw); d = f'{W}/hair3/out/jr12_s{seed}'; os.makedirs(d, exist_ok=True); key = []
    for n, (k, s) in enumerate(zip(order, sw), 1):
        b, r, c = trip(T[k]); h = 640; f = lambda im: cv2.resize(im, (int(im.shape[1] * h / im.shape[0]), h), interpolation=cv2.INTER_AREA)
        L, Rr = (c, b) if s else (b, c); tiles = [f(L), f(r), f(Rr)]; gap = np.full((h, 16, 3), 255, np.uint8); im = np.hstack([tiles[0], gap, tiles[1], gap, tiles[2]]); bar = np.full((44, im.shape[1], 3), 255, np.uint8); x = 0
        for lab, tl in zip(('A', 'DRAWING (reference)', 'B'), tiles): cv2.putText(bar, lab, (x + tl.shape[1] // 2 - 12 * len(lab) // 2 - 20, 32), cv2.FONT_HERSHEY_SIMPLEX, 0.9, (0, 0, 0), 2); x += tl.shape[1] + 16
        cv2.imwrite(f'{d}/trial_{n:02d}.jpg', np.vstack([bar, im]), [cv2.IMWRITE_JPEG_QUALITY, 92]); key.append(dict(trial=n, kind=T[k][0], region=T[k][1], view=T[k][2], cand='A' if s else 'B'))
    json.dump(key, open(f'{W}/hair3/out/jr12_key_s{seed}.json', 'w'), indent=1); print(d, len(key), 'cand side A:', sum(k['cand'] == 'A' for k in key))
