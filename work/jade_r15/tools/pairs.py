import cv2, numpy as np, sys
sys.path.insert(0, '/home/jade/Documents/vibesong/work/jade_r15/tools')
tag = sys.argv[1]; R2 = '/home/jade/Documents/vibesong/assets/concepts/jade_turn_r2'
for v, (x, y) in {'head_front': (262, 230), 'head_q34_l': (172, 230), 'head_q34_r': (372, 230), 'head_profile_l': (140, 200), 'head_q34_low': (200, 230), 'head_high_front': (262, 280)}.items():
    a = cv2.imread(f'{R2}/{v}.png')[y:y + 500, x:x + 500]; b = cv2.imread(f'metric/out/{tag}/{v}.png')[y:y + 500, x:x + 500]
    cv2.imwrite(f'metric/out/{tag}/_pair_{v}.jpg', np.hstack([a, b]), [cv2.IMWRITE_JPEG_QUALITY, 93])
