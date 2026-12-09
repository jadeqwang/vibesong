"""rows per view: v5 | b | X  (crop of the head). usage: cmp3.py DIR_X OUT.jpg [views]"""
import sys; sys.path.insert(0,'.'); from lib3d import *
d=sys.argv[1]; out=sys.argv[2]; views=sys.argv[3:] or VIEWS; rows=[]
for v in views:
    ims=[cv2.imread(f'{V5}/{v}.png'),cv2.imread(f'../3d_astra/renders/final/{v}.png'),cv2.imread(f'{d}/{v}.png')]
    rows.append(np.hstack([i[80:900,80:944] for i in ims]))
im=np.vstack(rows); cv2.imwrite(out,cv2.resize(im,None,fx=.42,fy=.42),[cv2.IMWRITE_JPEG_QUALITY,88])
