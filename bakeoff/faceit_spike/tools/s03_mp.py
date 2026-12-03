"""s03_mp.py IMG MODEL OUT.json: MediaPipe FaceLandmarker (478 pts, normalised image coords) on the front render."""
import sys, json, mediapipe as mp
from mediapipe.tasks.python import vision, BaseOptions
img, model, out = sys.argv[1:4]
det = vision.FaceLandmarker.create_from_options(vision.FaceLandmarkerOptions(base_options=BaseOptions(model_asset_path=model), num_faces=1))
r = det.detect(mp.Image.create_from_file(img))
assert r.face_landmarks, 'no face found'
json.dump([[p.x, p.y, p.z] for p in r.face_landmarks[0]], open(out, 'w'))
print('MP points', len(r.face_landmarks[0]))
