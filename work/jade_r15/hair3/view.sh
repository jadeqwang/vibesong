#!/bin/bash
# view.sh TAG : out/TAG_view.jpg (front, profile_r, q34_l, back)
cd /home/jade/Documents/vibesong/work/jade_r15/hair3/out; ../../.venv/bin/python -c "
import cv2,numpy as np
a=[cv2.imread(f'$1_r/{v}.png') for v in ['head_front','head_profile_r','head_q34_l','head_back']]
cv2.imwrite('$1_view.jpg',np.vstack([np.hstack(a[:2]),np.hstack(a[2:])]),[cv2.IMWRITE_JPEG_QUALITY,90])"
