# cmp.py TAG [TAG2..] : drawing (top row) vs renders (one row per TAG), crops of front / q34_r / profile_l / back -> out/cmp_TAG.jpg
import sys, cv2, numpy as np; sys.path.insert(0,'/home/jade/Documents/vibesong/work/max_r1/hair3'); from lib import *
VS=['head_front','head_q34_r','head_profile_l','head_back']; c=lambda im: cv2.resize(im[90:610,240:780],(405,390),interpolation=cv2.INTER_AREA)
rows=[np.hstack([c(cv2.imread(f'{R2}/{v}.png')) for v in VS])]+[np.hstack([c(cv2.imread(f'{HD}/out/{t}_r/{v}.png')) for v in VS]) for t in sys.argv[1:]]
cv2.imwrite(f'{HD}/out/cmp_{sys.argv[-1]}.jpg',np.vstack(rows),[cv2.IMWRITE_JPEG_QUALITY,88])
