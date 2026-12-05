import sys, os; sys.path.insert(0, '/home/jade/Documents/vibesong/work/max_r1/tools')
from fitlib import *
SHOT='head_front_sing'; t = target(SHOT); img = t['raw'].copy()
lm = np.load(f'{W15}/metric/ref/{SHOT}_mp.npy')[:, :2]; OUTER = [61, 146, 91, 181, 84, 17, 314, 405, 321, 375, 291, 409, 270, 269, 267, 0, 37, 39, 40, 185]
hull = cv2.convexHull(lm[OUTER].astype(np.float32)).astype(np.int32); mk = np.zeros((1024, 1024), np.uint8); cv2.fillConvexPoly(mk, hull, 255)
DIL=22; mk2 = cv2.dilate(mk, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2*DIL+1, 2*DIL+1))); al = np.clip(cv2.GaussianBlur(mk2.astype(np.float32)/255, (0,0), 4)*1.6-0.3, 0, 1)
rows=[]
for nm, a in [('mo', al)] + [(f'{i},{o}', None) for i, o in [(3,9),(6,12),(0,6)]]:
    if a is None:
        i, o = [float(x) for x in nm.split(',')]; dt = cv2.distanceTransform(255 - mk, cv2.DIST_L2, 5); tt = np.clip((dt - i)/(o - i), 0, 1); a = 1 - tt*tt*(3-2*tt)
    im = img.astype(np.float32).copy(); im = im * (1 - 0.5*a[..., None]) + np.array([0,255,0])*0.5*a[..., None]
    x0,y0,x1,y1 = hull[:,0,0].min()-60, hull[:,0,1].min()-60, hull[:,0,0].max()+60, hull[:,0,1].max()+60
    c = im[y0:y1, x0:x1].astype(np.uint8); cv2.putText(c, nm, (5,20), 0, .6, (0,0,0), 2); rows.append(c)
cv2.imwrite('/home/jade/Documents/vibesong/work/max_r1/r5/lp/alphavis.jpg', np.vstack(rows)); print(img.shape, img.dtype, img.max())
