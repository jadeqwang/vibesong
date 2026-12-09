import sys,cv2,numpy as np
V5='/home/jade/Documents/vibesong/assets/concepts/jade_turn_r2_bun/v5'
out=sys.argv[1]; views=sys.argv[2].split(','); dirs=sys.argv[3:]
rows=[]
for v in views:
    t=[]
    for d in ([V5] if not v.startswith('rear') else [])+dirs:
        im=cv2.imread(f'{d}/{v}.png'); im=cv2.resize(im,(1024,1280))[0:900,62:962]
        t.append(cv2.resize(im,(450,450)))
    while len(t)<len(dirs)+1: t.insert(0,np.full((450,450,3),255,np.uint8))
    rows.append(np.hstack(t))
cv2.imwrite(out,np.vstack(rows),[cv2.IMWRITE_JPEG_QUALITY,88])
