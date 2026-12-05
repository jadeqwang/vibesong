# Opus cover 3 2026-12-05: zoomed hair/cap blind-judge pairs from a hair render dir (rendered with hair/qc_shots.json).
# python tools/hairjudge.py metric/out/TAG_hair [SEED] -> OUT/judge_hair/pair_NN.png (A left | B right) + _secret/key.json
# Crops (where judges look): cap edge + curl fringe, curls over each ear, cap in profile, hat-off crown + fringe.
import sys, json, random
from pathlib import Path
import cv2, numpy as np
W = Path(__file__).resolve().parents[1]; REF = W.parents[1] / 'assets/concepts/charlie_turn_r1'
out = Path(sys.argv[1]); seed = int(sys.argv[2]) if len(sys.argv) > 2 else 7; rnd = random.Random(seed)
jd = out / 'judge_hair'; (jd / '_secret').mkdir(parents=True, exist_ok=True)
CROPS = {  # view: [(name, x0, y0, x1, y1)] in 1024 px frames
    'head_front': [('fringe', 250, 120, 774, 420), ('ear_l', 200, 250, 420, 560), ('ear_r', 604, 250, 824, 560), ('cap', 200, 0, 824, 330)],
    'head_front_nocap': [('crown', 220, 20, 804, 420), ('side', 160, 250, 440, 600)],
    'head_q34_l': [('fringe', 200, 150, 700, 450), ('ear', 500, 250, 860, 640)],
    'head_q34_r': [('fringe', 324, 150, 824, 450), ('ear', 164, 250, 524, 640)],
    'head_profile_l': [('cap', 100, 0, 924, 380), ('ear', 380, 250, 800, 640)],
    'head_profile_r': [('cap', 100, 0, 924, 380), ('ear', 224, 250, 644, 640)],
    'head_high_front': [('cap', 200, 0, 824, 360)],
}
items = []
for v, cs in CROPS.items():
    p = out / f'{v}.png'
    if not p.exists(): continue
    ren = cv2.imread(str(p)); ref = cv2.resize(cv2.imread(str(REF / f'{v}.png')), (1024, 1024))
    for n, x0, y0, x1, y1 in cs:
        a, b = ref[y0:y1, x0:x1], ren[y0:y1, x0:x1]; s = 384 / a.shape[0]
        items.append((v, n, cv2.resize(a, None, fx=s, fy=s, interpolation=cv2.INTER_AREA), cv2.resize(b, None, fx=s, fy=s, interpolation=cv2.INTER_AREA)))
rnd.shuffle(items); key = []
for i, (v, n, a, b) in enumerate(items):
    rl = rnd.random() < .5; L, R = (b, a) if rl else (a, b)
    cv2.imwrite(str(jd / f'pair_{i:02d}.png'), np.hstack([L, np.full((L.shape[0], 12, 3), 255, np.uint8), R]))
    key.append(dict(pair=i, view=v, crop=n, render='A' if rl else 'B'))
json.dump(key, open(jd / '_secret/key.json', 'w'), indent=1); print(len(key), 'pairs in', jd)
