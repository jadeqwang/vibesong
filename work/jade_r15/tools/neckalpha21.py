# neckalpha21.py TAG : r21 skin. Last texture step (after mouth20_bake, right before apply_fit): puts build/TAG_neckmask.png (written by skinclean.py neckgate=..)
# into the ALPHA channel of build/TAG_tex_final.png (alpha 255 = no shadow). paint_skin.gdshader reads (1 - alpha) as the view-gated neck shadow mask. No mask file = no-op.
import sys, os, cv2, numpy as np
W15 = '/home/jade/Documents/vibesong/work/jade_r15'; TAG = sys.argv[1]; pm = f'{W15}/build/{TAG}_neckmask.png'; pt = f'{W15}/build/{TAG}_tex_final.png'
if not os.path.exists(pm): print('NECKALPHA', TAG, 'no mask, nothing done'); sys.exit(0)
tex = cv2.imread(pt, cv2.IMREAD_UNCHANGED)[..., :3]; m = cv2.imread(pm, 0); assert m.shape == tex.shape[:2]
cv2.imwrite(pt, np.dstack([tex, m])); print('NECKALPHA', TAG, 'alpha written; masked texels', int((m < 250).sum()), 'min alpha', int(m.min()), flush=True)
