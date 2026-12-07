# Sheet for Jade: the drawing (body_turn.png crops) + the NEWEST candidate only. usage: jade_sheet.py TAG OUT.jpg
import sys, cv2, numpy as np
T, OUT = sys.argv[1:3]; D = '/home/jade/Documents/vibesong/'; N = D + 'work/max_r1/tmp/collab_clothes/neck_fable/'
ref = cv2.imread(D + 'assets/concepts/max_turn_r1/body_turn.png'); S = 560
views = [('front', 236, 'neck_front'), ('three-quarter', 578, 'neck_q34_l'), ('side', 905, 'neck_profile_l'), ('back', 1275, 'neck_back')]
top, bot = [], []
for nm, cx, shot in views:
    c = ref[178:318, cx - 70:cx + 70]; c = cv2.resize(c, (S, S), interpolation=cv2.INTER_LANCZOS4)
    cv2.putText(c, 'drawing: ' + nm, (10, 28), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (40, 40, 40), 2); top.append(c)
    im = cv2.imread(N + 'audit/out/%s/neck4/%s.png' % (T, shot)); m = im[60:620, 104:664]; m = cv2.resize(m, (S, S), interpolation=cv2.INTER_AREA)
    cv2.putText(m, '3D model (%s): %s, bare, collar-open framing' % (T, nm), (10, 28), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (40, 40, 40), 2); bot.append(m)
cv2.imwrite(OUT, np.vstack([np.hstack(top), np.hstack(bot)]), [cv2.IMWRITE_JPEG_QUALITY, 93]); print('SHEET', OUT)
