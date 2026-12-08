# (copied from Max xmc_sk_tex.py; cream= param added for Jade)
# Sneaker texture (White Sneakers by Trinh Nguyen, CC-BY-4.0): 8k scan atlas -> 2048, red heel stripe / leopard side
# panel / brand marks painted out (saturated or dark pixels inpainted), then toned to the drawing's cream keeping the
# scan's light-dark detail (laces, toe cap stitching, sole ribs). usage: xmc_sk_tex.py IN.jpeg OUT.png [N=2048 sat=55 dark=0.62]
import sys, numpy as np, cv2
IN, OUT = sys.argv[1:3]; KW = dict(a.split('=', 1) for a in sys.argv[3:])
N = int(KW.get('N', 2048)); SAT = float(KW.get('sat', 40)); DK = float(KW.get('dark', 0.62))
im = cv2.resize(cv2.imread(IN), (N, N), interpolation=cv2.INTER_AREA)
hsv = cv2.cvtColor(im, cv2.COLOR_BGR2HSV); V = hsv[..., 2].astype(float); S = hsv[..., 1].astype(float)
isl = V > 18                                                    # atlas islands (background is black)
med = np.median(V[isl])
mark = isl & ((S > SAT) | (V < DK * med))                       # red stripe, leopard spots, dark prints
mark = cv2.dilate(mark.astype(np.uint8), np.ones((5, 5), np.uint8)) > 0
clean = cv2.inpaint(im, mark.astype(np.uint8) * 255, 9, cv2.INPAINT_TELEA)
# a second pass on what still reads saturated (inpaint can bleed red from the stripe borders)
hsv2 = cv2.cvtColor(clean, cv2.COLOR_BGR2HSV); m2 = isl & (hsv2[..., 1] > SAT)
m2 = cv2.dilate(m2.astype(np.uint8), np.ones((7, 7), np.uint8)) > 0
clean = cv2.inpaint(clean, m2.astype(np.uint8) * 255, 15, cv2.INPAINT_TELEA)
L = cv2.cvtColor(clean, cv2.COLOR_BGR2GRAY).astype(float); L = cv2.GaussianBlur(L, (0, 0), 0.7)
lm = np.median(L[isl])
if int(KW.get('clean', 0)):   # xmc85 (coordinator: blotchy/dirty): soft low-frequency shading only + crisp dark lines (lace outlines, toe-cap seam, stitching)
    lo = cv2.GaussianBlur(L, (0, 0), float(KW.get('lo_sig', 24)))
    base = np.clip(lo / lm, 0.88, 1.06) ** float(KW.get('lo_gam', 0.35))
    hp = L - cv2.GaussianBlur(L, (0, 0), float(KW.get('hp_sig', 5)))
    lines = np.clip(hp, -float(KW.get('hp_clip', 45)), 0) / lm * float(KW.get('hp_k', 0.9))
    lines = cv2.GaussianBlur(lines, (0, 0), 0.6)
    mid = (cv2.GaussianBlur(L, (0, 0), 1.2) - cv2.GaussianBlur(L, (0, 0), float(KW.get('mid_sig', 12)))) / lm * float(KW.get('mid_k', 0.7))
    detail = np.clip(base + mid + lines, 0.62, 1.08)
else:
    detail = np.clip((L / lm), float(KW.get('floor', 0.72)), 1.2) ** 0.85
cream = np.array([float(c) for c in KW.get('cream', '188,199,214').split(',')])   # BGR (Max: cream 214,199,188; Jade: drawing white)
out = np.clip(cream[None, None] * detail[..., None], 0, 255).astype(np.uint8)
out[~isl] = cream.astype(np.uint8)                              # gutters -> cream (no black seams under mip)
cv2.imwrite(OUT, out); print('SK_TEX', dict(N=N, marked_frac=round(float(mark[isl].mean()), 4), second=round(float(m2[isl].mean()), 4), med=round(float(med), 1)))
