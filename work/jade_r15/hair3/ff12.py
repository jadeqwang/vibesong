# ff12.py OUT.jpg VIEW TAG [TAG...] : drawing | renders (metric/out/TAG/VIEW.png from face12.sh), cropped to the eye band (BOX=x0,y0,x1,y1 at 1024), 2x
import sys, os, cv2, numpy as np
W = '/home/jade/Documents/vibesong'; out, v, tags = sys.argv[1], sys.argv[2], sys.argv[3:]; x0, y0, x1, y1 = [int(x) for x in os.environ.get('BOX', '250,280,780,480').split(',')]
ims = [cv2.imread(f'{W}/assets/concepts/jade_turn_r2/{v}.png')] + [cv2.imread(f'{W}/work/jade_r15/metric/out/{t}/{v}.png') for t in tags]
cv2.imwrite(out, np.vstack([cv2.resize(i[y0:y1, x0:x1], None, fx=float(os.environ.get('SC', 2)), fy=float(os.environ.get('SC', 2)), interpolation=cv2.INTER_CUBIC) for i in ims]), [cv2.IMWRITE_JPEG_QUALITY, 92])
