"""Head-body STACK vs the turnaround (xcc, Jade rule: stack centred as on the turnaround). Per panel (front/q34/side/back, solved
cams, panel shots posefixed for GLB): horizontal centre of the silhouette (run through the head-centre column) at world heights
ear 1.45, neck 1.335, shoulder 1.27, chest 1.15, waist 1.00, hip 0.90 m; model (Body+CharlieBody+hair/cap) vs drawn figure.
Reports cm offsets model-drawing (+ = image right) and the stack relative to the ear (band - ear) for both.
usage: stack.py GLB SHOTS4.json TAG   -> view/stack_TAG.jpg + male/stack_TAG.json"""
import sys, json, numpy as np, cv2
sys.path.insert(0, '/home/jade/Documents/vibesong/work/charlie_r1/tmp/collab_clothes')
import glbpose as gp, camlib as cl
GLBP, SHOTS, TAG = sys.argv[1:4]
R = '/home/jade/Documents/vibesong/work/charlie_r1/tmp/collab_clothes/'
cams = json.load(open(R+'xcc_cam2.json')); shots = {s['name']: s for s in json.load(open(SHOTS))}
C = np.load(R+'seg_body_turn.npz')['cls']; IM = cv2.imread('/home/jade/Documents/vibesong/assets/concepts/charlie_turn_r1/body_turn.png')
import os
UT = float(os.environ.get('XCC_UNTILT', '0'))   # body pitched by UT deg (nod-down) under the head: un-tilt the whole figure (= camera tilted with the body)
from scipy.spatial.transform import Rotation as _Rot
_R = _Rot.from_euler('x', -UT, degrees=True).as_matrix(); PIV = np.array([0.0, 1.35, 0.0])
ut = lambda X: (np.asarray(X, float)-PIV) @ _R.T + PIV
D = gp.load(GLBP); HAIRM = {'cap', 'fringe', 'CharlieRightCurlEnds', 'CharlieCap', 'CharlieCurls'}
names = [n for n in D['meshes'] if n in ('Body', 'CharlieBody') or n in HAIRM]
BANDS = [('ear', 1.45), ('neck', 1.335), ('shoulder', 1.27), ('chest', 1.15), ('waist', 1.00), ('hip', 0.90)]
VIEW = {0: 'front', 1: 'q34', 2: 'side', 3: 'back'}; out = {}; tiles = []
for r in cams:
    v = VIEW[r['panel']]; pose = shots[r['shot']['name']].get('pose', {})
    cam = (r['yaw'], r['pitch'], r['roll'], r['px_per_m'], r['cx'], r['cy']); s = r['px_per_m']; x0, x1 = r['crop']
    mk = np.zeros(C.shape, bool)
    for (n, m, V, F) in gp.posed(D, pose, names=names): mk |= cl.raster(cl.project(ut(V), *cam), F, C.shape)
    fig = C > 0; fig[:, :x0] = fig[:, x1:] = False; mk[:, :x0] = mk[:, x1:] = False
    J = gp.joint_pos(D, pose); hcx = cl.project(ut(np.array([J['Head']])), *cam)[0][0]
    def mid(mask, yy, xc):
        row = mask[yy]; xc = int(xc)
        if not row[xc]:
            on = np.flatnonzero(row)
            if not len(on): return None
            xc = on[np.argmin(np.abs(on-xc))]
        l = r_ = xc
        while l > x0 and row[l-1]: l -= 1
        while r_ < x1-1 and row[r_+1]: r_ += 1
        return (l+r_)/2, l, r_
    o = {}; vis = IM.copy(); ed = cv2.Canny(mk.astype(np.uint8)*255, 50, 150) > 0; vis[ed] = (255, 0, 255)
    for b, yw in BANDS:
        yy = int(round(cl.project(np.array([[0, yw, 0]]), *cam)[0][1]))
        a = mid(mk, yy, hcx); d = mid(fig, yy, hcx)
        if a is None or d is None: continue
        o[b] = dict(model=round(float((a[0]-hcx)/s*100), 1), drawing=round(float((d[0]-hcx)/s*100), 1), off_cm=round(float((a[0]-d[0])/s*100), 1), front_edge_cm=round(float((a[1]-d[1])/s*100), 1), back_edge_cm=round(float((a[2]-d[2])/s*100), 1))
        cv2.circle(vis, (int(a[0]), yy), 5, (255, 0, 255), -1); cv2.circle(vis, (int(d[0]), yy), 5, (0, 160, 0), 2)
        cv2.putText(vis, f"{b} {o[b]['off_cm']:+.1f}", (x1-150, yy), 0, 0.5, (0, 0, 200), 1)
    if 'ear' in o:
        for b in o: o[b]['rel_ear'] = dict(model=round(o[b]['model']-o['ear']['model'], 1), drawing=round(o[b]['drawing']-o['ear']['drawing'], 1))
    out[v] = o; ys = np.flatnonzero(fig.any(1)); tiles.append(vis[max(ys[0]-20, 0):ys[-1]+20, x0:x1])
H = min(t.shape[0] for t in tiles); sheet = np.hstack([cv2.resize(t, (int(t.shape[1]*H/t.shape[0]), H)) for t in tiles])
hdr = np.full((40, sheet.shape[1], 3), 255, np.uint8)
cv2.putText(hdr, f'{TAG}: stack vs turnaround. magenta = model outline + model centre, green ring = drawn centre; numbers = model-drawing cm', (6, 26), 0, 0.55, (0, 0, 0), 1)
cv2.imwrite(R+f'view/stack_{TAG}.jpg', np.vstack([hdr, sheet]), [cv2.IMWRITE_JPEG_QUALITY, 88])
json.dump(out, open(R+f'male/stack_{TAG}.json', 'w'), indent=1)
for v, o in out.items(): print('STACK', v, ' '.join(f"{b} {x['off_cm']:+.1f}(rel {x.get('rel_ear',{}).get('model',0):+.1f}/{x.get('rel_ear',{}).get('drawing',0):+.1f})" for b, x in o.items()))
