"""Three-way (old | v1 | v2) in-context mockups at 640x360 with PixelLab heroes, + three-way chase loop GIF. No engine."""
import sys; sys.path.insert(0, __file__.rsplit('/', 1)[0])
from lib import *
from PIL import ImageDraw
from mock import fill, dark_to
B = T + '_work/base/'; PV = T + 'v2/previews/'; PL = ROOT + 'assets/sprites/pixellab/'
def fr(ver, name, k, w=264):
    s = Image.open(T + ('v2/' if ver == 'v2' else '') + f'eraser_{name}_hi.png').convert('RGBA'); return s.crop((k * w, 0, k * w + w, s.height))
def hero(path): return Image.open(PL + path).convert('RGBA')
def put(g, im, cx, feet):
    b = im.getbbox(); g.alpha_composite(im, (int(cx - (b[0] + b[2]) / 2), feet - b[3]))
def lab(im, txt):
    d = ImageDraw.Draw(im); d.rectangle((0, 0, 10 + 6 * len(txt), 12), fill=(20, 20, 24, 255)); d.text((3, 0), txt, fill=(255, 255, 255, 255)); return im

def m18(ver):
    g = Image.open(B + 'g_18.png').convert('RGBA'); blank = g.getpixel((60, 100)); paper = g.getpixel((372, 100))
    if ver != 'old':
        fill(g, (116, 8, 339, 231), blank); g = dark_to(g, (339, 20, 354, 166), paper, 205); fill(g, (339, 166, 349, 231), blank)
    fill(g, (452, 140, 532, 229), paper); fill(g, (350 if ver == 'old' else 342, 164, 456, 239), paper)
    if ver == 'old':   # re-stamp the old Eraser so its hand is not cut by the hero paint-out
        o = Image.open(ROOT + 'assets/sprites/eraser_chase_x2.png').convert('RGBA').crop((0, 0, 132, 124)).resize((264, 248), Image.NEAREST)
        gg = Image.open(B + 'g_18.png').convert('RGBA'); g.alpha_composite(gg.crop((300, 100, 352, 232)), (300, 100))
    else: g.alpha_composite(fr(ver, 'chase', 1), (350 - 236, 229 - 247))
    put(g, hero('max_v2/Idle/animations/run/east/frame_001.png'), 376, 237); put(g, hero('charlie_v3/Idle/animations/run/east/frame_003.png'), 432, 238)
    put(g, hero('jade_v2a/Idle/animations/run/east/frame_001.png'), 492, 226)
    return g

def m29(ver):
    g = Image.open(B + 'g_29.png').convert('RGBA'); blank = g.getpixel((150, 262)); paper = g.getpixel((300, 60))
    if ver != 'old':
        fill(g, (0, 0, 196, 240), blank); g = dark_to(g, (196, 60, 212, 240), paper, 190)
        g.alpha_composite(fr(ver, 'skid', 1), (200 - 236, 239 - 247))
    fill(g, (462, 156, 580, 239), paper)
    put(g, hero('max_v2/Idle/rotations/west.png'), 496, 238); put(g, hero('charlie_v3/Idle/rotations/west.png'), 548, 238)
    return g

def sheet3():
    names = {'old': 'OLD (current strips, 320x180 upscaled)', 'v1': 'v1 (PixelLab, tidy)', 'v2': 'v2 (PixelLab, heavy)'}
    s = Image.new('RGBA', (640 * 3 + 24, 360 * 2 + 12), (20, 20, 24, 255))
    for r, (fn, tag) in enumerate(((m18, '18_chase'), (m29, '29_skid'))):
        for c, ver in enumerate(('old', 'v1', 'v2')):
            g = fn(ver); g.resize((1280, 720), Image.NEAREST).convert('RGB').save(PV + f'mock_{ver}_{tag}_x2.png'); s.alpha_composite(lab(g.copy(), names[ver]), (c * 652, r * 372))
    s.convert('RGB').save(PV + 'three_way_sheet.png')

def gif3(fps=12):
    old = Image.open(ROOT + 'assets/sprites/eraser_chase_x2.png').convert('RGBA'); olds = [old.crop((k * 132, 0, k * 132 + 132, 124)).resize((264, 248), Image.NEAREST) for k in range(3)]
    v1 = [fr('v1', 'chase', k) for k in range(8)]; v2 = [fr('v2', 'chase', k) for k in range(8)]
    j = [hero(f'jade_v2a/Idle/animations/run/east/frame_{k:03d}.png') for k in range(6)]
    frames = []; F = 24
    for i in range(F * 2):
        t = i / F; c = Image.new('RGBA', (264 * 3 + 40 + 100, 262), PAPER); d = ImageDraw.Draw(c); d.line([(0, 250), (c.width, 250)], fill=(200, 190, 170, 255))
        c.alpha_composite(olds[int(t * 6) % 3], (0, 3)); c.alpha_composite(v1[int(t * fps) % 8], (284, 3)); c.alpha_composite(v2[int(t * fps) % 8], (568, 3)); c.alpha_composite(j[int(t * 12) % 6], (264 * 3 + 44, 250 - 86))
        for x, txt in ((0, 'OLD 3f @6fps (x2)'), (284, f'v1 8f @{fps}fps'), (568, f'v2 8f @{fps}fps')): d.rectangle((x, 0, x + 112, 12), fill=(20, 20, 24, 255)); d.text((x + 3, 0), txt, fill=(255, 255, 255, 255))
        frames.append(c.convert('RGB').quantize(96, dither=Image.Dither.NONE))
    frames[0].save(PV + 'chase_three_way.gif', save_all=True, append_images=frames[1:], duration=1000 // F, loop=0)
    s = Image.new('RGBA', (264 * 8, 248 * 3), PAPER)
    for k in range(3): s.alpha_composite(olds[k], (k * 264, 0))
    for k in range(8): s.alpha_composite(v1[k], (k * 264, 248)); s.alpha_composite(v2[k], (k * 264, 496))
    s.convert('RGB').save(PV + 'chase_strip_three_way.png')

if __name__ == '__main__': sheet3(); gif3()
