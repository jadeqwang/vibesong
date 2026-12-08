"""Jade sheet: drawing | candidate per view (front, 3/4, profile, back) from the body shots of a jc render dir.
usage: jadesheet.py TAG RENDERDIR "header text"  -> view/TAG_jade.jpg"""
import sys, cv2, numpy as np, json
tag, rd, hdr = sys.argv[1:4]
fit = lambda im, h: cv2.resize(im, (int(im.shape[1]*h/im.shape[0]), h), interpolation=cv2.INTER_AREA)
cam = json.load(open('xcc_cam2.json')); ref = cv2.imread('/home/jade/Documents/vibesong/assets/concepts/charlie_turn_r1/body_turn.png'); row = []
for r, v in zip(cam, ['front', '3/4', 'profile', 'back']):
    x0, x1 = r['crop']; n = r['shot']['name']; a = fit(ref[:, x0:x1], 760); b = fit(cv2.imread(f'{rd}/{n}.png'), 760)
    for im, l in ((a, 'drawing'), (b, tag)): cv2.putText(im, f'{v} {l}', (8, 26), 0, 0.7, (0, 0, 0), 2)
    row += [a, b, np.full((760, 14, 3), 255, np.uint8)]
s = np.hstack(row); h = np.full((44, s.shape[1], 3), 255, np.uint8)
cv2.putText(h, hdr, (8, 30), 0, 0.62, (0, 0, 0), 1)
cv2.imwrite(f'view/{tag}_jade.jpg', np.vstack([h, s]), [cv2.IMWRITE_JPEG_QUALITY, 88]); print('SHEET', f'view/{tag}_jade.jpg')
