# Opus cover 3 2026-12-05: Astra's nose/lip UV-tile atlases (1024 px, 32 px tile per quad) have no gutter: bilinear/mip sampling
# at each quad's edge picks up the NEIGHBOURING tile (unrelated colour, e.g. the dark lip parting) -> thin 'hair-like' lines along
# quad edges under the nose and a ragged lip line (blind-judge tells). Fix: shrink each tile's content into the inner (32-2g) px
# with a g px edge-replicated gutter, and scale the quads' UVs about their tile centre by the same factor.
#   images: python tools/atlasgutter.py img IN.png OUT.png [g=4]
#   UVs:    blender -b build/SRC.blend -P tools/atlasgutter.py -- OUT [g=4] [mats=JadeSkinPaint_Nose,JadeSkinPaint_Lip]
import sys
T, N = 32, 1024
if '--' in sys.argv:
    import bpy, math
    from pathlib import Path
    root = Path(__file__).resolve().parents[1]
    argv = sys.argv[sys.argv.index('--') + 1:]; out = argv[0]; o = dict(a.split('=') for a in argv[1:])
    g = int(o.get('g', 4)); s = (T - 2 * g) / T; mats = o.get('mats', 'JadeSkinPaint_Nose,JadeSkinPaint_Lip').split(',')
    me = bpy.data.objects['Body'].data; uv = me.uv_layers.active.data
    idx = [i for i, m in enumerate(me.materials) if m and m.name in mats]; nf = 0
    for p in me.polygons:
        if p.material_index not in idx: continue
        L = list(p.loop_indices); cu = sum(uv[l].uv[0] for l in L) / len(L); cv = sum(uv[l].uv[1] for l in L) / len(L)
        tx, ty = math.floor(cu * N / T), math.floor(cv * N / T); cx, cy = (tx + .5) * T / N, (ty + .5) * T / N
        for l in L: u, v = uv[l].uv; uv[l].uv = (cx + (u - cx) * s, cy + (v - cy) * s)
        nf += 1
    print('atlasgutter faces', nf, 'scale', s, flush=True)
    bpy.ops.wm.save_as_mainfile(filepath=str(root / f'build/{out}.blend'))
else:
    import cv2, numpy as np
    _, _, src, dst = sys.argv[:4]; o = dict(a.split('=') for a in sys.argv[4:]); g = int(o.get('g', 4)); inner = T - 2 * g
    a = cv2.imread(src); outi = a.copy()
    for y in range(0, a.shape[0], T):
        for x in range(0, a.shape[1], T):
            t = a[y:y + T, x:x + T]
            if t.max() == 0: continue
            r = cv2.resize(t, (inner, inner), interpolation=cv2.INTER_AREA)
            outi[y:y + T, x:x + T] = cv2.copyMakeBorder(r, g, g, g, g, cv2.BORDER_REPLICATE)
    cv2.imwrite(dst, outi); print('atlasgutter image', src, '->', dst)
