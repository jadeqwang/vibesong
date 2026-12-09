"""Fit the left sleeve over the existing upper arm and wrap the single costume badge."""
import json

import cv2
import numpy as np
from scipy.interpolate import PchipInterpolator

from panels import OPUS
from shape import smooth
from splice import decode, png_bytes

IMAGE = 'JadeJacket2_tex'
MESH = 'JadeJacket2'


def tangent_frame(rings):
    # The last vertex duplicates the first at the sleeve UV seam.
    ring = rings[:, :-1]
    along = np.roll(ring, -1, axis=1) - np.roll(ring, 1, axis=1)
    along /= np.linalg.norm(along, axis=2)[:, :, None]
    across = np.gradient(ring, axis=0)
    normal = np.cross(along, across)
    normal /= np.linalg.norm(normal, axis=2)[:, :, None]
    return np.stack([along, np.cross(normal, along), normal], axis=3)


def sleeve(g):
    p = g.attr(MESH, 'POSITION')
    n = g.attr(MESH, 'NORMAL')
    uv = g.attr(MESH, 'TEXCOORD_0') * 2048
    ids = np.flatnonzero((uv[:, 1] > 1023) & (uv[:, 0] < 1022))
    grid = ids[np.lexsort((uv[ids, 0], np.round(uv[ids, 1], 2)))].reshape(64, 80)
    old = p[grid].astype(float)
    y = old[:, :, 1]
    u = (uv[grid, 0] - 4.5) / 1015
    a = (2 * np.pi * u + np.pi) % (2 * np.pi) - np.pi
    axis_x = (old[:, :, 0].min(1) + old[:, :, 0].max(1))[:, None] * .5

    # Pattern stations across the badge face. Offsets are millimetres from
    # the sleeve axis. Round the turn onto the rear face at the outside edge.
    t = np.array([0, .15, .32, .5, .65, .74, .79, .82, .845, .87, .90, .94, .98, 1.])
    h = t - .82
    face_x = 51 - 28.5*h - 95.5*np.sqrt(h*h + .027**2)
    angles = np.r_[-np.pi, -2.65, -2.12, np.linspace(-1.64, 1.02, len(t)), 1.54, 2.22, np.pi]
    xs = np.r_[-52, -39, -22, face_x, 4, -31, -52]
    zs = np.r_[0, 38, 57, 44. - 82.*t, -54, -43, 0]
    x = axis_x + PchipInterpolator(angles, xs)(a)*.001
    z = -.020 + PchipInterpolator(angles, zs)(a)*.001

    # Ease the cloth over the biceps and triceps; blend into the original cap and forearm.
    shift = .017
    z += shift*smooth((a+2.6)/.85)*smooth((1.7-a)/.60)
    x += .006*np.exp(-((a+1.22)/.76)**4)
    z -= .013*smooth((a-.24)/.72)*smooth((2.38-a)/.6)
    z -= .013*smooth((y-1.14)/.055)*smooth((a-.2)/.58)*smooth((2.5-a)/.65)
    weight = smooth((y-.99)/.09)*smooth((1.27-y)/.095)
    fit = old.copy()
    fit[:, :, 0] += (x-old[:, :, 0])*weight
    fit[:, :, 2] += (z-old[:, :, 2])*weight
    turn = tangent_frame(fit) @ tangent_frame(old).transpose(0, 1, 3, 2)
    turn = np.concatenate([turn, turn[:, :1]], axis=1)
    updated_normals = (turn @ n[grid][:, :, :, None])[:, :, :, 0]
    active = weight > 0
    n[grid[active]] = updated_normals[active]
    p[grid] = fit
    g.put_attr(MESH, 'POSITION', p)
    g.put_attr(MESH, 'NORMAL', n)

    tex = decode(g.image_bytes(IMAGE))
    # Opus's clean left panel and the undecorated right panel are texel-identical.
    # This function operates on the reference garment. Deployment merges only its delta.
    tex[1220:1395, 2:1022] = tex[1220:1395, 1026:2046]
    yy, xx = np.mgrid[1022:2046, 2:1022]
    u = np.clip((xx-4)/1015, 0, 1)
    v = np.clip((yy-1024)/1019, 0, 1)
    pos = cv2.remap(fit.astype('f'), (u*79).astype('f'), (v*63).astype('f'), cv2.INTER_LINEAR)
    a = (u*2*np.pi + np.pi) % (2*np.pi) - np.pi
    art_x = (.024 + shift - pos[:, :, 2])/.082
    art_y = .5 + (1.125-pos[:, :, 1])/.091
    path = json.loads((OPUS/'decals.json').read_text())['patch']['img']
    source = cv2.imread(path, cv2.IMREAD_UNCHANGED)
    if source is None or source.shape[2] != 4:
        raise ValueError(f'Missing canonical RGBA sleeve artwork at {path}')
    source = cv2.resize(source, (512,512), interpolation=cv2.INTER_AREA)
    ink = cv2.remap(source, (art_x*512-.5).astype('f'), (art_y*512-.5).astype('f'), cv2.INTER_LINEAR)
    alpha = ink[:, :, 3:4]/255 * ((a >= -1.75) & (a < 1.2))[:, :, None]
    tile = tex[1022:2046, 2:1022]
    tile[:] = np.rint(tile*(1-alpha) + ink[:, :, :3]*alpha)
    g.replace_image(IMAGE, png_bytes(tex))
