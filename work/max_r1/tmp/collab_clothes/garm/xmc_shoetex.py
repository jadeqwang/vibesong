# Cream sneakers (drawing: RGB ~213,199,188) from the punkduck tennis shoe texture (CC BY 3.0): paint out every print
# (blue 'dp' logos, tread colour, 'Punkduck' sole lettering) and tint to cream, keeping the source shading.
# usage: xmc_shoetex.py SRC.png OUT.png
import sys, cv2, numpy as np
im = cv2.imread(sys.argv[1]); hsv = cv2.cvtColor(im, cv2.COLOR_BGR2HSV)
blue = (hsv[..., 1] > 60) & (hsv[..., 0] > 90) & (hsv[..., 0] < 140)
g = cv2.cvtColor(im, cv2.COLOR_BGR2GRAY).astype(float)
txt = (g < cv2.GaussianBlur(g, (0, 0), 8) - 40) & (g > 15)          # dark lettering / small dark marks on light areas
m = cv2.dilate((blue | txt).astype(np.uint8), np.ones((7, 7), np.uint8))
small = cv2.resize(im, None, fx=0.5, fy=0.5); ms = cv2.resize(m, None, fx=0.5, fy=0.5, interpolation=cv2.INTER_NEAREST)
fill = cv2.resize(cv2.inpaint(small, ms, 7, cv2.INPAINT_TELEA), (im.shape[1], im.shape[0]))
out = np.where(m[..., None] > 0, fill, im)
L = cv2.cvtColor(out, cv2.COLOR_BGR2GRAY).astype(float) / 255
cream = np.array([188, 199, 213.])                                  # BGR
bg = L < 0.03
res = np.clip(cream[None, None] * (0.35 + 0.72 * L[..., None]) , 0, 255)
res[bg] = 0
cv2.imwrite(sys.argv[2], res.astype(np.uint8))
print('SHOETEX painted-out texels', int(m.sum()))
