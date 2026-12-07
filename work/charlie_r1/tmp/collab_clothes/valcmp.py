"""Compare Godot renders at solved body cameras with the drawing (xcc). Side-by-side + 50% blend, and silhouette IoU of the
Godot render vs the CPU model silhouette convention check. usage: valcmp.py CAMJSON RENDERDIR OUT.png"""
import sys, json, numpy as np, cv2
cam = json.load(open(sys.argv[1])); rd = sys.argv[2]
ref = cv2.imread('../../../../assets/concepts/charlie_turn_r1/body_turn.png'); seg = np.load('seg_body_turn.npz')
rows = []; out = {}
for r in cam:
    x0, x1 = r['crop']; R = cv2.imread(f"{rd}/{r['shot']['name']}.png")
    D = ref[:, x0:x1]
    if R.shape[:2] != D.shape[:2]: R = cv2.resize(R, (D.shape[1], D.shape[0]))
    bg = np.median(R[:5].reshape(-1, 3), 0)
    m = np.linalg.norm(R.astype(float)-bg, axis=2) > 12
    fg = seg['fg'][:, x0:x1]
    out[r['panel']] = dict(render_fg_px=int(m.sum()), inside_drawing=float((m & fg).sum()/m.sum()))
    rows.append(np.concatenate([D, R, cv2.addWeighted(D, .5, R, .5, 0)], 1))
h = max(x.shape[0] for x in rows)
cv2.imwrite(sys.argv[3], cv2.resize(np.concatenate(rows, 1), None, fx=.5, fy=.5))
print(json.dumps(out))
