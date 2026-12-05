# sh12.py OUT.jpg TAG [TAG ...] : r12 temple sheet from metric/out/TAG/region_z8 (z12.sh): per region (temple = character's right, temple2 = left) rows front / q34_l / q34_r, columns drawing | TAG | TAG ... (SC = scale, default .375)
import sys, os, cv2, numpy as np
W = '/home/jade/Documents/vibesong/work/jade_r15/metric/out'; out, tags = sys.argv[1], sys.argv[2:]; sc = float(os.environ.get('SC', .375)); blocks = []
for reg in os.environ.get('REGS', 'temple temple2').split():
    rows = []
    for v in ['head_front', 'head_q34_l', 'head_q34_r']:
        rows.append(np.hstack([cv2.imread(f'{W}/{tags[0]}/region_z8/{reg}_{v}_ref.png')] + [cv2.imread(f'{W}/{t}/region_z8/{reg}_{v}.png') for t in tags]))
    blocks.append(np.vstack(rows)); blocks.append(np.full((blocks[-1].shape[0], 12, 3), 255, np.uint8))
cv2.imwrite(out, cv2.resize(np.hstack(blocks[:-1]), None, fx=sc, fy=sc, interpolation=cv2.INTER_AREA), [cv2.IMWRITE_JPEG_QUALITY, 90])
