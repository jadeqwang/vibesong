# judge8.py RUN L=TAG ... : r8 blind judge sets (cheek / jaw / ear crops only) -> out/RUN/L/pNN.jpg + out/RUN_key_L_TAG.json (never show keys to the judge). Needs go.sh output with SHOTS=shots8.json R8=1
import sys, os, json, cv2, numpy as np
H3 = '/home/jade/Documents/vibesong/work/jade_r15/hair3'; run = sys.argv[1]
CR = ['cheekp_head_front', 'cheekp_head_q34_l', 'cheekp_head_q34_r', 'cheekp_head_q34_low', 'cheekn_head_front', 'cheekn_head_q34_l', 'jawp_head_front', 'jawp_head_q34_l', 'jawn_head_q34_r', 'pjaw_head_profile_l', 'pear_head_profile_l', 'pear_head_profile_r']
for n, a in enumerate(sys.argv[2:]):
    L, T = a.split('='); rng = np.random.default_rng(101 + 17 * n + len(run)); O = f'{H3}/out/{run}/{L}'; os.makedirs(O, exist_ok=True); key = {}
    for k, i in enumerate(rng.permutation(len(CR))):
        r = cv2.imread(f'{H3}/out/{T}_z_{CR[i]}_ref.png'); m = cv2.imread(f'{H3}/out/{T}_z_{CR[i]}_ren.png'); sw = bool(rng.integers(2)); a_, b_ = (m, r) if sw else (r, m)
        im = np.hstack([a_, np.full((640, 24, 3), 255, np.uint8), b_]); cv2.putText(im, 'A', (12, 36), 0, 1.1, (0, 255, 255), 3); cv2.putText(im, 'B', (676, 36), 0, 1.1, (0, 255, 255), 3)
        cv2.imwrite(f'{O}/p{k:02d}.jpg', im, [cv2.IMWRITE_JPEG_QUALITY, 93]); key[f'p{k:02d}'] = dict(render='A' if sw else 'B', crop=CR[i])
    json.dump(key, open(f'{H3}/out/{run}_key_{L}_{T}.json', 'w'), indent=1)
print('judge sets ->', f'{H3}/out/{run}')
