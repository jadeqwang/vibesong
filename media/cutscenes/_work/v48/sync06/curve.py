"""v48_sync06: per-frame lip gap (FaceMesh 13-14 / face height 10-152) of a take -> NPY [t, gap]."""
import sys, numpy as np, cv2, mediapipe as mp
take, out = sys.argv[1], sys.argv[2]; crop = [float(v) for v in sys.argv[3].split(",")]
cap = cv2.VideoCapture(take); fps = cap.get(cv2.CAP_PROP_FPS)
fm = mp.solutions.face_mesh.FaceMesh(static_image_mode=False, max_num_faces=1, refine_landmarks=True, min_detection_confidence=.3)
g = []; wid = []
while True:
    ok, f = cap.read()
    if not ok: break
    h, w = f.shape[:2]; f = f[int(crop[1]*h):int(crop[3]*h), int(crop[0]*w):int(crop[2]*w)]; h, w = f.shape[:2]
    r = fm.process(cv2.cvtColor(f, cv2.COLOR_BGR2RGB))
    if not r.multi_face_landmarks: g.append(np.nan); wid.append(np.nan); continue
    L = r.multi_face_landmarks[0].landmark; P = lambda i: np.array([L[i].x*w, L[i].y*h])
    fh = np.linalg.norm(P(10)-P(152)); g.append(np.linalg.norm(P(13)-P(14))/fh); wid.append(np.linalg.norm(P(61)-P(291))/fh)
g = np.array(g); t = np.arange(len(g))/fps
np.save(out, np.stack([t, g, np.array(wid)])); print(out, fps, len(g), np.isnan(g).sum())
