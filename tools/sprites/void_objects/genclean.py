"""Family B cleanup: PixelLab picks (_work/gen{1,2,3}) + a few procedural ones (_work/proc) -> top-level PNGs + manifest.json.
Dims the light pencil-on-black generation palette down to the scene's graphite range, adds code-set text (never model text),
derives animation strips (spinner 8f, cursor 2f, bug 2f). Run after terrain.py and programming.py:
  .venv/bin/python -I tools/sprites/void_objects/genclean.py"""
import os, sys, json, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy import ndimage
from common import *

FONTS = os.path.join(ROOT, 'engine/assets/fonts')
PS = ImageFont.truetype(os.path.join(FONTS, 'PressStart2P-Regular.ttf'), 8)
F10 = ImageFont.truetype(os.path.join(FONTS, 'fusion-pixel-10px-proportional-zh_hans.ttf'), 10)
# generation palette -> graphite ramp index (prop level). 'back' level = 1 step darker, 'far' = 2 steps.
SRC = ['#2e2e33', '#4a4a50', '#6b6b72', '#9a9aa2', '#c4c4ca', '#dcdce0', '#efe6d2']
DST = [1, 2, 3, 4, 5, 6, 7]
SA = np.array([rgb(c) for c in SRC], dtype=np.float32)


def dim(im, shift=0, floor=1):
    a = np.asarray(im.convert('RGBA')).astype(np.float32)
    idx = np.abs(a[..., None, :3] - SA[None, None]).sum(-1).argmin(-1)
    gi = np.clip(np.array(DST)[idx] - shift, floor, 7)
    out = np.zeros(a.shape, dtype=np.uint8)
    out[..., :3] = GA[gi].astype(np.uint8); out[..., 3] = np.where(a[..., 3] > 127, 255, 0)
    return Image.fromarray(out, 'RGBA')


def src(b, i):
    return Image.open(os.path.join(WORK, 'gen%d/g%d.png' % (b, i))).convert('RGBA')


def proc(n):
    return Image.open(os.path.join(WORK, 'proc', n + '.png')).convert('RGBA')


def text(im, cx, cy, s, font, tone, clear=None):
    m = Image.new('L', im.size, 0); ImageDraw.Draw(m).text((0, 0), s, font=font, fill=255)
    m = m.point(lambda v: 255 if v >= 128 else 0); bb = m.getbbox(); g = m.crop(bb)
    x = int(round(cx - g.width / 2)); y = int(round(cy - g.height / 2))
    if clear is not None:
        ImageDraw.Draw(im).rectangle((x - 1, y - 1, x + g.width, y + g.height), fill=rgb(G[clear]) + (255,))
    im.paste(Image.new('RGBA', g.size, rgb(G[tone]) + (255,)), (x, y), g)
    return im


def strip(frames):
    st = Image.new('RGBA', (frames[0].width * len(frames), frames[0].height), (0, 0, 0, 0))
    for i, f in enumerate(frames): st.alpha_composite(f, (i * frames[0].width, 0))
    return st


def spinner_frames(im):
    a = np.asarray(im); lab, n = ndimage.label(a[..., 3] > 127)
    cy, cx = np.argwhere(a[..., 3] > 127).mean(0)
    dots = []
    for k in range(1, n + 1):
        pts = np.argwhere(lab == k)
        if len(pts) < 6: continue
        y, x = pts.mean(0); dots.append((math.atan2(y - cy, x - cx), lab == k))
    dots.sort(key=lambda d: d[0])
    ramp = [7, 6, 5, 4, 3, 2, 2, 2]
    frames = []
    for f in range(len(dots)):
        o = np.zeros(a.shape, dtype=np.uint8)
        for k, (_, mk) in enumerate(dots):
            age = (f - k) % len(dots)
            o[mk] = rgb(G[ramp[min(age, 7)]]) + (255,)
            if age == 0:                                  # tiny highlight on the head dot
                ys, xs = np.where(mk); o[ys.min() + 1, xs[ys == ys.min() + 1].min() + 1] = rgb(PAPER) + (255,)
        frames.append(Image.fromarray(o, 'RGBA'))
    return frames


def bug_frames(im):
    """2-frame scuttle: frame 2 shifts the leg rows (below the body) by 1 px."""
    a = np.asarray(im).copy(); h = a.shape[0]
    b = a.copy(); cut = h - 5
    b[cut:, 1:] = a[cut:, :-1]; b[cut:, 0] = 0
    return [im, Image.fromarray(b, 'RGBA')]


# verdicts (see placement.md / CHECKPOINT.md ranking). Anything not listed = cut (saved under cut/).
CORE = {'brace_open_giant', 'rubber_duck', 'spinner', 'missing_texture_tile', 'missing_texture_cube', 'todo_sign', 'bug_side', 'axis_gizmo',
        'terrain_slab3', 'terrain_column', 'terrain_ghost', 'terrain_slab_missing', 'terrain_bits_b'}
RESERVE = {'brace_close_fallen', 'tpose_dummy', 'blockout_stairs', 'capsule_collider', 'semicolon_stone', 'tombstone_404', 'text_cursor', 'null_crate',
           'primitives', 'warning_sign', 'arrow_cursor', 'broken_image', 'gutter_breakpoint'}


# name: (image, layer, anim frames, fps, note)
def build():
    S = {}
    add = lambda n, im, layer, frames=1, fps=0, note='': S.__setitem__(n, (im, layer, frames, fps, note))
    t = lambda im: trim(im)
    # ---- batch 3 (96 px): hero-scale set pieces
    add('brace_open_giant', t(dim(src(3, 0))), 'prop', note='unclosed { monument, 96 px: tall enough to stand beside (heroes ~84 px)')
    add('brace_close_fallen', t(dim(src(3, 1))), 'prop', note='the matching }, toppled and cracked: why the block never closed')
    add('tpose_dummy', t(dim(src(3, 2), 1)), 'back', note='default untextured character in T-pose, hero scale; keep it dim and far from the heroes')
    add('blockout_stairs', t(dim(src(3, 3), 1)), 'back', note='greybox stairs with dev-checker texture that stop in mid-air')
    # ---- batch 1 (64 px)
    add('rubber_duck', t(dim(src(1, 0))), 'prop', note='rubber-duck debugging; may bob 1 px')
    add('axis_gizmo', t(dim(src(1, 1))), 'back', note='world-origin XYZ gizmo')
    add('missing_texture_cube', t(dim(src(1, 2))), 'prop', note='missing-texture checkerboard block (grey, not magenta: colour is rationed)')
    sign = dim(src(1, 3)); text(sign, 31, 22, 'TODO', PS, 2)
    add('todo_sign', t(sign), 'prop', note='blank PixelLab signboard, TODO set in code (PressStart2P 8 px)')
    add('brace_statue', t(dim(src(1, 4))), 'prop', note='small { on a plinth (alt to brace_open_giant)')
    add('bug_top', t(dim(src(1, 5), 1)), 'prop', note='alt bug, top view')
    add('editor_camera', t(dim(src(1, 6))), 'back', note='editor camera object')
    add('tpose_small', t(dim(src(1, 7), 1)), 'parallax', note='small far T-pose (alt to tpose_dummy)')
    sp = spinner_frames(src(1, 8)); bb = strip(sp).getchannel('A').getbbox()
    box = sp[0].getchannel('A').getbbox(); allbb = [f.getchannel('A').getbbox() for f in sp]
    x0 = min(b[0] for b in allbb); y0 = min(b[1] for b in allbb); x1 = max(b[2] for b in allbb); y1 = max(b[3] for b in allbb)
    sp = [f.crop((x0, y0, x1, y1)) for f in sp]
    add('spinner', sp, 'back', len(sp), 8, 'loading spinner, %d frames clockwise; hang it over an unloaded terrain chunk' % len(sp))
    add('call_stack', t(dim(src(1, 9), 1)), 'back', note='a stack of frames (reads as a paper stack without a caption)')
    add('capsule_collider', t(dim(src(1, 10), -1)), 'back', note='wireframe capsule collider, the invisible pill round a character')
    add('broken_image', t(dim(src(1, 11))), 'prop', note='broken-image icon')
    add('semicolon_stone', t(dim(src(1, 12))), 'prop', note='the missing semicolon, carved as a little monument')
    add('pointer_sign', t(dim(src(1, 13))), 'prop', note='arrow sign pointing at nothing (reads as an ordinary signpost)')
    cr = dim(src(1, 14)); text(cr, 32, 36, 'null', F10, 2)
    add('null_crate', t(cr), 'prop', note='placeholder crate, label "null" set in code')
    cur = t(dim(src(1, 15))); off = np.asarray(cur).copy(); off[off[..., 3] > 0, :3] = rgb(G[1]); off = Image.fromarray(off, 'RGBA')
    add('text_cursor', [cur, off], 'prop', 2, 2, 'I-beam text cursor, blink on/ghost (2 frames, ~0.5 s each; snap to the beat)')
    # ---- batch 2 (64 px)
    add('brace_fallen_small', t(dim(src(2, 0)).rotate(-90, expand=True)), 'prop', note='small toppled } (alt)')
    add('arrow_cursor', t(dim(src(2, 1))), 'prop', note='the mouse pointer itself, parked')
    add('warning_sign', t(dim(src(2, 2))), 'prop', note='compiler warning on a post')
    add('floppy_disk', t(dim(src(2, 3))), 'prop', note='unsaved work')
    add('error_dialog', t(dim(src(2, 4), 1)), 'back', note='empty error dialog')
    add('terminal_window', t(dim(src(2, 5))), 'back', note='>_ terminal window (the scene already has a prompt box: avoid 44.5-54.8 s)')
    add('hourglass', t(dim(src(2, 6))), 'prop', note='wait cursor')
    add('spawn_flag', t(dim(src(2, 7))), 'prop', note='spawn-point marker')
    add('light_gizmo', t(dim(src(2, 8), 1)), 'back', note='editor light gizmo')
    add('primitives', t(dim(src(2, 9), 1)), 'prop', note='default primitives: sphere, cylinder, cone (complements the wireframe cubes)')
    add('magnifier', t(dim(src(2, 10))), 'prop', note='inspect tool')
    add('gear', t(dim(src(2, 11), 1)), 'back', note='settings cog')
    add('tombstone_404', t(dim(src(2, 12))), 'prop', note='404: level not found (text is the model\'s, checked legible)')
    add('brackets_pair', t(dim(src(2, 13))), 'prop', note='[ ] an empty array as two stones')
    add('loop_arrow', t(dim(src(2, 14), 1)), 'back', note='infinite loop; may rotate in 90-degree steps')
    bs = t(dim(src(2, 15), 1))
    add('bug_side', bug_frames(bs), 'prop', 2, 12, 'ONE bug, scuttling away off-screen (2 frames, legs shift); the only hint of the bug battle')
    # ---- procedural
    add('gutter_breakpoint', proc('gutter_breakpoint'), 'back', note='strip of editor line numbers with one breakpoint dot (procedural)')
    add('missing_texture_tile', proc('missing_texture'), 'prop', note='32 px checker tile, same grid as the terrain tiles (procedural)')
    add('dangling_pointer', proc('dangling_pointer'), 'back', note='ptr -> ... nothing (procedural)')
    add('ghost_platform', proc('ghost_platform'), 'back', note='// commented-out platform (procedural)')
    add('nan_block', proc('nan_block'), 'prop', note='NaN placeholder block (procedural)')
    bt = Image.open(os.path.join(WORK, 'proc', 'bug_tiny_strip.png')).convert('RGBA')
    add('bug_tiny', [bt.crop((0, 0, 14, 10)), bt.crop((14, 0, 28, 10))], 'prop', 2, 12, 'smaller procedural bug (alt)')

    man = []
    os.makedirs(os.path.join(OUT, 'cut'), exist_ok=True)
    for n, (im, layer, frames, fps, note) in S.items():
        v = 'core' if n in CORE else 'reserve' if n in RESERVE else 'cut'
        sub = 'cut/' if v == 'cut' else ''
        if isinstance(im, list):
            strip(im).save(os.path.join(OUT, sub + n + '_strip.png')); im[0].save(os.path.join(OUT, sub + n + '.png')); w, h = im[0].size
        else:
            im.save(os.path.join(OUT, sub + n + '.png')); w, h = im.size
        e = {'name': n, 'file': sub + n + '.png', 'size': [w, h], 'family': 'programming', 'verdict': v, 'layer': layer, 'animates': frames > 1, 'frames': frames, 'note': note}
        if frames > 1: e['strip'] = sub + n + '_strip.png'; e['fps'] = fps
        man.append(e)
    TN = {'terrain_tile': ('prop', 'one loose cap slab, corner rubbed out'), 'terrain_slab3': ('prop', 'three cap slabs + hanging brick, right end erased'),
          'terrain_column': ('prop', 'broken column, eraser swipe through it'), 'terrain_brick': ('back', 'brick fragment, no cap'),
          'terrain_step': ('prop', 'two-height corner of the level'), 'terrain_ghost': ('back', 'slab run almost fully erased: pencil trace + one surviving half tile'),
          'terrain_bits_a': ('parallax', 'far debris'), 'terrain_bits_b': ('parallax', 'far debris'),
          'terrain_slab_missing': ('prop', 'slab run where the middle tile failed to load: missing-texture tile + spinner goes above it')}
    for n, (layer, note) in TN.items():
        p = os.path.join(OUT, n + '.png')
        if os.path.exists(p):
            w, h = Image.open(p).size
            man.insert(len([m for m in man if m['family'] == 'terrain']), {'name': n, 'file': n + '.png', 'size': [w, h], 'family': 'terrain', 'verdict': 'core' if n in CORE else 'reserve', 'layer': layer, 'animates': False, 'frames': 1,
                        'note': note + ' (composited from tiles_trial/candM_mix; may drift/bob slowly, 1 px steps)'})
    json.dump({'grid': '640x360 (1 sprite px = 0.5 world unit)', 'palette': G + [PAPER], 'layers': {'parallax': 'far, scroll 0.3-0.5x', 'back': 'behind heroes and built level, scroll 1x', 'prop': 'same plane as the level, still behind heroes/hanzi/HUD'},
               'objects': man}, open(os.path.join(OUT, 'manifest.json'), 'w'), indent=1)
    print(len(man), 'objects')


if __name__ == '__main__':
    build()
