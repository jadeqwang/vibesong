# eyetex.py TAG : r18 authored eyeball texture. The fitted eye texture has lid shadow, lash bands and skin baked around the iris; when the gaze turns the eyeball
# those rotate into the opening (the "black wedge" beside the iris in 3/4 views). Rebuilt here: clean sclera (soft white, warmer and darker away from the front),
# a radially symmetric iris from the fitted iris' own radial colour profile (lower half, which no lid covers), and the fitted main highlight kept as drawn.
# Written at 2x (2048x1024) so the limbus is not stair-stepped at 4x zoom. Edits build/TAG_etex_final.png (input: build/TAG_etex.png). Debug: log/eyetex_TAG.jpg
import sys, numpy as np, cv2
W15 = '/home/jade/Documents/vibesong/work/jade_r15'; TAG = sys.argv[1]; src = cv2.imread(f'{W15}/build/{TAG}_etex.png'); H, W = src.shape[:2]; Z = 2
big = cv2.resize(src, (W * Z, H * Z), interpolation=cv2.INTER_CUBIC).astype(np.float32); out = np.zeros_like(big); yy, xx = np.mgrid[0:H * Z, 0:W * Z].astype(np.float32)
RS = []
for PASS in (0, 1):
  for u0 in (0.25, 0.75):
      x0 = int((u0 - 0.25) * W * Z); half = big[:, x0:x0 + W * Z // 2]; g = cv2.GaussianBlur(cv2.cvtColor(half.astype(np.uint8), cv2.COLOR_BGR2GRAY), (0, 0), 3)
      cs = cv2.HoughCircles(g, cv2.HOUGH_GRADIENT, dp=2, minDist=400, param1=80, param2=30, minRadius=int(0.10 * W * Z / 2), maxRadius=int(0.20 * W * Z / 2))
      cx, cy, R = [float(v) for v in cs[0][0]] if cs is not None else (W * Z / 4, H * Z / 2, 0.135 * W * Z / 2)
      # refine R on the lower half: where the luminance crosses half-way from iris to sclera
      ang = np.radians(np.arange(20, 161, 4)); rs = np.arange(0.5 * R, 1.5 * R, 0.5); prof = np.array([[g[int(np.clip(cy + r * np.sin(a), 0, g.shape[0] - 1)), int(np.clip(cx + r * np.cos(a), 0, g.shape[1] - 1))] for r in rs] for a in ang]).astype(np.float32)
      pm = np.median(prof, 0); lo, hi = pm[:len(pm) // 4].mean(), pm.max(); R = float(rs[np.argmax(pm > 0.5 * (lo + hi))])
      if PASS == 0: RS.append(R); continue
      pass
      X = xx[:, x0:x0 + W * Z // 2] - x0 - cx; Y = yy[:, x0:x0 + W * Z // 2] - cy; rr = np.sqrt(X * X + Y * Y)
      # radial colour profile from the lower half (angles 20..160 deg below the centre), highlight pixels excluded
      rb = np.arange(0, int(R * 1.25)); col = np.zeros((len(rb), 3), np.float32)
      for i, r in enumerate(rb):
          pts = np.array([half[int(np.clip(cy + r * np.sin(a), 0, half.shape[0] - 1)), int(np.clip(cx + r * np.cos(a), 0, half.shape[1] - 1))] for a in ang]); lum = pts.sum(1); col[i] = np.median(pts[lum <= np.percentile(lum, 70)], 0)
      col = cv2.GaussianBlur(col[None], (0, 0), 1.5)[0]; iris = col[np.clip(rr, 0, len(rb) - 1).astype(int)]
      scl_front = np.array([236, 234, 238], np.float32); scl_far = np.array([188, 196, 224], np.float32); t = np.clip((rr - 1.6 * R) / (2.2 * R), 0, 1)[..., None]; sclera = scl_front * (1 - t) + scl_far * t
      # r18 finding: the eyeball pokes through the lids at the outer corner and under the lash band, and the fitted texture hides that (skin colour / lid shadow on the
      # eyeball). A fully clean authored eyeball (tried) shows white outside the opening. So the fitted texture stays, and only the dark lash texels BESIDE the iris
      # (the wedge that slides into the opening when the gaze turns in 3/4 views) are replaced by sclera.
      lum = half.sum(-1) / 3; side = ((lum < 125) & (rr > 1.03 * R) & (rr < 2.3 * R) & (np.abs(Y) < 0.80 * R)).astype(np.float32); side = cv2.GaussianBlur(cv2.dilate(side, np.ones((9, 9), np.uint8)), (0, 0), 3)[..., None] * np.clip((rr - 1.0 * R) / 4.0, 0, 1)[..., None]
      eye = half * (1 - side) + sclera * side
      n = 1
      out[:, x0:x0 + W * Z // 2] = eye; print('EYETEX', TAG, 'u0', u0, 'iris centre %.0f,%.0f R %.1f px at %dx' % (cx, cy, R, Z), 'highlights', n - 1, flush=True)
cv2.imwrite(f'{W15}/build/{TAG}_etex_final.png', out.clip(0, 255).astype(np.uint8)); cv2.imwrite(f'{W15}/log/eyetex_{TAG}.jpg', np.vstack([cv2.resize(src, (1024, 512)), cv2.resize(out.clip(0, 255).astype(np.uint8), (1024, 512))]))
