"""mp_detect.py IMG MODEL OUT.json [OVERLAY.png]: MediaPipe FaceLandmarker (478 pts, normalised image coords). Run with
uv run -q --no-project --with mediapipe --with pillow python -I mp_detect.py ..."""
import sys, json, mediapipe as mp
from mediapipe.tasks.python import vision, BaseOptions
img, model, out = sys.argv[1:4]
det = vision.FaceLandmarker.create_from_options(vision.FaceLandmarkerOptions(base_options=BaseOptions(model_asset_path=model), num_faces=1,
      min_face_detection_confidence=0.2, min_face_presence_confidence=0.2))
r = det.detect(mp.Image.create_from_file(img))
if not r.face_landmarks:
    print('NO FACE'); sys.exit(2)
pts = [[p.x, p.y, p.z] for p in r.face_landmarks[0]]
json.dump(pts, open(out, 'w'))
print('MP points', len(pts))
if len(sys.argv) > 4:
    from PIL import Image, ImageDraw
    im = Image.open(img).convert('RGB'); d = ImageDraw.Draw(im); W, H = im.size
    for i, (x, y, z) in enumerate(pts):
        d.ellipse([x * W - 1.5, y * H - 1.5, x * W + 1.5, y * H + 1.5], fill=(0, 255, 0))
    im.save(sys.argv[4])
