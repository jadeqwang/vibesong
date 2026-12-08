"""Hair strand map from the Hunyuan texture: luminance high-pass (strand streaks), 0.5-centred, 2048 px -> out/hair_streak.png.
Used as film_hair's albedo_tex (streak_tex_amount in the look), sampled with the Hunyuan UVs."""
import cv2, numpy as np, sys
t = cv2.imread(sys.argv[1]); L = cv2.cvtColor(t, cv2.COLOR_BGR2GRAY).astype(np.float32)
L = cv2.resize(L, (2048, 2048), interpolation=cv2.INTER_AREA)
hp = L - cv2.GaussianBlur(L, (0, 0), 12)
s = np.clip(0.5 + hp / (4 * (np.std(hp) + 1e-6)), 0, 1)
cv2.imwrite('out/hair_streak.png', (s * 255).astype(np.uint8)); print('std', float(np.std(hp)))
