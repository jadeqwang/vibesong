"""In-context mockups (no engine): new hi-res Eraser composited over 640x360 nearest-upscaled baseline frames, + old-vs-new chase loop GIF."""
import sys; sys.path.insert(0, __file__.rsplit('/', 1)[0])
from lib import *
from PIL import ImageDraw
B = T + '_work/base/'; PV = T + 'previews/'
def fr(name, k, w=264): s = Image.open(T + f'eraser_{name}_hi.png').convert('RGBA'); return s.crop((k * w, 0, k * w + w, s.height))
def fill(im, box, col): ImageDraw.Draw(im).rectangle(box, fill=col)
def dark_to(im, box, col, thr=200):
    a = np.array(im); x0, y0, x1, y1 = box; r = a[y0:y1, x0:x1]; m = r[..., :3].astype(int).sum(-1) / 3 < thr; r[m] = col; return Image.fromarray(a)
def label(im, txt): d = ImageDraw.Draw(im); d.rectangle((0, 0, 8 + 6 * len(txt), 12), fill=(20, 20, 24, 255)); d.text((3, 0), txt, fill=(255, 255, 255, 255)); return im

def mock18():
    g = Image.open(B + 'g_18.png').convert('RGBA'); before = g.copy()
    blank = g.getpixel((60, 100)); paper = g.getpixel((372, 100))
    fill(g, (116, 8, 339, 231), blank); g = dark_to(g, (339, 20, 354, 166), paper, 205); fill(g, (339, 166, 349, 231), blank)
    g.alpha_composite(fr('chase', 1), (350 - 236, 229 - 247))
    # PixelLab Jade (84 px) in place of the old 41 px (x2) Jade
    fill(g, (452, 140, 532, 229), paper)
    j = Image.open(ROOT + 'assets/sprites/pixellab/jade_v2a/Idle/animations/run/east/frame_001.png').convert('RGBA'); g.alpha_composite(j, (492 - 40, 228 - 86))
    return before, g

def mock29():
    g = Image.open(B + 'g_29.png').convert('RGBA'); before = g.copy()
    blank = g.getpixel((150, 262)); paper = g.getpixel((300, 60))
    fill(g, (0, 0, 196, 240), blank); g = dark_to(g, (196, 60, 212, 240), paper, 190)
    g.alpha_composite(fr('skid', 1), (200 - 236, 239 - 247))
    return before, g

def sheet_ba():
    rows = [mock18(), mock29()]
    s = Image.new('RGBA', (1280 + 12, 720 + 12), (20, 20, 24, 255))
    for r, (b, a) in enumerate(rows):
        s.alpha_composite(label(b.copy(), 'BEFORE (current strips, 320x180 upscaled)'), (0, r * 372)); s.alpha_composite(label(a.copy(), 'AFTER (PixelLab hi-res Eraser, 640x360 mockup)'), (652, r * 372))
        a.resize((1280, 720), Image.NEAREST).convert('RGB').save(PV + f'mock_after_{["18_chase", "29_skid"][r]}_x2.png'); b.resize((1280, 720), Image.NEAREST).convert('RGB').save(PV + f'mock_before_{["18_chase", "29_skid"][r]}_x2.png')
    s.convert('RGB').save(PV + 'before_after_sheet.png')

def loop_gif(fps_new=12):
    old = Image.open(ROOT + 'assets/sprites/eraser_chase_x2.png').convert('RGBA'); olds = [old.crop((k * 132, 0, k * 132 + 132, 124)).resize((264, 248), Image.NEAREST) for k in range(3)]
    news = [fr('chase', k) for k in range(8)]
    j = [Image.open(ROOT + f'assets/sprites/pixellab/jade_v2a/Idle/animations/run/east/frame_{k:03d}.png').convert('RGBA') for k in range(6)]
    frames = []; N = 60; F = 30
    for i in range(N * 2):
        t = i / F; c = Image.new('RGBA', (264 * 2 + 150, 262), PAPER)
        ImageDraw.Draw(c).line([(0, 250), (c.width, 250)], fill=(200, 190, 170, 255))
        c.alpha_composite(olds[int(t * 6) % 3], (0, 3)); c.alpha_composite(news[int(t * fps_new) % 8], (264 + 20, 3))
        c.alpha_composite(j[int(t * 12) % 6], (264 * 2 + 40, 250 - 86))
        label(c, 'OLD 3f @6fps (x2)'); d = ImageDraw.Draw(c); d.rectangle((284, 0, 284 + 150, 12), fill=(20, 20, 24, 255)); d.text((287, 0), f'NEW 8f @{fps_new}fps', fill=(255, 255, 255, 255))
        frames.append(c.convert('RGB').resize((c.width * 2, c.height * 2), Image.NEAREST).quantize(64, dither=Image.Dither.NONE))
    frames[0].save(PV + 'chase_old_vs_new.gif', save_all=True, append_images=frames[1:], duration=33, loop=0)
    # static strip comparison
    s = Image.new('RGBA', (264 * 8, 248 * 2), PAPER)
    for k in range(3): s.alpha_composite(olds[k], (k * 264, 0))
    for k in range(8): s.alpha_composite(news[k], (k * 264, 248))
    s.convert('RGB').save(PV + 'chase_strip_old_vs_new.png')

if __name__ == '__main__': sheet_ba(); loop_gif()
