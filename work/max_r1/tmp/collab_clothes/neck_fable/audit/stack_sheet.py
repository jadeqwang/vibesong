# Sheet for Jade (drawing + NEWEST only): 4 turnaround views, top row = drawing | render pairs (full figure), bottom row = the drawing's head and
# torso with the model's outline drawn thin on top (head-anchored, from xmn_stack.py masks) + plumb line through the drawn ear/neck.
# usage: stack_sheet.py DRESSED_TAG BODY_RENDER_DIR STACK_PREFIX OUT.jpg [label]
import sys, cv2, numpy as np
T, RD, SP, OUT = sys.argv[1:5]; LAB = sys.argv[5] if len(sys.argv) > 5 else T
D = '/home/jade/Documents/vibesong/'; ref = cv2.imread(D + 'assets/concepts/max_turn_r1/body_turn.png')
WIN = dict(front=(40, 440), q34=(425, 770), side=(770, 1060), back=(1060, 1480)); CX = dict(front=236, q34=578, side=905, back=1275)
SHOT = dict(front='body_y+000', q34='body_y+024', side='body_y+085', back='body_y+180'); NAME = dict(front='front', q34='three-quarter', side='side', back='back')
M = np.load(SP + '_masks.npz'); k = 545.0 / (1024 / 1.85); Hh = 1000; pairs = []; ovs = []
def put(im, s, y=24, sc=0.6): cv2.putText(im, s, (8, y), cv2.FONT_HERSHEY_SIMPLEX, sc, (40, 40, 40), 1, cv2.LINE_AA)
for v, (x0, x1) in WIN.items():
    w = x1 - x0; d = ref[20:20 + Hh, x0:x1].copy(); put(d, 'drawing: ' + NAME[v])
    r = cv2.imread(f'{RD}/{SHOT[v]}.png'); r = cv2.resize(r, None, fx=k, fy=k, interpolation=cv2.INTER_AREA)
    gy = int(round((512 + 0.86 * 1024 / 1.85) * k)); cxr = int(round(384 * k)) + (CX[v] - (x0 + x1) // 2) * 0      # ground row, figure centre
    r = cv2.copyMakeBorder(r, 100, 100, 300, 300, cv2.BORDER_REPLICATE); y0 = gy + 100 - (956 - 20); xa = cxr + 300 - (CX[v] - x0)
    r = r[y0:y0 + Hh, xa:xa + w].copy(); put(r, f'3D model ({LAB})')
    pairs.append(np.hstack([d, r, np.full((Hh, 10, 3), 255, np.uint8)]))
    # overlay: head + torso, 2x, thin outlines
    m = M[v]; ya, yb = 30, 640; c = (ref[ya:yb, x0:x1].astype(float) * 0.75 + 255 * 0.25).astype(np.uint8); c = cv2.resize(c, None, fx=2, fy=2, interpolation=cv2.INTER_CUBIC)
    for cls, col in ((1, (30, 30, 230)), (3, (0, 140, 255)), (4, (200, 0, 200)), (2, (200, 150, 0))):
        mm = cv2.resize((m[ya:yb, x0:x1] == cls).astype(np.uint8), None, fx=2, fy=2, interpolation=cv2.INTER_NEAREST)
        cnt, _ = cv2.findContours(mm, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE); cv2.drawContours(c, [q for q in cnt if len(q) > 40], -1, col, 1, cv2.LINE_AA)
    put(c, f'{NAME[v]}: drawing + model outline (faces aligned)', 22, 0.55); ovs.append(c)
top = np.hstack(pairs); Wt = top.shape[1]
gap = (Wt - sum(c.shape[1] for c in ovs)) // (len(ovs) + 1); row = [np.full((ovs[0].shape[0], gap, 3), 255, np.uint8)]
for c in ovs: row += [c, np.full((c.shape[0], gap, 3), 255, np.uint8)]
row = np.hstack(row); row = cv2.copyMakeBorder(row, 0, 0, 0, Wt - row.shape[1], cv2.BORDER_CONSTANT, value=(255, 255, 255))
leg = np.full((34, Wt, 3), 255, np.uint8); put(leg, 'Outline of the 3D model on the drawing, lined up on the face: red = skin, orange = shirt, purple = jeans, blue = hair', 23, 0.6)
cv2.imwrite(OUT, np.vstack([top, np.full((12, Wt, 3), 255, np.uint8), leg, row]), [cv2.IMWRITE_JPEG_QUALITY, 92]); print('SHEET', OUT, top.shape, row.shape)
