"""Eye-zone check (cached canonical iris/sclera sample masks out/eye_zones.npz from eye_zone.py): changed px inside the masks,
c vs b (../3d_astra/proof/final) and c vs pin (../3d/proof/oj_core_j1c). usage: eye_check_c.py TAG"""
import sys, json, numpy as np, cv2
tag = sys.argv[1]; Z = np.load('out/eye_zones.npz'); res = {}
for v in Z.files:
    m = Z[v]; c = cv2.imread(f'proof/{tag}/{v}.png'); b = cv2.imread(f'../3d_astra/proof/final/{v}.png'); p = cv2.imread(f'../3d/proof/oj_core_j1c/{v}.png')
    res[v] = dict(mask_px=int(m.sum()), changed_vs_b=int((m & (c != b).any(2)).sum()), changed_vs_pin=int((m & (c != p).any(2)).sum()))
print(json.dumps(res)); json.dump(res, open(f'out/eyes_{tag}.json', 'w'), indent=1)
