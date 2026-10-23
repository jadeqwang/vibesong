"""Contact sheet of every frame's mouth crop (FaceMesh-centred), labelled with frame# and clip time."""
import sys, numpy as np, cv2, mediapipe as mp
from PIL import Image, ImageDraw
take, out = sys.argv[1], sys.argv[2]; crop = [float(v) for v in sys.argv[3].split(",")]; f0, f1 = int(sys.argv[4]), int(sys.argv[5])
cap = cv2.VideoCapture(take); fps = cap.get(cv2.CAP_PROP_FPS)
fm = mp.solutions.face_mesh.FaceMesh(static_image_mode=False, max_num_faces=1, refine_landmarks=True, min_detection_confidence=.3)
tiles = []; last = None; i = -1
while True:
    ok, f = cap.read(); i += 1
    if not ok or i > f1: break
    H, Wd = f.shape[:2]; x0, y0 = int(crop[0]*Wd), int(crop[1]*H); sub = f[y0:int(crop[3]*H), x0:int(crop[2]*Wd)]; h, w = sub.shape[:2]
    r = fm.process(cv2.cvtColor(sub, cv2.COLOR_BGR2RGB))
    if r.multi_face_landmarks:
        L = r.multi_face_landmarks[0].landmark; c = np.array([(L[13].x + L[14].x)/2*w + x0, (L[13].y + L[14].y)/2*h + y0]); fh = abs(L[152].y - L[10].y)*h; last = (c, fh)
    if i < f0 or last is None: continue
    c, fh = last; s = int(fh*0.42)
    cx, cy = int(c[0]), int(c[1]); m = f[max(0, cy-s//2):cy+s//2, max(0, cx-int(s*0.8)):cx+int(s*0.8)]
    m = cv2.resize(m, (128, 80)); im = Image.fromarray(cv2.cvtColor(m, cv2.COLOR_BGR2RGB)); d = ImageDraw.Draw(im); d.rectangle([0, 0, 60, 11], fill=(0, 0, 0)); d.text((2, 0), f"{i} {i/fps:.2f}", fill=(255, 255, 0)); tiles.append(im)
cols = 12; rows = (len(tiles) + cols - 1)//cols; sheet = Image.new("RGB", (cols*128, rows*80))
for k, im in enumerate(tiles): sheet.paste(im, ((k % cols)*128, (k//cols)*80))
sheet.save(out); print(out, len(tiles))
