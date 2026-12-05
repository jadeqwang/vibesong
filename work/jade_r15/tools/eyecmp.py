# eyecmp.py OUT.jpg TAG [TAG..] [views=a,b] : r20 eyes. Both eyes x(1200 px wide) for the drawing and each build, per view (default front, q34_l, q34_r) -> tmp/eyes/OUT.jpg
import sys, cv2, numpy as np
W = '/home/jade/Documents/vibesong/work/jade_r15'; R = '/home/jade/Documents/vibesong/assets/concepts/jade_turn_r2'; out = sys.argv[1]; tags = [a for a in sys.argv[2:] if '=' not in a]
VW = ([a[6:].split(',') for a in sys.argv if a.startswith('views=')] or [['head_front', 'head_q34_l', 'head_q34_r']])[0]; rows = []
for v in VW:
    lm = np.load(f'{W}/metric/ref/{v.replace("_blink", "")}_mp.npy'); y = int(lm[[33, 263], 1].mean()); x0 = max(0, int(lm[[33, 263], 0].min()) - 62); x1 = min(1024, int(lm[[33, 263], 0].max()) + 62)
    c = lambda im: cv2.resize(im[y - 48:y + 42, x0:x1], (1200, int(90 * 1200 / (x1 - x0))), interpolation=cv2.INTER_CUBIC)
    rows += [c(cv2.imread(f'{R}/{v}.png'))] + [c(cv2.imread(f'{W}/metric/out/{t}/{v}.png')) for t in tags]
cv2.imwrite(f'{W}/tmp/eyes/{out}', np.vstack(rows))
