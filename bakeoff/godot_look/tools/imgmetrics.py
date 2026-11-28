# image metrics for the look test: SSIM (luma, gaussian 11/1.5), mean CIEDE2000 (and p95), colour-histogram similarity
# (3D RGB histogram 16^3, intersection + Bhattacharyya), mean L*/a*/b* offsets. numpy + scipy only.
import numpy as np
from scipy.ndimage import gaussian_filter
def load(p):
    from PIL import Image
    return np.asarray(Image.open(p).convert('RGB'), dtype=np.float64) / 255.0
def srgb2lab(rgb):
    c = np.where(rgb <= 0.04045, rgb / 12.92, ((rgb + 0.055) / 1.055) ** 2.4)
    M = np.array([[0.4124564, 0.3575761, 0.1804375], [0.2126729, 0.7151522, 0.0721750], [0.0193339, 0.1191920, 0.9503041]])
    xyz = c @ M.T / np.array([0.95047, 1.0, 1.08883])
    f = np.where(xyz > 216 / 24389, np.cbrt(xyz), (24389 / 27 * xyz + 16) / 116)
    return np.stack([116 * f[..., 1] - 16, 500 * (f[..., 0] - f[..., 1]), 200 * (f[..., 1] - f[..., 2])], -1)
def de2000(L1, L2):
    l1, a1, b1 = L1[..., 0], L1[..., 1], L1[..., 2]; l2, a2, b2 = L2[..., 0], L2[..., 1], L2[..., 2]
    C1 = np.hypot(a1, b1); C2 = np.hypot(a2, b2); Cb = (C1 + C2) / 2; G = 0.5 * (1 - np.sqrt(Cb ** 7 / (Cb ** 7 + 25 ** 7)))
    a1p = (1 + G) * a1; a2p = (1 + G) * a2; C1p = np.hypot(a1p, b1); C2p = np.hypot(a2p, b2)
    h1p = np.degrees(np.arctan2(b1, a1p)) % 360; h2p = np.degrees(np.arctan2(b2, a2p)) % 360
    dLp = l2 - l1; dCp = C2p - C1p; dh = h2p - h1p; dh = np.where(np.abs(dh) > 180, dh - 360 * np.sign(dh), dh); dh = np.where(C1p * C2p == 0, 0, dh)
    dHp = 2 * np.sqrt(C1p * C2p) * np.sin(np.radians(dh / 2)); Lbp = (l1 + l2) / 2; Cbp = (C1p + C2p) / 2
    hs = h1p + h2p; hbp = np.where(np.abs(h1p - h2p) > 180, (hs + 360) / 2, hs / 2); hbp = np.where(C1p * C2p == 0, hs, hbp)
    T = 1 - 0.17 * np.cos(np.radians(hbp - 30)) + 0.24 * np.cos(np.radians(2 * hbp)) + 0.32 * np.cos(np.radians(3 * hbp + 6)) - 0.20 * np.cos(np.radians(4 * hbp - 63))
    dth = 30 * np.exp(-((hbp - 275) / 25) ** 2); Rc = 2 * np.sqrt(Cbp ** 7 / (Cbp ** 7 + 25 ** 7))
    Sl = 1 + 0.015 * (Lbp - 50) ** 2 / np.sqrt(20 + (Lbp - 50) ** 2); Sc = 1 + 0.045 * Cbp; Sh = 1 + 0.015 * Cbp * T; Rt = -np.sin(np.radians(2 * dth)) * Rc
    return np.sqrt((dLp / Sl) ** 2 + (dCp / Sc) ** 2 + (dHp / Sh) ** 2 + Rt * (dCp / Sc) * (dHp / Sh))
def ssim(x, y):
    x = x @ [0.299, 0.587, 0.114]; y = y @ [0.299, 0.587, 0.114]; C1 = 0.01 ** 2; C2 = 0.03 ** 2; g = lambda z: gaussian_filter(z, 1.5, truncate=3.5)
    mx, my = g(x), g(y); sx = g(x * x) - mx * mx; sy = g(y * y) - my * my; sxy = g(x * y) - mx * my
    return float(np.mean(((2 * mx * my + C1) * (2 * sxy + C2)) / ((mx * mx + my * my + C1) * (sx + sy + C2))))
def hist(a, n=16):
    q = np.clip((a * n).astype(int), 0, n - 1); h = np.bincount(((q[..., 0] * n + q[..., 1]) * n + q[..., 2]).ravel(), minlength=n ** 3).astype(float); return h / h.sum()
def metrics(A, B, blur=0.0):
    """A, B float RGB [0,1] arrays. blur: optional gaussian sigma (px) before ΔE (tolerates sub-pixel misregistration)"""
    if blur: A2 = np.stack([gaussian_filter(A[..., c], blur) for c in range(3)], -1); B2 = np.stack([gaussian_filter(B[..., c], blur) for c in range(3)], -1)
    else: A2, B2 = A, B
    La, Lb = srgb2lab(A2), srgb2lab(B2); d = de2000(La, Lb)
    ha, hb = hist(A), hist(B)
    return {'ssim': ssim(A, B), 'dE': float(d.mean()), 'dE_p95': float(np.percentile(d, 95)), 'hist_int': float(np.minimum(ha, hb).sum()),
            'hist_bc': float(np.sqrt(ha * hb).sum()), 'dL': float((Lb[..., 0] - La[..., 0]).mean()), 'da': float((Lb[..., 1] - La[..., 1]).mean()), 'db': float((Lb[..., 2] - La[..., 2]).mean()),
            'L_A': float(La[..., 0].mean()), 'L_B': float(Lb[..., 0].mean()), 'Lstd_A': float(La[..., 0].std()), 'Lstd_B': float(Lb[..., 0].std())}
def demap(A, B, blur=1.0):
    A2 = np.stack([gaussian_filter(A[..., c], blur) for c in range(3)], -1); B2 = np.stack([gaussian_filter(B[..., c], blur) for c in range(3)], -1)
    return de2000(srgb2lab(A2), srgb2lab(B2))
