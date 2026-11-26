"""Family B (procedural part): programming / editor objects drawn in code as pencil-on-black pixel sprites (0 generations).
Run: .venv/bin/python -I tools/sprites/void_objects/programming.py"""
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from common import *

FONTS = os.path.join(ROOT, 'engine/assets/fonts')
F8 = ImageFont.truetype(os.path.join(FONTS, 'fusion-pixel-8px-proportional-zh_hans.ttf'), 8)
F10 = ImageFont.truetype(os.path.join(FONTS, 'fusion-pixel-10px-proportional-zh_hans.ttf'), 10)
F12 = ImageFont.truetype(os.path.join(FONTS, 'fusion-pixel-12px-proportional-zh_hans.ttf'), 12)
PS = ImageFont.truetype(os.path.join(FONTS, 'PressStart2P-Regular.ttf'), 8)
C = [rgb(c) + (255,) for c in G]
PROC = os.path.join(WORK, 'proc'); os.makedirs(PROC, exist_ok=True)
PAP = rgb(PAPER) + (255,)


class Cv:
    def __init__(self, w, h, seed=1):
        self.a = np.zeros((h, w, 4), dtype=np.uint8); self.w, self.h = w, h
        self.r = np.random.default_rng(seed)

    def px(self, x, y, c, w=1, h=1):
        x, y = int(round(x)), int(round(y))
        x0, y0, x1, y1 = max(0, x), max(0, y), min(self.w, x + w), min(self.h, y + h)
        if x1 > x0 and y1 > y0:
            self.a[y0:y1, x0:x1] = c if isinstance(c, tuple) else C[c]

    def clear(self, x, y, w=1, h=1):
        self.a[max(0, y):y + h, max(0, x):x + w] = 0

    def stroke(self, pts, tone=6, th=2, wob=0.6, drop=0.10, dash=None):
        """Pencil stroke through pts: th px brush, slight wobble, tone dropouts (graphite grain); dash=(on, off) in px."""
        pts = [(float(x), float(y)) for x, y in pts]
        s = 0.0
        for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
            n = max(1, int(math.hypot(x1 - x0, y1 - y0) * 2))
            for i in range(n + 1):
                u = i / n; x = x0 + (x1 - x0) * u; y = y0 + (y1 - y0) * u
                d = s + math.hypot(x1 - x0, y1 - y0) * u
                if dash and (d % (dash[0] + dash[1])) >= dash[0]:
                    continue
                wx = wob * math.sin(d * 0.37 + x0) * 0.5; wy = wob * math.cos(d * 0.29 + y0) * 0.5
                t = tone if self.r.random() > drop else max(2, tone - 2)
                self.px(x + wx - (th - 1) / 2, y + wy - (th - 1) / 2, t, th, th)
            s += math.hypot(x1 - x0, y1 - y0)

    def rect(self, x, y, w, h, tone=6, th=1, **kw):
        self.stroke([(x, y), (x + w - 1, y), (x + w - 1, y + h - 1), (x, y + h - 1), (x, y)], tone, th, wob=0, **kw)

    def hatch(self, x, y, w, h, tone=3, step=3, slope=1, p=0.85):
        """diagonal pencil hatching inside a rect (only over empty / given area)."""
        for j in range(h):
            for i in range(w):
                if ((i * slope + j) % step) == 0 and self.r.random() < p:
                    self.px(x + i, y + j, tone)

    def fill(self, x, y, w, h, tone):
        self.px(x, y, tone, w, h)

    def text(self, x, y, s, font=F8, tone=6):
        m = Image.new('L', (self.w, self.h), 0)
        ImageDraw.Draw(m).text((x, y), s, font=font, fill=255)
        mk = np.asarray(m) >= 128
        self.a[mk] = C[tone] if not isinstance(tone, tuple) else tone

    def grain(self, p=0.08, lo=2):
        """graphite grain: randomly step some opaque pixels one tone darker."""
        op = self.a[..., 3] > 0
        hit = op & (self.r.random(op.shape) < p)
        L = luma(self.a.astype(np.float32))
        idx = np.abs(L[..., None] - GL[None, None, :]).argmin(-1)
        nidx = np.clip(idx - 1, lo, 7)
        self.a[hit, :3] = GA[nidx[hit]].astype(np.uint8)

    def im(self):
        return Image.fromarray(self.a, 'RGBA')


def bez(p0, p1, p2, p3, n=24):
    out = []
    for i in range(n + 1):
        t = i / n; a = (1 - t) ** 3; b = 3 * (1 - t) ** 2 * t; c = 3 * (1 - t) * t * t; d = t ** 3
        out.append((a * p0[0] + b * p1[0] + c * p2[0] + d * p3[0], a * p0[1] + b * p1[1] + c * p2[1] + d * p3[1]))
    return out


OBJ = {}    # name -> PIL image or list of frames


def gizmo():
    c = Cv(52, 52, 2); ox, oy = 16, 36
    c.stroke([(ox, oy), (ox, 6)], 6, 2, wob=0.4)                       # Y up
    c.stroke([(ox - 4, 11), (ox, 5), (ox + 5, 11)], 6, 2, wob=0)
    c.stroke([(ox, oy), (46, oy)], 6, 2, wob=0.4)                      # X right
    c.stroke([(41, oy - 4), (47, oy), (41, oy + 5)], 6, 2, wob=0)
    c.stroke([(ox, oy), (4, 48)], 4, 2, wob=0.3)                       # Z toward viewer (dimmer)
    c.stroke([(3, 42), (3, 49), (10, 49)], 4, 2, wob=0)
    c.fill(ox - 2, oy - 2, 6, 6, 7); c.fill(ox - 1, oy - 1, 4, 4, 2)   # origin box
    c.text(23, 2, 'y', F8, 5); c.text(44, 22, 'x', F8, 5); c.text(10, 41, 'z', F8, 4)
    c.text(22, 40, '0,0,0', F8, 4)
    c.grain(0.06); OBJ['gizmo_origin'] = c.im()


def missing_tex():
    for name, (w, h) in {'missing_texture': (32, 32), 'missing_texture_wide': (64, 32)}.items():
        c = Cv(w, h, 3)
        for j in range(0, h, 8):
            for i in range(0, w, 8):
                if ((i + j) // 8) % 2 == 0:
                    c.fill(i, j, 8, 8, 5); c.hatch(i, j, 8, 8, 4, 3)
                else:
                    c.fill(i, j, 8, 8, 2)
        c.rect(0, 0, w, h, 6, 1)
        c.px(1, 1, 7, w - 2, 1)
        c.grain(0.05); OBJ[name] = c.im()


def spinner():
    fr = []
    for f in range(8):
        c = Cv(24, 24, 5)
        for k in range(8):
            ang = -math.pi / 2 + k * math.pi / 4
            x = 11 + round(8.5 * math.cos(ang)); y = 11 + round(8.5 * math.sin(ang))
            age = (f - k) % 8                      # 0 = head
            tone = [7, 6, 5, 4, 3, 2, 2, 2][age]; s = 3 if age < 2 else 2
            c.fill(x - (s - 2), y - (s - 2), s, s, tone)
        fr.append(c.im())
    OBJ['spinner'] = fr


def cursor():
    a = Cv(11, 44, 6)
    a.fill(4, 1, 3, 42, 6); a.fill(0, 0, 4, 2, 6); a.fill(7, 0, 4, 2, 6); a.fill(0, 42, 4, 2, 6); a.fill(7, 42, 4, 2, 6)
    a.px(4, 1, 7, 1, 42); a.grain(0.08)
    b = Cv(11, 44, 6)
    b.fill(4, 1, 3, 42, 2); b.fill(0, 0, 4, 2, 2); b.fill(7, 0, 4, 2, 2); b.fill(0, 42, 4, 2, 2); b.fill(7, 42, 4, 2, 2)
    OBJ['cursor'] = [a.im(), b.im()]


def brace(close=False):
    w, h = 38, 96
    c = Cv(w, h, 7)
    x = 28; m = h // 2
    top = bez((x + 4, 3), (x - 12, 3), (x - 2, m - 4), (x - 20, m), 30)
    bot = bez((x - 20, m), (x - 2, m + 4), (x - 12, h - 4), (x + 4, h - 4), 30)
    c.stroke(top[:-1], 3, 5, wob=0.5, drop=0.3)        # under-sketch
    c.stroke(bot[1:], 3, 5, wob=0.5, drop=0.3)
    c.stroke(top, 6, 3, wob=0.8); c.stroke(bot, 6, 3, wob=0.8)
    c.stroke([(x - 20, m), (x - 16, m)], 7, 2, wob=0)
    c.grain(0.07)
    im = c.im()
    return im.transpose(Image.FLIP_LEFT_RIGHT) if close else im


def braces():
    OBJ['brace_open'] = brace(False)
    cl = brace(True)
    OBJ['brace_close_fallen'] = cl.rotate(-90, expand=True)     # the missing '}' lying on its side, far away


def semicolon():
    c = Cv(14, 40, 8)
    for (y0) in (6,):
        c.fill(3, y0, 8, 8, 6); c.px(3, y0, 7, 8, 1); c.hatch(4, y0 + 1, 6, 6, 4, 3)
    c.fill(3, 24, 8, 8, 6); c.px(3, 24, 7, 8, 1); c.hatch(4, 25, 6, 6, 4, 3)
    c.fill(6, 32, 5, 3, 6); c.fill(4, 35, 5, 3, 6); c.fill(2, 38, 4, 2, 5)
    c.grain(0.08); OBJ['semicolon'] = c.im()


def label_block(name, txt, font=F10, tw=None):
    c = Cv(32, 32, 9)
    c.fill(0, 0, 32, 32, 3); c.hatch(1, 1, 30, 30, 2, 4)
    c.rect(0, 0, 32, 32, 6, 1); c.px(1, 1, 5, 30, 1); c.px(1, 30, 2, 30, 1)
    for (x, y) in ((3, 3), (27, 3), (3, 27), (27, 27)): c.fill(x, y, 2, 2, 5)       # rivets (greybox placeholder)
    m = Image.new('L', (64, 20), 0); ImageDraw.Draw(m).text((0, 0), txt, font=font, fill=255)
    bb = m.point(lambda v: 255 if v >= 128 else 0).getbbox(); tw_ = bb[2] - bb[0]; th_ = bb[3] - bb[1]
    x0 = (32 - tw_) // 2 - bb[0]; y0 = (32 - th_) // 2 - bb[1]
    c.fill((32 - tw_) // 2 - 2, (32 - th_) // 2 - 2, tw_ + 4, th_ + 4, 1)
    c.text(x0, y0, txt, font, 7)
    c.grain(0.05); OBJ[name] = c.im()


def gutter():
    """a loose strip of editor line-number gutter with one breakpoint dot."""
    c = Cv(26, 92, 10)
    c.px(24, 0, 3, 1, 92)
    for i in range(9):
        y = 2 + i * 10; n = str(41 + i)
        c.text(11, y, n, F8, 4 if i != 4 else 7)
    y = 2 + 4 * 10
    c.fill(2, y + 1, 6, 6, 7); c.clear(2, y + 1); c.clear(7, y + 1); c.clear(2, y + 6); c.clear(7, y + 6)   # breakpoint dot
    c.px(3, y + 2, PAP, 2, 1)
    c.hatch(9, y - 1, 15, 10, 2, 2)                               # current-line highlight
    c.text(11, y, '45', F8, 7)
    c.grain(0.04); OBJ['gutter_breakpoint'] = c.im()


def pointer():
    """dangling pointer: a labelled cell whose arrow ends in nothing (dotted, then stops)."""
    c = Cv(84, 22, 11)
    c.rect(0, 3, 26, 16, 6, 1); c.fill(1, 4, 24, 14, 2); c.text(4, 5, 'ptr', F10, 6)
    c.stroke([(26, 11), (52, 11)], 6, 2, wob=0.5)
    c.stroke([(54, 11), (72, 11)], 5, 2, wob=0.3, dash=(3, 3))
    c.stroke([(66, 5), (73, 11), (66, 17)], 5, 2, wob=0)
    for i, x in enumerate((77, 80, 83)): c.px(x, 11, 4 - i)
    c.grain(0.06); OBJ['dangling_pointer'] = c.im()


def stack_frames():
    """call stack: slabs piled slightly askew, top one mid-push."""
    c = Cv(52, 62, 12)
    labels = ['main()', 'jump()', 'draw()', 'draw()', 'draw()']
    y = 62
    offs = [0, 2, -1, 3, 1]
    for i, lb in enumerate(labels):
        y -= 12; x = 5 + offs[i]
        if i == len(labels) - 1: y -= 3; x += 4
        c.fill(x, y, 40, 11, 3 if i % 2 else 2); c.rect(x, y, 40, 11, 5 + (i == len(labels) - 1), 1)
        c.text(x + 3, y + 1, lb, F8, 5 if i < len(labels) - 1 else 7)
    c.grain(0.05); OBJ['stack_frames'] = c.im()


def ghost_platform():
    """commented-out platform: '//' then a dashed slab outline with a strike through."""
    c = Cv(96, 20, 13)
    c.text(0, 3, '//', F12, 6)
    c.stroke([(18, 3), (94, 3), (94, 17), (18, 17), (18, 3)], 4, 1, wob=0, dash=(4, 3), drop=0)
    for x in range(24, 92, 12): c.stroke([(x, 15), (x + 6, 6)], 2, 1, wob=0, drop=0)
    c.grain(0.05); OBJ['ghost_platform'] = c.im()


def broken_image():
    c = Cv(32, 32, 14)
    c.fill(1, 1, 30, 30, 2); c.rect(0, 0, 32, 32, 6, 1)
    c.stroke([(4, 26), (11, 15), (16, 22), (21, 13), (28, 26), (4, 26)], 5, 1, wob=0)   # mountains
    c.fill(8, 6, 4, 4, 6)                                                               # sun
    # torn corner (bottom right) + crack
    for i in range(12):
        c.clear(32 - 12 + i, 31 - i, 12 - i, 1)
    c.stroke([(19, 31), (23, 26), (21, 24), (26, 21), (25, 19), (31, 19)], 6, 1, wob=0, drop=0)
    c.grain(0.05); OBJ['broken_image'] = c.im()


def capsule():
    """capsule collider: the wireframe pill an engine wraps round a character. Hero-sized, empty."""
    w, h = 40, 88
    c = Cv(w, h, 15); r = 18; cx = 19.5
    arc_t = [(cx + r * math.cos(a), 20 + r * math.sin(a)) for a in np.linspace(math.pi, 2 * math.pi, 24)]
    arc_b = [(cx + r * math.cos(a), h - 21 + r * math.sin(a)) for a in np.linspace(0, math.pi, 24)]
    c.stroke(arc_t + arc_b + [arc_t[0]], 5, 1, wob=0, drop=0.15)
    for yy in (20, h - 21):                                            # equator ellipses (dashed back half)
        el = [(cx + r * math.cos(a), yy + 4 * math.sin(a)) for a in np.linspace(0, math.pi, 20)]
        c.stroke(el, 5, 1, wob=0, drop=0.1)
        el2 = [(cx + r * math.cos(a), yy + 4 * math.sin(a)) for a in np.linspace(math.pi, 2 * math.pi, 20)]
        c.stroke(el2, 3, 1, wob=0, drop=0, dash=(2, 2))
    c.stroke([(cx, 2), (cx, h - 3)], 3, 1, wob=0, drop=0, dash=(2, 3))  # axis
    c.fill(18, 43, 4, 4, 6); c.clear(18, 43); c.clear(21, 43); c.clear(18, 46); c.clear(21, 46)   # pivot
    OBJ['capsule_collider'] = c.im()


def bug():
    """one tiny bug, scuttling away (2 frames). The only hint of Act IV's bugs."""
    fr = []
    for f in range(2):
        c = Cv(14, 10, 16)
        c.fill(3, 3, 7, 4, 4); c.fill(4, 2, 5, 6, 4); c.fill(10, 3, 2, 4, 5)      # body + head (facing right)
        c.px(6, 2, 2, 1, 6)                                                       # wing split
        c.px(12, 2, 5); c.px(13, 1, 5); c.px(12, 7, 5); c.px(13, 8, 5)            # antennae
        legs = [(3, 1), (6, 0), (9, 1)] if f == 0 else [(4, 0), (7, 1), (10, 0)]
        for (x, dy) in legs:
            c.px(x, 1 - dy if dy else 1, 4); c.px(x, 8 + dy if dy else 8, 4)
            c.px(x - 1, 0 if not dy else 1, 3); c.px(x - 1, 9 if not dy else 8, 3)
        fr.append(c.im())
    OBJ['bug_tiny'] = fr


def build():
    gizmo(); missing_tex(); spinner(); cursor(); braces(); semicolon()
    label_block('null_block', 'null'); label_block('nan_block', 'NaN')
    gutter(); pointer(); stack_frames(); ghost_platform(); broken_image(); capsule(); bug()
    for k, v in OBJ.items():
        if isinstance(v, list):
            st = Image.new('RGBA', (v[0].width * len(v), v[0].height), (0, 0, 0, 0))
            for i, f in enumerate(v): st.alpha_composite(f, (i * v[0].width, 0))
            st.save(os.path.join(PROC, k + '_strip.png')); v[0].save(os.path.join(PROC, k + '.png'))
            print(k, v[0].size, 'x%d frames' % len(v))
        else:
            v.save(os.path.join(PROC, k + '.png')); print(k, v.size)
    ims = [(v if not isinstance(v, list) else Image.open(os.path.join(PROC, k + '_strip.png'))) for k, v in OBJ.items()]
    W = 620; x = y = 8; rowh = 0; pos = []
    for im in ims:
        if x + im.width + 8 > W: x = 8; y += rowh + 10; rowh = 0
        pos.append((x, y)); x += im.width + 10; rowh = max(rowh, im.height)
    sh = Image.new('RGBA', (W, y + rowh + 8), VOID + (255,))
    for im, p in zip(ims, pos): sh.alpha_composite(im, p)
    sh.resize((sh.width * 3, sh.height * 3), Image.NEAREST).save(os.path.join(WORK, 'programming_x3.png'))


if __name__ == '__main__':
    build()
