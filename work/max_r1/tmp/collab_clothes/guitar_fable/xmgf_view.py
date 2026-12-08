# xmgf: CPU compare sheet: drawing crop | CPU front, drawing q34 crop | CPU yaw view, at the drawing's scale. usage: xmgf_view.py POSE.json OUT.jpg [zoom=2]
import sys, os, json, numpy as np, cv2
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from xmg_rig import Rig; import xmg_place as PL, xmg_preview as PV, xmg_cpuview as CV
d = json.load(open(sys.argv[1])); kw = dict(a.split('=') for a in sys.argv[3:] if '=' in a); Z = int(kw.get('zoom', 2))
r = Rig(os.environ.get('XMG_BUILD')); T = PL.T_of(d['place']); P = PV.scene(r, d['pose'], T, metal=True)
I = cv2.imread('/home/jade/Documents/vibesong/assets/concepts/max_turn_r1/body_guitar.png')
top, h = 1.66935, 1.70142; S = 939 / h
def pair(x0, y0, x1, y1, midx, dtop, yaw):
    crop = cv2.resize(I[y0:y1, x0:x1], None, fx=Z, fy=Z, interpolation=cv2.INTER_CUBIC)
    cx = ((x0 + x1) / 2 - midx) / S; cy = top - ((y0 + y1) / 2 - dtop) / S
    Rm = PV.cam(yaw); c0 = np.linalg.inv(Rm) @ np.array([cx, -cy, 0.0])       # camera-plane centre (c0 in world so that view centre = (cx, cy))
    im = CV.view(P, Rm, S * Z, (x1 - x0) * Z, (y1 - y0) * Z, c0=c0, ss=2)
    return np.hstack([crop, im])
QY = float(kw.get('qyaw', -24))
if kw.get('hands'):
    Z = 5; rows = [np.hstack([pair(310, 385, 450, 500, 441, 38, 0), pair(550, 300, 690, 415, 441, 38, 0)])]
    Z = 5; rows += [np.hstack([pair(895, 385, 1035, 500, 1022, 42, QY), pair(1145, 300, 1285, 415, 1022, 42, QY)])]
else: rows = [pair(250, 170, 770, 620, 441, 38, 0), pair(840, 170, 1360, 620, 1022, 42, QY)]
cv2.imwrite(sys.argv[2], np.vstack(rows)); print('VIEW', sys.argv[2])
