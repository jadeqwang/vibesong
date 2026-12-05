# texfill.py TAG : r3. Inpaint the texels of the triangles listed in build/TAG_unfold.npy (folds that unfold.py relaxed: their fitted texels hold the
# dark bag colour the fit saw through the fold = the "flake" under the eyes). Footprint grown TEXFILLPX (default 4) texels; edits TAG_tex_final.png in place.
import sys, os; sys.path.insert(0, '/home/jade/Documents/vibesong/work/max_r1/tools')
from fitlib import *
TAG = sys.argv[1]; ids = np.load(f'{W15}/build/{TAG}_unfold.npy'); ids = np.concatenate([ids, np.array([int(x) for x in os.environ.get('TEXFILLTRIS', '40,41,42,43,84,85,2134,2137,2138,2139,8830,8831,8854,8855').split(',') if x], np.int64)]);   # r3 hand-picked: under-eye dark dot (texpick m50 head_front 391 419 398 426)
S = Scene(f'{W15}/build/r13d_base.npz'); uv = S.buv.reshape(len(S.btri), 3, 2).cpu().numpy()
pt = f'{W15}/build/{TAG}_tex_final.png'; tex = cv2.imread(pt); H, W = tex.shape[:2]; m = np.zeros((H, W), np.uint8)
for i in ids: cv2.fillPoly(m, [np.round(np.stack([uv[i][:, 0] * W, (1 - uv[i][:, 1]) * H], 1) * 4).astype(np.int32)], 1, shift=2)
k = int(os.environ.get('TEXFILLPX', '4')); m = cv2.dilate(m, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * k + 1, 2 * k + 1)))
tex = cv2.inpaint(tex, m, 6, cv2.INPAINT_TELEA); cv2.imwrite(pt, tex); print('TEXFILL', TAG, 'tris', len(ids), 'texels', int(m.sum()))
