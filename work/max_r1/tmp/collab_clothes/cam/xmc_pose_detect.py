# Mediapipe Pose (heavy) on each body_turn view -> cam/xmc_pose_<view>.npy (33,4: x_px, y_px, z_rel, visibility) in full-image px.
# Also a figure mask per view (background distance) -> cam/xmc_mask_<view>.png
import numpy as np, cv2, mediapipe as mp, json, sys
from mediapipe.tasks.python import vision, BaseOptions
D = '/home/jade/Documents/vibesong/work/max_r1/tmp/collab_clothes/cam'
SRC = '/home/jade/Documents/vibesong/assets/concepts/max_turn_r1/body_turn.png'
MODEL = '/data/Documents/1-archive/rewind-music-video/tools/roto/models/pose_landmarker_heavy.task'
VIEWS = {'front': (40, 420), 'q34': (425, 760), 'side': (770, 1040), 'back': (1080, 1460)}
im = cv2.imread(SRC)
pl = vision.PoseLandmarker.create_from_options(vision.PoseLandmarkerOptions(
    base_options=BaseOptions(model_asset_path=MODEL), output_segmentation_masks=True, num_poses=1))
bg = np.median(np.concatenate([im[:20].reshape(-1, 3), im[-20:].reshape(-1, 3)]), 0)
for v, (x0, x1) in VIEWS.items():
    c = np.ascontiguousarray(im[:, x0:x1])
    pad = 200; cp = cv2.copyMakeBorder(c, 0, 0, pad, pad, cv2.BORDER_REPLICATE)
    r = pl.detect(mp.Image(image_format=mp.ImageFormat.SRGB, data=cv2.cvtColor(cp, cv2.COLOR_BGR2RGB)))
    if not r.pose_landmarks: print(v, 'NO POSE'); continue
    h, w = cp.shape[:2]
    L = np.array([[p.x * w - pad + x0, p.y * h, p.z * w, p.visibility] for p in r.pose_landmarks[0]])
    np.save(f'{D}/xmc_pose_{v}.npy', L)
    # figure mask from background distance (drawings: flat light bg), cleaned
    d = np.abs(im.astype(int) - bg).sum(2) > 30
    m = np.zeros(im.shape[:2], np.uint8); m[:, x0:x1] = d[:, x0:x1] * 255
    m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, np.ones((7, 7), np.uint8))
    n, lab, st, _ = cv2.connectedComponentsWithStats(m)
    k = 1 + np.argmax(st[1:, 4]); m = ((lab == k) * 255).astype(np.uint8)
    # fill holes
    ff = m.copy(); cv2.floodFill(ff, None, (0, 0), 255); m = m | (255 - ff)
    cv2.imwrite(f'{D}/xmc_mask_{v}.png', m)
    vis = im.copy()
    for i, (x, y, z, s) in enumerate(L):
        cv2.circle(vis, (int(x), int(y)), 4, (0, 0, 255) if s > .5 else (0, 200, 255), -1)
        cv2.putText(vis, str(i), (int(x) + 4, int(y)), 0, .35, (0, 0, 0), 1)
    cv2.imwrite(f'{D}/xmc_pose_{v}.jpg', vis[:, x0:x1])
    print(v, 'ok', 'mean vis', L[:, 3].mean().round(2), 'mask px', (m > 0).sum())
