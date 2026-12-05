# judge10.py RUN L=TAG ... : r10 blind judge sets = judge9 (12 cheek / jaw / ear crops + 3 wide lower crops) + 3 temple / hairline zooms + 3 wide UPPER crops (shading: profile l / r, front top) (front, 3/4, profile: collar / shoulder / chest hair) -> out/RUN/L/pNN.jpg + out/RUN_key_L_TAG.json (never show keys to the judge)
import sys, os, json, cv2, numpy as np
H3 = '/home/jade/Documents/vibesong/work/jade_r15/hair3'; R2 = '/home/jade/Documents/vibesong/assets/concepts/jade_turn_r2'; run = sys.argv[1]
CR = ['cheekp_head_front', 'cheekp_head_q34_l', 'cheekp_head_q34_r', 'cheekp_head_q34_low', 'cheekn_head_front', 'cheekn_head_q34_l', 'jawp_head_front', 'jawp_head_q34_l', 'jawn_head_q34_r', 'pjaw_head_profile_l', 'pear_head_profile_l', 'pear_head_profile_r', 'ptemple_head_profile_l', 'temple_head_q34_l', 'hairline_head_front']
WIDE = {'wide_head_front': (384, 192), 'wide_head_q34_l': (384, 192), 'wide_head_profile_l': (384, 230), 'top_head_profile_l': (20, 230), 'top_head_profile_r': (20, 150), 'top_head_front': (0, 192)}
def pair(T, c):
    if c in WIDE:
        y0, x0 = WIDE[c]; v = c[c.index('head'):]; return cv2.imread(f'{R2}/{v}.png')[y0:y0 + 640, x0:x0 + 640], cv2.imread(f'{H3}/out/{T}_r/{v}.png')[y0:y0 + 640, x0:x0 + 640]
    return cv2.imread(f'{H3}/out/{T}_z_{c}_ref.png'), cv2.imread(f'{H3}/out/{T}_z_{c}_ren.png')
ALL = CR + list(WIDE)
for n, a in enumerate(sys.argv[2:]):
    L, T = a.split('='); rng = np.random.default_rng(907 + 17 * n + len(run)); O = f'{H3}/out/{run}/{L}'; os.makedirs(O, exist_ok=True); key = {}
    for k, i in enumerate(rng.permutation(len(ALL))):
        r, m = pair(T, ALL[i]); sw = bool(rng.integers(2)); a_, b_ = (m, r) if sw else (r, m)
        im = np.hstack([a_, np.full((640, 24, 3), 255, np.uint8), b_]); cv2.putText(im, 'A', (12, 36), 0, 1.1, (0, 255, 255), 3); cv2.putText(im, 'B', (676, 36), 0, 1.1, (0, 255, 255), 3)
        cv2.imwrite(f'{O}/p{k:02d}.jpg', im, [cv2.IMWRITE_JPEG_QUALITY, 93]); key[f'p{k:02d}'] = dict(render='A' if sw else 'B', crop=ALL[i])
    json.dump(key, open(f'{H3}/out/{run}_key_{L}_{T}.json', 'w'), indent=1)
print('judge sets ->', f'{H3}/out/{run}')
