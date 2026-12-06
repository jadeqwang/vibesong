#!/usr/bin/env python3
"""Find scale+shift mapping a generated take onto the r2 padded frame, using edges below the eye line
(face, neck, jacket: the parts that must not change). usage: align.py PAD TAKE [OUT]  -> prints s dx dy score"""
import sys, numpy as np
from PIL import Image, ImageFilter
def edges(im):
    g = np.asarray(im.convert("L").filter(ImageFilter.GaussianBlur(2)), np.float32)
    gx = np.zeros_like(g); gy = np.zeros_like(g)
    gx[:, 1:-1] = g[:, 2:] - g[:, :-2]; gy[1:-1] = g[2:] - g[:-2]
    return np.hypot(gx, gy)
pad, take = Image.open(sys.argv[1]).convert("RGB"), Image.open(sys.argv[2]).convert("RGB")
W, H = pad.size; k = 4  # work at 1/4 res
P = edges(pad.resize((W // k, H // k), Image.LANCZOS))
y0 = int(sys.argv[4]) // k if len(sys.argv) > 4 else (H - 1024 + 404) // k  # template: from eye line down
T = P[y0:, :]; T = T - T.mean()
best = None
for s in np.arange(0.80, 1.30, 0.01):
    w, h = int(round(take.size[0] * s / k)), int(round(take.size[1] * s / k))
    Q = edges(take.resize((w, h), Image.LANCZOS))
    C = np.zeros((max(h, H // k) * 2, max(w, W // k) * 2), np.float32)
    A = np.zeros_like(C); A[:Q.shape[0], :Q.shape[1]] = Q - Q.mean()
    B = np.zeros_like(C); B[:T.shape[0], :T.shape[1]] = T
    r = np.fft.irfft2(np.fft.rfft2(A) * np.conj(np.fft.rfft2(B)), C.shape)
    # r[u,v]: template placed at (u,v) inside scaled take; normalise by local energy roughly
    i = np.unravel_index(np.argmax(r), r.shape); sc = r[i] / (np.linalg.norm(T) * np.linalg.norm(A) + 1e-6) * 1e3
    u, v = [x if x < C.shape[j] // 2 else x - C.shape[j] for j, x in enumerate(i)]
    if best is None or sc > best[0]: best = (sc, s, u, v)
sc, s, u, v = best
# template row y0 of pad corresponds to row u (at 1/4 res) of scaled take: pad(x,y) = scaled_take(x + v*k, y - y0*k + u*k)
dx, dy = -v * k, (y0 - u) * k
print(f"{s:.2f} {dx} {dy} {sc:.3f}")
if len(sys.argv) > 3 and sys.argv[3] != "-":
    t = take.resize((round(take.size[0] * s), round(take.size[1] * s)), Image.LANCZOS)
    bg = tuple(int(c) for c in np.median(np.asarray(pad)[:20].reshape(-1, 3), 0))
    out = Image.new("RGB", (W, H), bg); out.paste(t, (dx, dy)); out.save(sys.argv[3])
