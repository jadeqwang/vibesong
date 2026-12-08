# Jade sheet: drawing + newest only, 4 views (top), outline overlay row (bottom), silhouette IoU (rows >= 229, face-registered cams of
# fullbody_r38/align.json, same metric as Astra ab07: intersection / union of fg masks). usage: sheet.py RENDERDIR LABEL OUT.jpg [metrics.json]
import sys, os, json, numpy as np, cv2
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import cam
RD, LAB, OUT = sys.argv[1:4]; MJ = sys.argv[4] if len(sys.argv) > 4 else None
import seg
D = cam.drawing(); H = D.shape[0]; Dm = seg.seg()['fill'].astype(np.uint8);   # hole-filled (white jacket ~ background colour)
WIDE = 448; font = cv2.FONT_HERSHEY_SIMPLEX
bgc = np.median(D[:8].reshape(-1, 3), 0).astype(np.uint8)
def warp(v):
    R = cv2.imread(f'{RD}/{v}.png'); a = cam.A[v]; s = a['scale_render_to_drawing']; t = a['t']
    x0, x1 = cam.PANEL[v]; ox = (x0 + x1) / 2 - WIDE / 2
    M = np.float32([[s, 0, t[0] - ox], [0, s, t[1]]]); rb = tuple(int(c) for c in np.median(R[:8].reshape(-1, 3), 0))
    return cv2.warpAffine(R, M, (WIDE, H), flags=cv2.INTER_AREA, borderValue=rb), ox
top, bot, met = [], [], {}
for v in ('front', 'q34', 'profile', 'back'):
    x0, x1 = cam.PANEL[v]; w, ox = warp(v); ox = int(round(ox))
    pad = (WIDE - 384) // 2; dd = np.full((H, WIDE, 3), bgc, np.uint8); dd[:, pad:pad + 384] = D[:, x0:x1]
    dm = np.zeros((H, WIDE), np.uint8); dm[:, pad:pad + 384] = Dm[:, x0:x1]
    rm = cam.fgmask(w)
    # neighbour figures of the drawing are outside the panel; compare inside the panel columns only
    pm = np.zeros((H, WIDE), bool); pm[:, pad:pad + 384] = True
    a = (rm > 0) & pm; b = (dm > 0) & pm; a[:229] = False; b[:229] = False
    iou = float((a & b).sum() / max((a | b).sum(), 1)); met[v] = round(iou, 4)
    d1 = dd.copy(); w1 = w.copy()
    cv2.putText(d1, f'{v} - drawing', (10, 24), font, 0.7, (40, 40, 40), 2, cv2.LINE_AA)
    cv2.putText(w1, f'{v} - {LAB}', (10, 24), font, 0.7, (40, 40, 40), 2, cv2.LINE_AA)
    top += [d1, np.full((H, 4, 3), 255, np.uint8), w1, np.full((H, 10, 3), 255, np.uint8)]
    o = dd.copy(); cn, _ = cv2.findContours((rm > 0).astype(np.uint8), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
    cv2.drawContours(o, cn, -1, (0, 0, 255), 2)
    cv2.putText(o, f'{v}: {LAB} outline  IoU {iou:.3f}', (10, 24), font, 0.6, (0, 0, 200), 2, cv2.LINE_AA)
    o2 = w.copy(); cn2, _ = cv2.findContours((dm > 0).astype(np.uint8), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
    cv2.drawContours(o2, cn2, -1, (0, 160, 0), 2); cv2.putText(o2, 'drawing outline (green)', (10, 24), font, 0.6, (0, 120, 0), 2, cv2.LINE_AA)
    bot += [o, np.full((H, 4, 3), 255, np.uint8), o2, np.full((H, 10, 3), 255, np.uint8)]
T = np.hstack(top); B = np.hstack(bot)
B = np.hstack([B, np.full((H, T.shape[1] - B.shape[1], 3), 255, np.uint8)]) if B.shape[1] < T.shape[1] else B[:, :T.shape[1]]
cv2.imwrite(OUT, np.vstack([T, np.full((8, T.shape[1], 3), 255, np.uint8), B]), [cv2.IMWRITE_JPEG_QUALITY, 88])
met['mean'] = round(float(np.mean([met[v] for v in ('front', 'q34', 'profile', 'back')])), 4)
print('SHEET', OUT, json.dumps(met))
if MJ: json.dump(met, open(MJ, 'w'), indent=1)
