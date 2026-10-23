"""v4.8 v48_open (brief A6): the 2011 pages get older, the desks get their erasers.
Inputs: media/act5/tex/{page01.jpg, arm01.png, hole01.png, spread_full_spreadR_v47.jpg, hole46.png, page11.jpg} (untouched) and the
nano-banana-pro crop edits in media/act5/_work/v48/c_*_nbp.* (made by media/act5/_work/v48/nbp_a6.py).
Outputs (new names; the v4.7 files stay): page01_v48{,_half}.jpg, arm01_v48.png, hole01_v48.png, spread_{full,half}_spreadR_v48.jpg,
hole46_v48.png, page11_v48{,_half}.jpg.
- desk erasers: only a small feathered box around each new eraser is pasted back (NBP redraws lines everywhere else)
- the crossed-out lyric line: darken-only (graphite strokes only, the paper keeps its own pixels)
- aging (2011 pages only): warm yellowing + slightly darker, foxed edges + low-frequency blotches + one coffee ring; one position-dependent
  function over the 1920x1080 page (and the spread's left page), applied identically to the strum-puppet cut-outs at their offsets
Run: OSPY tools/cutscenes/pb_open48_pages.py"""
import cv2, numpy as np
T = "media/act5/tex/"; W = "media/act5/_work/v48/"

def nbp(name, ext, size, v=1):   # v2 = the larger, clearer erasers (coordinator: readable at 540p), media/act5/_work/v48/nbp_a6b.py
    return cv2.resize(cv2.imread(W + name + ("_nbp." if v == 1 else "_nbp2.") + ext), size, interpolation=cv2.INTER_AREA).astype(np.float32)

def box_mask(h, w, box, feather):
    m = np.zeros((h, w), np.float32); x0, y0, x1, y1 = box; m[y0:y1, x0:x1] = 1
    return cv2.GaussianBlur(m, (0, 0), feather)[..., None]

def paste_box(img, ox, oy, edit, box, feather=4, gate=None):
    """gate: only take pixels that really changed (|dL| > gate, dilated), inside the feathered box"""
    h, w = edit.shape[:2]; m = box_mask(h, w, box, feather)
    if gate:
        d = (np.abs(img[oy:oy + h, ox:ox + w].mean(2) - edit.mean(2)) > gate).astype(np.uint8)
        d = cv2.dilate(d, np.ones((9, 9), np.uint8)); m = m * cv2.GaussianBlur(d.astype(np.float32), (0, 0), 3)[..., None]
    reg = img[oy:oy + h, ox:ox + w]; img[oy:oy + h, ox:ox + w] = reg * (1 - m) + edit * m

def paste_darken(img, ox, oy, edit, box):
    h, w = edit.shape[:2]; reg = img[oy:oy + h, ox:ox + w]
    la, lb = reg.mean(2), edit.mean(2); m = np.clip((la - lb - 6) / 22, 0, 1) * box_mask(h, w, box, 3)[..., 0]
    m = cv2.GaussianBlur(m, (0, 0), 0.7)[..., None]; img[oy:oy + h, ox:ox + w] = reg * (1 - m) + edit * m

def noise(h, w, scale, seed):
    r = np.random.default_rng(seed); n = r.random((max(2, h // scale), max(2, w // scale))).astype(np.float32)
    return cv2.GaussianBlur(cv2.resize(n, (w, h), interpolation=cv2.INTER_CUBIC), (0, 0), scale / 3)

def age_field(h, w, seed, ring=None, page_box=None):
    """per-pixel multiplier (h, w, 3) in BGR: warm yellowing, foxed edges, blotches, an optional coffee ring (cx, cy, r)."""
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    x0, y0, x1, y1 = page_box or (0, 0, w, h)
    d = np.minimum.reduce([xx - x0, x1 - xx, yy - y0, y1 - yy]) / (0.18 * min(x1 - x0, y1 - y0))
    edge = 1 - 0.06 * np.clip(1 - d, 0, 1) ** 1.8                      # darker towards the page edges
    blot = 1 - 0.014 * np.clip((noise(h, w, 160, seed) - 0.4) * 2.5, 0, 1)   # very soft foxing
    grain = 1 + 0.012 * (noise(h, w, 6, seed + 1) - 0.5)
    k = (edge * blot * grain)[..., None] * np.array([0.915, 0.975, 1.0], np.float32)   # BGR: less blue, a little less green = warmer / older
    if ring:   # a dried coffee ring: a soft, uneven band, darker on one side, broken in one place, a faint wash inside
        cx, cy, r = ring; rr = np.hypot(xx - cx, (yy - cy) * 1.08); ang = np.arctan2(yy - cy, xx - cx)
        wob = 1 + 0.025 * np.sin(3 * ang + 1.3) + 0.04 * (noise(h, w, 20, seed + 2) - 0.5)
        side = 0.55 + 0.45 * np.cos(ang - 2.4)                     # heavier arc toward the lower left
        gap = 1 - 0.85 * np.exp(-((np.angle(np.exp(1j * (ang + 0.6)))) / 0.35) ** 2)   # one broken spot
        band = np.exp(-((rr - r * wob) / (0.06 * r)) ** 2) * side * gap * (0.7 + 0.3 * noise(h, w, 10, seed + 3))
        inner = np.clip(1 - rr / (r * wob), 0, 1) * (0.5 + 0.5 * noise(h, w, 40, seed + 4))
        stain = np.clip(0.15 * band + 0.025 * inner, 0, 1)[..., None]
        k = k * (1 - stain * np.array([0.8, 0.5, 0.28], np.float32))     # tea-brown (BGR)
    return k

def apply_age(img, k): return np.clip(img * k, 0, 255)

def save(path, img, q=93):
    cv2.imwrite(path, np.clip(img, 0, 255).astype(np.uint8), [cv2.IMWRITE_JPEG_QUALITY, q])

def save_half(path_full, img):
    save(path_full, img); h, w = img.shape[:2]
    save(path_full.replace(".jpg", "_half.jpg") if "page" in path_full else path_full.replace("_full_", "_half_"),
         cv2.resize(img, (w // 2, h // 2), interpolation=cv2.INTER_AREA))

def rgba_age(path_in, path_out, k, ox, oy):
    im = cv2.imread(path_in, cv2.IMREAD_UNCHANGED).astype(np.float32); h, w = im.shape[:2]
    im[..., :3] = np.clip(im[..., :3] * k[oy:oy + h, ox:ox + w], 0, 255); cv2.imwrite(path_out, im.astype(np.uint8))

if __name__ == "__main__":
    import json
    # ---- page #01 (the opening, 1920x1080)
    p = cv2.imread(T + "page01.jpg").astype(np.float32)
    paste_box(p, 1080, 560, nbp("c_p01_desk", "jpg", (600, 400), 2), (75, 230, 172, 276), gate=16)
    paste_darken(p, 80, 90, nbp("c_p01_lyric", "png", (640, 360)), (30, 28, 495, 98))
    k01 = age_field(1080, 1920, 48, ring=(1585, 215, 68), page_box=(0, 0, 1760, 1080))
    save_half(T + "page01_v48.jpg", apply_age(p, k01))
    S = json.load(open(T + "strum01.json"))["arm01"]
    for nm in ("arm01", "hole01"): rgba_age(T + nm + ".png", T + nm + "_v48.png", k01, S["x"], S["y"])
    # ---- the spread (5504x3072): left page only = the 2011 jam
    s = cv2.imread(T + "spread_full_spreadR_v47.jpg").astype(np.float32); H, Wd = s.shape[:2]
    paste_box(s, 1500, 1300, nbp("c_spr_desk", "png", (900, 600), 2), (135, 252, 248, 306), feather=5, gate=16)
    LP = (120, 60, 2745, 2985)
    kl = age_field(H, Wd, 49, ring=(820, 560, 150), page_box=LP)
    lm = box_mask(H, Wd, LP, 30)          # only the left page ages
    ks = kl * lm + (1 - lm)
    save_half(T + "spread_full_spreadR_v48.jpg", apply_age(s, ks))
    # the outro's living Veo layer (spreadF, unaged frames) gets the same grade in its shader from this map (k*255, 1376x768), and the
    # eraser is laid over it as a patch cut from the finished still (spread.js LIVES.v48)
    cv2.imwrite(T + "spread_age_v48.png", np.clip(cv2.resize(ks, (1376, 768), interpolation=cv2.INTER_AREA) * 255, 0, 255).astype(np.uint8))
    aged = apply_age(s, ks); ex0, ey0, ex1, ey1 = 1622, 1540, 1760, 1618
    patch = np.dstack([aged[ey0:ey1, ex0:ex1], (box_mask(ey1 - ey0, ex1 - ex0, (10, 10, ex1 - ex0 - 10, ey1 - ey0 - 10), 4)[..., 0] * 255)])
    cv2.imwrite(T + "spread_eraser_v48.png", patch.astype(np.uint8))
    S46 = json.load(open(T + "strum46.json"))["arm46"]
    rgba_age(T + "hole46.png", T + "hole46_v48.png", ks, S46["x"], S46["y"])
    # ---- page #11 (2026): the pink eraser only, no aging
    q = cv2.imread(T + "page11.jpg").astype(np.float32)
    paste_box(q, 1100, 560, nbp("c_p11_desk", "png", (600, 400), 2), (345, 220, 418, 262), feather=3, gate=12)
    save_half(T + "page11_v48.jpg", q)
    print("ok")
