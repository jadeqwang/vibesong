# Front + side silhouettes at equal head height (chin aligned), flat-shaded: skin / clothes / hair.
import sys, json, numpy as np, cv2
sys.path.insert(0, __file__.rsplit('/',1)[0]); import refmeasure as R
M = json.load(open('ref_measure.json'))
COL = dict(skin=np.array([150,185,225.]), clothes=np.array([150,140,125.]), hair=np.array([60,55,50.]))
def draw(C, m, view, HH=150, W=520, H=1250, guides=True):
    img = np.full((H, W, 3), 245, np.uint8); s = HH / m['head_h']; cy = 200  # chin row
    L = np.array([0.3, 0.5, 0.8]); L /= np.linalg.norm(L)
    allt = []
    for g, V, T in C['tris']:
        X = V[T]
        if view == 'side': X = np.stack([-X[...,2], X[...,1], X[...,0]], -1)   # look from character's left: forward = image left
        n = np.cross(X[:,1]-X[:,0], X[:,2]-X[:,0]); n /= np.linalg.norm(n, axis=1, keepdims=True) + 1e-12
        sh = 0.55 + 0.45*np.abs(n @ L)
        for k in range(len(X)): allt.append((X[k,:,2].mean(), X[k], COL[g]*sh[k]))
    allt.sort(key=lambda a: a[0])
    for _, X, c in allt:
        p = np.stack([W/2 + X[:,0]*s, cy - (X[:,1] - m['chin'])*s], 1)
        cv2.fillConvexPoly(img, np.round(p*8).astype(np.int32), tuple(float(v) for v in c), lineType=cv2.LINE_AA, shift=3)
    if guides:
        for k in range(-2, 9):
            y = int(cy - k*HH + (0 if k else 0)); y = int(cy + k*HH - HH)  # crown line at cy-HH, then one line per head height
            cv2.line(img, (0, y), (W, y), (200, 200, 200), 1)
    return img
names = [('snow','Snow (Blender Studio, CC-BY)'), ('max_xmc55','Max xmc55'), ('charlie_xcc_b12','Charlie xcc_b12'), ('rain','Rain (Blender Studio, CC-BY)')]
cols = []
for key, label in names:
    C = R.load_ref(key) if key in ('snow','rain','jay') else R.load_glb('../max_r1/tmp/collab_clothes/build/xmc55.glb', ['Body','MaxBody']) if key.startswith('max') else R.load_glb('../charlie_r1/tmp/collab_clothes/build/xcc_b12.glb', ['Body','CharlieBody'])
    m = M[key]; f = draw(C, m, 'front'); sd = draw(C, m, 'side', W=300)
    col = np.hstack([f, sd]); cv2.putText(col, label, (10, 30), 0, 0.8, (0,0,150), 2)
    cv2.putText(col, 'shoulders %.2f hh  neck/head w %.2f  %.1f heads' % (m['bideltoid_est_hh'], m['neck_w_over_head_w'], m['height_heads']), (10, 60), 0, 0.55, (60,60,60), 1)
    cols.append(col)
sheet = np.hstack(cols); cv2.imwrite(sys.argv[1] if len(sys.argv) > 1 else 'img/ref_sheet.jpg', sheet, [cv2.IMWRITE_JPEG_QUALITY, 88]); print('SHEET')
