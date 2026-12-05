# pair.py TAG name1 name2 ... [w] : hstack of out/TAG_e/<name>.png at width w -> out/TAG_p.jpg (quick full-res look at diag2 zooms)
import sys, cv2, numpy as np
T = sys.argv[1]; a = sys.argv[2:]; w = int(a.pop()) if a[-1].isdigit() else 760
ims = [cv2.resize(cv2.imread(f'out/{T}_e/{n}.png'), (w, w), interpolation=cv2.INTER_AREA) for n in a]
cv2.imwrite(f'out/{T}_p.jpg', np.hstack(ims), [cv2.IMWRITE_JPEG_QUALITY, 90])
