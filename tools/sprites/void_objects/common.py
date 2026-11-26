"""Shared helpers for the void-objects set (Act II set dressing). Graphite on black, no colour."""
import os
import numpy as np
from PIL import Image

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '../../..'))
PL = os.path.join(ROOT, 'assets/sprites/pixellab')
OUT = os.path.join(PL, 'void_objects')
WORK = os.path.join(OUT, '_work')
PREV = os.path.join(OUT, 'previews')
TILES = os.path.join(PL, 'tiles_trial/candM_mix')

# graphite ramp on black (dark -> light). Body of every object lives in G[2..6]; G[7] / PAPER only for sparse highlights.
G = ['#26262b', '#2e2e33', '#3a3a40', '#4a4a50', '#5c5c63', '#6b6b72', '#82828a', '#9a9aa2']
PAPER = '#efe6d2'
VOID = (14, 14, 18)


def rgb(h):
    return tuple(int(h[i:i + 2], 16) for i in (1, 3, 5))


GA = np.array([rgb(c) for c in G], dtype=np.float32)
GL = GA @ np.array([0.299, 0.587, 0.114], dtype=np.float32)


def luma(a):
    return a[..., 0] * 0.299 + a[..., 1] * 0.587 + a[..., 2] * 0.114


def to_graphite(im, lo=0, hi=6, gamma=1.0, src_lo=40, src_hi=240):
    """Map an RGBA image's luma onto the graphite ramp G[lo..hi] (hard palette lock, alpha -> 0/255)."""
    a = np.asarray(im.convert('RGBA')).astype(np.float32)
    L = np.clip((luma(a) - src_lo) / (src_hi - src_lo), 0, 1) ** gamma
    idx = np.clip(np.round(lo + L * (hi - lo)).astype(int), lo, hi)
    out = np.zeros(a.shape, dtype=np.uint8)
    out[..., :3] = GA[idx].astype(np.uint8)
    out[..., 3] = np.where(a[..., 3] > 127, 255, 0)
    return Image.fromarray(out, 'RGBA')


def trim(im, pad=0):
    bb = im.getchannel('A').getbbox()
    if not bb:
        return im
    bb = (max(0, bb[0] - pad), max(0, bb[1] - pad), min(im.width, bb[2] + pad), min(im.height, bb[3] + pad))
    return im.crop(bb)


def on_void(im, scale=1, pad=4, bg=VOID):
    c = Image.new('RGBA', (im.width + 2 * pad, im.height + 2 * pad), bg + (255,))
    c.alpha_composite(im, (pad, pad))
    if scale != 1:
        c = c.resize((c.width * scale, c.height * scale), Image.NEAREST)
    return c
