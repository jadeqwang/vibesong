"""Before/after bare-body outlines on Charlie's turnaround at the solved cameras (4 views) + a header with the numbers (xcc).
usage: xcc_ba_overlay.py BEFORE_meas.npz AFTER_meas.npz OUT.jpg [zoom=0|1]   (meas npz/json from xcc_bodymeas.py)"""
import sys, json, numpy as np, cv2
B, A, OUT = sys.argv[1:4]; ZOOM = len(sys.argv) > 4 and sys.argv[4] == '1'
im = cv2.imread('/home/jade/Documents/vibesong/assets/concepts/charlie_turn_r1/body_turn.png')
cams = json.load(open('/home/jade/Documents/vibesong/work/charlie_r1/tmp/collab_clothes/xcc_cam2.json'))
mb, ma = np.load(B), np.load(A); jb, ja = json.load(open(B.replace('.npz', '.json'))), json.load(open(A.replace('.npz', '.json')))
VIEW = {0: 'front', 1: 'q34', 2: 'side', 3: 'back'}; tiles = []
for r in cams:
    v = VIEW[r['panel']]; x0, x1 = r['crop']
    ov = (im.astype(float)*0.6+255*0.4).astype(np.uint8)
    for M, col in ((mb[v], (40, 40, 230)), (ma[v], (230, 90, 0))):
        cnt, _ = cv2.findContours((M > 0).astype(np.uint8), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE); cv2.drawContours(ov, cnt, -1, col, 1 if ZOOM else 2)
    t = ov[:, x0:x1]
    if ZOOM:   # neck/shoulder close-up: rows around the chin
        ys = np.flatnonzero((ma[v] == 2).any(1)); y0 = max(0, ys.max()-60) if len(ys) else 150
        t = cv2.resize(t[y0:y0+200], None, fx=2.5, fy=2.5, interpolation=cv2.INTER_NEAREST)
    t = t.copy(); cv2.putText(t, v, (8, 24), 0, 0.7, (0, 0, 0), 2); tiles.append(t)
h = max(t.shape[0] for t in tiles); tiles = [np.pad(t, ((0, h-t.shape[0]), (0, 6), (0, 0)), constant_values=255) for t in tiles]
sheet = np.hstack(tiles)
def fmt(j):
    f = j['views']['front']; q = j['views']['q34']; s = j['views']['side']; b = j['views']['back']
    return ('shoulder top cm (+ = below drawn tee) front L%+.1f R%+.1f | q34 L%+.1f R%+.1f | profile arm %+.1f depth front %+.1f back %+.1f | back L%+.1f R%+.1f || chin->shoulder %.1f (drawing %.1f) | nape->shoulder %.1f (drawing %.1f) | bideltoid %.2f hh (drawn tee %.2f) | neck %.1f cm'
            % (f['L'], f['R'], q['L'], q['R'], s['arm'], s['depth_front_cm'], s['depth_back_cm'], b['L'], b['R'], f['chin_to_shoulder_cm']['model'], f['chin_to_shoulder_cm']['drawing'],
               b['nape_to_shoulder_cm']['model'], b['nape_to_shoulder_cm']['drawing'], f['bideltoid_hh']['model'], f['bideltoid_hh']['drawing_tee'], f['neck_width_cm']))
hdr = np.full((96, sheet.shape[1], 3), 255, np.uint8)
cv2.putText(hdr, 'Charlie bare body vs body_turn.png at the solved cameras (drawing is clothed). RED = %s   BLUE = %s' % (jb['label'], ja['label']), (8, 22), 0, 0.55, (0, 0, 0), 1)
cv2.putText(hdr, 'RED  ' + fmt(jb), (8, 50), 0, 0.42, (40, 40, 230), 1); cv2.putText(hdr, 'BLUE ' + fmt(ja), (8, 78), 0, 0.42, (230, 90, 0), 1)
cv2.imwrite(OUT, np.vstack([hdr, sheet]), [cv2.IMWRITE_JPEG_QUALITY, 90]); print('BA', OUT)
