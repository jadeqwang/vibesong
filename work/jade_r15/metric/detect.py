# mediapipe FaceMesh (478 pts incl. iris) on an image -> npy (478,3) in px (z relative), or None
import sys, numpy as np, cv2, mediapipe as mp
_fm = None
def detect(img_bgr):
    global _fm
    if _fm is None:
        from mediapipe.tasks.python import vision, BaseOptions
        _fm = vision.FaceLandmarker.create_from_options(vision.FaceLandmarkerOptions(
            base_options=BaseOptions(model_asset_path='/home/jade/Documents/vibesong/work/jade_r15/dl/mp/face_landmarker.task'),
            num_faces=1, min_face_detection_confidence=0.2, min_face_presence_confidence=0.2))
    h, w = img_bgr.shape[:2]
    r = _fm.detect(mp.Image(image_format=mp.ImageFormat.SRGB, data=np.ascontiguousarray(cv2.cvtColor(img_bgr, cv2.COLOR_BGR2RGB))))
    if not r.face_landmarks: return None
    return np.array([[p.x * w, p.y * h, p.z * w] for p in r.face_landmarks[0]], np.float32)
if __name__ == '__main__':
    import glob, os
    out = sys.argv[2]; os.makedirs(out, exist_ok=True)
    for f in sorted(glob.glob(sys.argv[1])):
        im = cv2.imread(f); L = detect(im); n = os.path.basename(f)[:-4]
        print(n, None if L is None else L[:, :2].mean(0))
        if L is None: continue
        np.save(f'{out}/{n}_mp.npy', L)
        v = im.copy()
        for x, y, _ in L: cv2.circle(v, (int(round(x)), int(round(y))), 1, (0, 255, 0), -1)
        cv2.imwrite(f'{out}/{n}_mp.jpg', v[100:724, 150:874])
