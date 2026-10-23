import sys, cv2, numpy as np
# sheet48.py OUT.jpg A B take1 take2 ... : rows = takes, 7 frames evenly over clip time A..B
out, a, b, takes = sys.argv[1], float(sys.argv[2]), float(sys.argv[3]), sys.argv[4:]
rows = []
for t in takes:
    cap = cv2.VideoCapture(t); fps = cap.get(cv2.CAP_PROP_FPS); cells = []
    for x in np.linspace(a, b, 7):
        cap.set(cv2.CAP_PROP_POS_FRAMES, int(round(x * fps))); ok, f = cap.read()
        h, w = f.shape[:2]; H = 300; f = cv2.resize(f, (round(w * H / h), H))
        cv2.putText(f, f"{x:.2f}", (6, 22), cv2.FONT_HERSHEY_SIMPLEX, .6, (0, 0, 255), 2); cells.append(f)
    rows.append(np.hstack(cells))
cv2.imwrite(out, np.vstack(rows), [cv2.IMWRITE_JPEG_QUALITY, 82])
