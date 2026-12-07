import sys, cv2, numpy as np
T = sys.argv[1]; D = f'audit/out/{T}/body'
b = [cv2.resize(cv2.imread(f'{D}/torso_y{y:+04d}.png'), (360, 360)) for y in (0, 45, 90, 180)]
c = [cv2.resize(cv2.imread(f'{D}/body_y{y:+04d}.png'), (360, 360)) for y in (0, 24, 90, 180)]
cv2.imwrite(f'audit/{T}_sheet.jpg', np.vstack([np.hstack(b), np.hstack(c)]))
