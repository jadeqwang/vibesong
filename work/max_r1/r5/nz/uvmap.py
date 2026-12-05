import sys; sys.path.insert(0, '/home/jade/Documents/vibesong/work/max_r1/tools')
from fitlib import *
S = Scene(f'{W15}/build/r13d_base.npz'); uv = S.buv.cpu().numpy().reshape(-1, 3, 2); N = 1024
m = np.zeros((N, N, 3), np.uint8)
for t in uv: cv2.polylines(m, [np.round(np.stack([t[:, 0] * N, (1 - t[:, 1]) * N], 1)).astype(np.int32)], True, (255, 255, 255), 1)
tex = cv2.resize(cv2.imread(f'{W15}/build/n8_tex_final.png'), (N, N))
cv2.imwrite(sys.argv[1], np.hstack([m, tex])); print(cv2.imread(f'{W15}/build/n8_tex_final.png').shape)
print('V0_', V0_)
