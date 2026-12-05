# chinseam_o4.py = necksmooth.py copy (Opus cover 4) with npz=NAME (default build/chinseam_uv.npz) so the shared necksmooth_uv.npz stays untouched. Original header:
# Opus cover 3 2026-12-05: the under-jaw neck texture is a patchwork of hard-edged projection pieces + specks (blind-judge tell
# 'blotchy neck / under-chin', 'jagged jaw seam' in q34). Smooth the main skin texture over the UV footprint of Body faces in a
# 3D box under the jaw (normalised-convolution Gaussian, feathered mask). Two steps:
#   blender -b build/SRC.blend -P tools/necksmooth.py -- dump [z0=1.29] [z1=1.385] [x=.08] [y0=-.105] [y1=.03]  -> build/'+o.get('npz','chinseam_uv')+'.npz
#   python tools/necksmooth.py SRC_TAG DST_TAG [sigma=20] [feather=15]
import sys
if '--' in sys.argv:
    import bpy, numpy as np
    from pathlib import Path
    root = Path(__file__).resolve().parents[1]; o = dict(a.split('=') for a in sys.argv[sys.argv.index('--') + 2:])
    Z0, Z1, X, Y0, Y1 = (float(o.get(k, d)) for k, d in (('z0', 1.29), ('z1', 1.385), ('x', .08), ('y0', -.105), ('y1', .03)))
    me = bpy.data.objects['Body'].data; uv = me.uv_layers.active.data; P = np.array([v.co[:] for v in me.vertices])
    mi = [i for i, m in enumerate(me.materials) if m and m.name == 'JadeSkinPaint'][0]; polys = []
    for p in me.polygons:
        if p.material_index != mi: continue
        c = P[list(p.vertices)].mean(0)
        if Z0 < c[2] < Z1 and float(o.get('xmin', -1)) < abs(c[0]) < X and Y0 < c[1] < Y1: polys.append(np.array([uv[l].uv[:] for l in p.loop_indices]))
    np.savez(root / ('build/'+o.get('npz','chinseam_uv')+'.npz'), *polys); print('necksmooth faces', len(polys), flush=True)
else:
    import cv2, numpy as np
    from pathlib import Path
    root = Path(__file__).resolve().parents[1]; src, dst = sys.argv[1:3]; o = dict(a.split('=') for a in sys.argv[3:])
    sg, fe = float(o.get('sigma', 20)), float(o.get('feather', 15))
    tex = cv2.imread(str(root / f'build/{src}_tex_final.png')); H, W = tex.shape[:2]
    z = np.load(root / ('build/'+o.get('npz','chinseam_uv')+'.npz')); m = np.zeros((H, W), np.uint8)
    for k in z.files:
        q = z[k]; pts = np.c_[q[:, 0] * W, (1 - q[:, 1]) * H].astype(np.int32); cv2.fillPoly(m, [pts], 1)
    m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, np.ones((5, 5), np.uint8))
    ok = (m > 0).astype(np.float32); f = tex.astype(np.float32)
    num = cv2.GaussianBlur(f * ok[..., None], (0, 0), sg); den = cv2.GaussianBlur(ok, (0, 0), sg)[..., None]
    sm = num / np.maximum(den, 1e-3)
    a = (cv2.GaussianBlur(cv2.erode(ok, np.ones((int(fe), int(fe)), np.uint8)), (0, 0), fe / 2) * ok)[..., None]
    out = (f * (1 - a) + sm * a).clip(0, 255).astype(np.uint8)
    cv2.imwrite(str(root / f'build/{dst}_tex_final.png'), out); print('necksmooth texels', int(ok.sum()))
