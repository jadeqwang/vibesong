# eyecrop.py VIEW TAG [TAG..] : both eyes of a view at native render scale x3, reference on top, one row per build -> scratchpad eyecrop.jpg
import sys, cv2, numpy as np
W = '/home/jade/Documents/vibesong/work/max_r1'; v = sys.argv[1]
r = cv2.imread(f'/home/jade/Documents/vibesong/assets/concepts/max_turn_r1/{v}.png'); lm = np.load(f'{W}/metric/ref/{v}_mp.npy')
y = int(lm[[33, 263], 1].mean()); x0 = int(lm[[33, 263], 0].min()) - 60; x1 = int(lm[[33, 263], 0].max()) + 60
c = lambda im: cv2.resize(im[y - 40:y + 40, x0:x1], None, fx=3, fy=3, interpolation=cv2.INTER_CUBIC)
cv2.imwrite('/home/jade/Documents/vibesong/work/max_r1/tmp/eyecrop.jpg', np.vstack([c(r)] + [c(cv2.imread(f'{W}/metric/out/{t}/{v}.png')) for t in sys.argv[2:]]))
