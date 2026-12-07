# collab_ear/sheet.py OUT.jpg COLS TILE img1 img2 ... : labelled contact sheet
import sys, os, cv2, numpy as np
out, C, T = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]); fs = sys.argv[4:]
rows = (len(fs) + C - 1) // C; S = np.full((rows * (T + 22), C * T, 3), 255, np.uint8)
for i, f in enumerate(fs):
    im = cv2.resize(cv2.imread(f), (T, T), interpolation=cv2.INTER_AREA); r, c = divmod(i, C)
    S[r * (T + 22) + 22:r * (T + 22) + 22 + T, c * T:(c + 1) * T] = im
    cv2.putText(S, os.path.basename(f)[:-4], (c * T + 4, r * (T + 22) + 16), cv2.FONT_HERSHEY_SIMPLEX, .5, (0, 0, 0), 1, cv2.LINE_AA)
cv2.imwrite(out, S, [cv2.IMWRITE_JPEG_QUALITY, 90])
