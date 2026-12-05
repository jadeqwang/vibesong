# tools/lp_swatch.py TAG : r5 lp branch (LIP5). Paints the lip-parting swatch (env LPSW='R,G,B', default the drawn parting tone) into an unused corner of build/TAG_tex_final.png
# (uv box u .975-.995, v .005-.02, no Body loop uses it in M2), for tools/lp_bagsnap.py sw=1 (mouth-bag polys seen through the culled lip folds sample it instead of the dark inner swatch).
import sys, os, cv2, numpy as np
W = '/home/jade/Documents/vibesong/work/max_r1'; TAG = sys.argv[1]; p = f'{W}/build/{TAG}_tex_final.png'; t = cv2.imread(p, cv2.IMREAD_UNCHANGED); H, Wd = t.shape[:2]
rgb = [int(x) for x in os.environ.get('LPSW', '150,88,65').split(',')]
t[int((1 - 0.02) * H):int((1 - 0.005) * H), int(0.975 * Wd):int(0.995 * Wd), :3] = rgb[::-1]; cv2.imwrite(p, t); print('LPSWATCH', TAG, rgb, 'uv (0.985, 0.0125)')
