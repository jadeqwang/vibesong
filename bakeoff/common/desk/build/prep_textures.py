"""Prepare all 2D textures for the desk set (Eraser, tape stage, books). $0: procedural + Codex gpt-image raws.

Run: .venv/bin/python -I bakeoff/common/desk/build/prep_textures.py
Inputs : bakeoff/common/desk/out/tex_raw/{face_sleepy,face_awake,grime_ghost,grime_ghost_b}.png  (Codex gpt-image, $0)
         bakeoff/common/desk/_dl/rough_linen/*.jpg (Poly Haven CC0)
Outputs: bakeoff/common/desk/tex/*.png  (tracked sources; the glbs embed copies)
"""
import os
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from scipy import ndimage

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
RAW = os.path.join(ROOT, "out", "tex_raw")
DL = os.path.join(ROOT, "_dl")
OUT = os.path.join(ROOT, "tex")
os.makedirs(OUT, exist_ok=True)
rng = np.random.default_rng(2011)


def save(a, name):
    a = np.clip(a, 0, 255).astype(np.uint8)
    Image.fromarray(a).save(os.path.join(OUT, name), optimize=True)
    print("wrote", name, a.shape)


def blur(a, s, wrap=True):
    return ndimage.gaussian_filter(a, s, mode="wrap" if wrap else "reflect")


def noise(h, w, s, wrap=True):
    n = blur(rng.standard_normal((h, w)), s, wrap)
    return (n - n.mean()) / (n.std() + 1e-9)


def height_to_normal(hgt, strength):
    gy, gx = np.gradient(hgt)
    nx, ny, nz = -gx * strength, gy * strength, np.ones_like(hgt)  # OpenGL (+Y up) convention
    l = np.sqrt(nx * nx + ny * ny + nz * nz)
    return np.stack([(nx / l * 0.5 + 0.5), (ny / l * 0.5 + 0.5), (nz / l * 0.5 + 0.5)], -1) * 255


def unmultiply_white(img, gain=1.0):
    """Key a drawing off pure white: alpha from darkness/colourfulness, colour un-premultiplied."""
    c = img[..., :3].astype(np.float32) / 255.0
    a = np.clip((1.0 - c.min(-1)) * gain, 0, 1)
    a = np.where(a < 0.035, 0, a)
    safe = np.maximum(a, 1e-3)[..., None]
    col = np.clip((c - (1 - a[..., None])) / safe, 0, 1)
    return col, a


# ---------------------------------------------------------------- Eraser face decals
def face(name_in, name_out, seeds):
    img = np.array(Image.open(os.path.join(RAW, name_in)).convert("RGB"))
    col, a = unmultiply_white(img, gain=1.25)
    # fill the eye whites opaque paper-white so the eyes read on pink / grey rubber
    dark = a > 0.25
    closed = ndimage.binary_closing(dark, iterations=6)
    lab, n = ndimage.label(~closed)
    fill = np.zeros_like(dark)
    for (x, y) in seeds:
        l = lab[y, x]
        if l and (lab == l).sum() < 0.08 * lab.size:
            fill |= lab == l
    fill = ndimage.binary_dilation(fill, iterations=3) & ~dark
    fa = blur(fill.astype(np.float32), 1.2, False) * 0.92
    white = np.array([0.97, 0.95, 0.92])
    out_a = a + fa * (1 - a)
    out_c = (col * a[..., None] + white * (fa * (1 - a))[..., None]) / np.maximum(out_a, 1e-3)[..., None]
    rgba = np.dstack([out_c * 255, out_a * 255])
    save(rgba, name_out)


face("face_sleepy.png", "eraser_face_sleepy.png", [(260, 600), (760, 600), (180, 560), (850, 560)])
face("face_awake.png", "eraser_face_awake.png", [(230, 560), (780, 560), (200, 470), (820, 470)])

# ---------------------------------------------------------------- Eraser grime overlay (wrap-around atlas)
def load_grime(n):
    p = os.path.join(RAW, n)
    if not os.path.exists(p):
        return None
    g = np.array(Image.open(p).convert("L").resize((1536, 1024), Image.LANCZOS)).astype(np.float32) / 255.0
    return g


ga = load_grime("grime_ghost.png")
gb = load_grime("grime_ghost_b.png")
if ga is not None:
    # paint out the two little pixel runners (too close to a famous game mascot); copy smear patches over them
    for (x0, y0, x1, y1), (sx, sy) in [((318, 86, 378, 146), (380, 30)), ((745, 645, 805, 705), (690, 560))]:
        patch = ga[sy:sy + (y1 - y0), sx:sx + (x1 - x0)].copy()
        m = np.ones_like(patch)
        m = blur(np.pad(m, 6) * 0 + np.pad(m, 6), 3, False)[6:-6, 6:-6]
        ga[y0:y1, x0:x1] = ga[y0:y1, x0:x1] * (1 - m) + patch * m
if gb is None:
    gb = np.roll(np.flipud(ga), 700, axis=1) if ga is not None else None
if ga is None:  # procedural fallback: smears only
    ga = 0.75 + 0.2 * noise(1024, 1536, 3)
    gb = 0.75 + 0.2 * noise(1024, 1536, 3)
band = 192
t = np.linspace(0, 1, band)[None, :]
def xf(l, r):
    return l * (1 - t) + r * t
# crossfade overlaps A->B and B->A so the wrap-around atlas has no hard seam
atlas = np.concatenate([ga[:, band:-band], xf(ga[:, -band:], gb[:, :band]), gb[:, band:-band], xf(gb[:, -band:], ga[:, :band])], axis=1)
atlas = np.array(Image.fromarray((np.clip(atlas, 0, 1) * 255).astype(np.uint8)).resize((3072, 1024), Image.LANCZOS)).astype(np.float32) / 255.0
d = 1.0 - atlas  # graphite darkness 0..1
d = d / max(d.max(), 1e-3)
h, w = d.shape
v = np.linspace(1, 0, h)[:, None]  # v=0 at bottom row (bottom of the block)
# working edge: blacker toward the bottom; plus big low-frequency streaks in the rubbing direction
streak = blur(rng.standard_normal((h // 4, w // 4)), (2, 18))
streak = np.array(Image.fromarray(((streak - streak.min()) / np.ptp(streak) * 255).astype(np.uint8)).rotate(-33, resample=Image.BILINEAR).resize((w, h))) / 255.0
alpha = 0.82 + 0.16 * d + 0.10 * (streak - 0.5) + 0.25 * np.clip(0.18 - v, 0, 1) / 0.18
alpha = np.clip(alpha, 0, 0.97)
grey = 0.60 - 0.40 * d - 0.05 * (streak - 0.5) - 0.12 * np.clip(0.15 - v, 0, 1) / 0.15
rgb = np.repeat(np.clip(grey, 0.05, 0.7)[..., None], 3, -1) * np.array([1.0, 0.99, 1.02])
save(np.dstack([rgb * 255, alpha * 255]), "eraser_grime.png")

# ---------------------------------------------------------------- rubber (pink vinyl, pores, freckles), tileable
N = 1024
mott = noise(N, N, 40) * 0.5 + noise(N, N, 8) * 0.25
pores = (rng.random((N, N)) < 0.0035).astype(np.float32)
pores = blur(pores, 0.9) * 12
specks = blur((rng.random((N, N)) < 0.0007).astype(np.float32), 1.2) * 10
base = np.array([236, 150, 160], np.float32)
alb = base[None, None, :] * (1 + 0.035 * mott[..., None]) - pores[..., None] * np.array([60, 55, 55]) - specks[..., None] * np.array([90, 90, 85])
save(alb, "eraser_rubber_albedo.png")
hgt = -pores * 0.6 + noise(N, N, 1.5) * 0.08 + mott * 0.05
save(height_to_normal(hgt, 3.0), "eraser_rubber_normal.png")

# ---------------------------------------------------------------- sleeve paper (u around, v up), band + pencil star
SW, SH = 4096, 1024
paper = 0.5 * noise(SH, SW, 1.2) + 0.6 * noise(SH, SW, 6) + 0.8 * noise(SH, SW, 60)
fib = blur(rng.standard_normal((SH, SW)), (0.6, 6))
cream = np.array([233, 221, 193], np.float32)
img = cream[None, None, :] * (1 + 0.018 * paper[..., None] + 0.012 * fib[..., None])
# age smudges (light, mostly lower)
sm = np.clip(noise(SH, SW, 45), 0, None) * np.linspace(0.3, 1.0, SH)[:, None]
img *= (1 - 0.025 * sm[..., None])
# fibrous light top edge (torn)
yy = np.arange(SH)[:, None]
img += (np.clip(1 - yy / 18.0, 0, 1) * 18)[..., None]
# blue band: plain, printed, slightly worn
by0, by1 = int(SH * 0.13), int(SH * 0.205)  # rows from top
blue = np.array([38, 82, 178], np.float32)
wear = np.clip(0.95 + 0.05 * noise(SH, SW, 14), 0, 1)
bandm = np.zeros((SH, SW), np.float32)
bandm[by0:by1] = 1
bandm = blur(bandm, 0.8, False) * wear
img = img * (1 - bandm[..., None]) + (blue[None, None, :] * (1 + 0.015 * paper[..., None])) * bandm[..., None]
pil = Image.fromarray(np.clip(img, 0, 255).astype(np.uint8))
# pencil star on the front (front centre is u = 0.5), below the band
dr = ImageDraw.Draw(pil, "RGBA")
cx, cy, R = SW * 0.5, SH * 0.47, 135
pts = []
for i in range(11):
    ang = -np.pi / 2 + i * np.pi / 5
    rr = R if i % 2 == 0 else R * 0.42
    pts.append((cx + rr * np.cos(ang), cy + rr * np.sin(ang)))
for k in range(7):  # several light passes = graphite line with pressure variation
    j = [(x + rng.normal(0, 1.6), y + rng.normal(0, 1.6)) for x, y in pts]
    dr.line(j, fill=(55, 55, 60, 60 + k * 10), width=5, joint="curve")
pil = pil.filter(ImageFilter.GaussianBlur(0.6))
save(np.array(pil), "eraser_sleeve.png")
sh = noise(SH, SW, 1.2) * 0.4 + fib * 0.6
save(height_to_normal(sh, 1.5), "eraser_sleeve_normal.png")

# ---------------------------------------------------------------- books: linen greyscale (tinted by material factor), page lines
lin = os.path.join(DL, "rough_linen", "rough_linen_diff_2k.jpg")
L = np.array(Image.open(lin).convert("L").resize((1024, 1024), Image.LANCZOS)).astype(np.float32)
L = (L - L.mean()) / (L.std() + 1e-6)
grey = 200 + 22 * L + 10 * noise(1024, 1024, 50)
save(np.repeat(grey[..., None], 3, -1), "book_cloth_grey.png")
# page block: rows (v) = pages across the thickness, u along the edge
PW = 1024
rows = rng.normal(0, 1, PW)
pg = np.zeros((PW, PW), np.float32)
period = 8.7
y = np.arange(PW)
lines = np.cos(2 * np.pi * y / period + np.cumsum(rng.normal(0, 0.05, PW)))
pg += (lines[:, None] * 0.5 + 0.5) * 18 + blur(rows[:, None].repeat(PW, 1), (0.5, 0)) * 6
pg += noise(PW, PW, (0.4, 60)) * 4 + noise(PW, PW, 70) * 6
pagecol = np.array([236, 228, 206], np.float32)[None, None, :] - pg[..., None] * np.array([1.0, 1.05, 1.2])
save(pagecol, "book_pages.png")
save(height_to_normal(-pg / 18.0, 2.0), "book_pages_normal.png")

# ---------------------------------------------------------------- tape stage
# crepe side: masking-tape cream, crepe wrinkles running across the tape width (vertical in v), tile u=2 m, v=1.5 m
TW, TH = 1024, 768
cre = blur(rng.standard_normal((TH, TW)), (14, 0.7)) * 1.0 + blur(rng.standard_normal((TH, TW)), (40, 2.5)) * 0.5
tape_c = np.array([232, 214, 168], np.float32)
side = tape_c[None, None, :] * (1 + 0.03 * cre[..., None] + 0.006 * noise(TH, TW, 60)[..., None])
save(side, "tape_side.png")
save(height_to_normal(cre, 2.5), "tape_side_normal.png")
# top face of the winding: concentric layer lines (rows of v = radius), u = angle (tiles)
TT = 1024
yv = np.arange(TT)
lay = np.cos(2 * np.pi * yv / 7.5 + np.cumsum(rng.normal(0, 0.12, TT)))
lay2 = (rng.random(TT) < 0.05) * 1.0
top = np.array([226, 207, 160], np.float32)[None, None, :] * (1 - 0.06 * (lay[:, None, None] * 0.5 + 0.5) - 0.08 * blur(lay2, 0.6, True)[:, None, None]) * (1 + 0.025 * noise(TT, TT, (1, 80))[..., None])
save(top, "tape_top.png")
save(height_to_normal(-(lay[:, None].repeat(TT, 1) * 0.5 + 0.5) * 0.6, 2.0), "tape_top_normal.png")
# cardboard core: top edge plies (rows) + brown sides
cb = np.array([150, 108, 66], np.float32)
ply = np.cos(2 * np.pi * yv / 40.0) * 0.5 + 0.5
core = cb[None, None, :] * (1 - 0.12 * ply[:, None, None] + 0.05 * noise(TT, TT, 3)[..., None] + 0.06 * noise(TT, TT, 40)[..., None])
save(core, "tape_core.png")
# stage deck: paper-white boards, plank lines along u, 8 planks per tile
deck = np.full((TT, TT), 238.0) + 4 * noise(TT, TT, (2, 60)) + 3 * noise(TT, TT, 20)
pl = TT // 8
for i in range(8):
    deck[i * pl:(i + 1) * pl] += rng.normal(0, 3)
    deck[i * pl:i * pl + 3] -= 55
deck_rgb = np.dstack([deck, deck - 3, deck - 10])
save(deck_rgb, "tape_deck.png")

# ---------------------------------------------------------------- book cloth atlases with titles and edge wear
# Layout (u across, v up = book height): [front cover | back cover | spine | plain edges]; book 2.55 x 14.45 x 20.4 m
from PIL import ImageFont
BT, BW, BH = 2.55, 14.45, 20.4
PPM = 128
AW, AH = 4096, int(BH * PPM)
FW, SWP = int(BW * PPM), int(BT * PPM)
lin_full = np.array(Image.open(lin).convert("L")).astype(np.float32)
lin_full = (lin_full - lin_full.mean()) / (lin_full.std() + 1e-6)
tile_px = int(2.5 * PPM)  # linen tile = 2.5 m at book scale
lin_t = np.array(Image.fromarray(((lin_full * 40 + 128).clip(0, 255)).astype(np.uint8)).resize((tile_px, tile_px), Image.LANCZOS)).astype(np.float32)
lin_t = (lin_t - 128) / 40
reps = (AH // tile_px + 2, AW // tile_px + 2)
weave = np.tile(lin_t, reps)[:AH, :AW]
FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"


def region_dist(w, h):
    yy, xx = np.mgrid[0:h, 0:w]
    dx = np.minimum(xx, w - 1 - xx) / PPM
    dy = np.minimum(yy, h - 1 - yy) / PPM
    return dx, dy


def book_atlas(name, cloth, ink, title, sun_fade):
    col = np.zeros((AH, AW, 3), np.float32)
    col[:] = np.array(cloth, np.float32)
    col *= (1 + 0.07 * weave[..., None] + 0.018 * noise(AH, AW, 140)[..., None])
    wearmask = np.zeros((AH, AW), np.float32)
    for (x0, w) in ((0, FW), (FW, FW), (2 * FW, SWP)):
        dx, dy = region_dist(w, AH)
        edge = np.exp(-np.minimum(dx, dy) / 0.10)
        corner = np.exp(-(dx + dy) / 0.45)
        wearmask[:, x0:x0 + w] = np.clip(0.55 * edge + 0.9 * corner, 0, 1)
    wearmask[:, 2 * FW + SWP:] = 0.5
    wn = np.clip(noise(AH, AW, 4) * 0.5 + 0.5, 0, 1)
    wearmask = np.clip(wearmask * (0.5 + wn), 0, 1)
    worn = np.array([196, 182, 160], np.float32)  # frayed threads / board showing
    col = col * (1 - 0.75 * wearmask[..., None]) + worn * 0.75 * wearmask[..., None]
    # sun-faded spine
    col[:, 2 * FW:2 * FW + SWP] = col[:, 2 * FW:2 * FW + SWP] * (1 - sun_fade) + np.array([205, 190, 170]) * sun_fade
    img = Image.fromarray(np.clip(col, 0, 255).astype(np.uint8))
    dr = ImageDraw.Draw(img)
    # front cover title, upper third, plain serif caps, wide tracking
    f = ImageFont.truetype(FONT, int(1.55 * PPM))
    tw = dr.textlength(" ".join(title), font=f)
    dr.text((FW / 2 - tw / 2, AH * 0.25), " ".join(title), font=f, fill=ink)
    # thin rules above and below
    for yy in (AH * 0.25 - 0.45 * PPM, AH * 0.25 + 2.2 * PPM):
        dr.rectangle([FW * 0.22, yy, FW * 0.78, yy + 0.09 * PPM], fill=ink)
    # spine: reads top to bottom (letters' up toward the front cover = +u)
    fs = ImageFont.truetype(FONT, int(1.25 * PPM))
    txt = "  ".join(title) if False else " ".join(title)
    tws = int(dr.textlength(txt, font=fs)) + 20
    strip = Image.new("RGBA", (tws, int(1.6 * PPM)), (0, 0, 0, 0))
    ImageDraw.Draw(strip).text((10, 0), txt, font=fs, fill=(*ink, 255))
    strip = strip.rotate(-90, expand=True)
    sx = 2 * FW + SWP // 2 - strip.width // 2
    img.paste(strip, (sx, int(AH * 0.12)), strip)
    for yy in (AH * 0.07, AH * 0.09, AH * 0.90, AH * 0.92):
        dr.rectangle([2 * FW + 0.25 * PPM, yy, 2 * FW + SWP - 0.25 * PPM, yy + 0.08 * PPM], fill=ink)
    # ink wears too (where cloth is worn the ink is lost)
    a = np.array(img).astype(np.float32)
    base = np.clip(col, 0, 255)
    inkd = np.abs(a - base).sum(-1) > 1
    keep = np.clip(1 - 0.8 * wearmask - 0.25 * np.clip(noise(AH, AW, 1.5), 0, 1), 0, 1)
    a[inkd] = a[inkd] * keep[inkd][:, None] + base[inkd] * (1 - keep[inkd][:, None])
    save(a, name)


book_atlas("book_syntax_cloth.png", (150, 52, 46), (214, 182, 112), "SYNTAX", 0.18)
book_atlas("book_manual_cloth.png", (34, 47, 82), (226, 214, 184), "MANUAL", 0.12)
lnrm = np.array(Image.fromarray(((weave - weave.min()) / np.ptp(weave) * 255).astype(np.uint8))).astype(np.float32) / 255
save(height_to_normal(blur(lnrm, 0.7, False), 2.0), "book_cloth_normal.png")

print("done")
