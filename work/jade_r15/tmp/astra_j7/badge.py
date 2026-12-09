"""Merge a profile-projected costume patch onto the fitted J6 left sleeve."""
import argparse
import json
import os
from pathlib import Path
import sys
import tempfile

import cv2
import numpy as np

HERE = Path(__file__).resolve().parent
J6 = HERE.parent / 'astra_j6'
sys.path.insert(0, str(J6))
import j6
from splice import Splice, decode, png_bytes
from shape import smooth
from sleeve import IMAGE, MESH, tangent_frame

def projection(pos, u):
    # Horizontal profile screen coordinate increases toward negative model Z.
    angle = (u * 2*np.pi + np.pi) % (2*np.pi) - np.pi
    x = .5 + (-.02334 - pos[...,2]) / .080
    y = .5 + (1.1278 - pos[...,1]) / .0955
    return x, y, (angle >= -1.75) & (angle < 1.59)

def sleeve_grid(model):
    uv = model.attr(MESH, 'TEXCOORD_0') * 2048
    ids = np.flatnonzero((uv[:, 1] > 1023) & (uv[:, 0] < 1022))
    order = np.lexsort((uv[ids, 0], np.round(uv[ids, 1], 2)))
    return ids[order].reshape(64, 80)


def paint(model, grid, old):
    atlas = old.copy()
    tile = atlas[1022:2046, 2:1022]
    tile[:] = atlas[1022:2046, 1026:2046]
    yy, xx = np.mgrid[1022:2046, 2:1022]
    u = np.clip((xx-4)/1015, 0, 1)
    v = np.clip((yy-1024)/1019, 0, 1)
    pos = cv2.remap(model.attr(MESH,'POSITION')[grid], (u*79).astype('f'), (v*63).astype('f'), cv2.INTER_LINEAR)
    x, y, facing = projection(pos, u)
    path = json.loads((j6.OPUS/'decals.json').read_text())['patch']['img']
    source = cv2.imread(path, cv2.IMREAD_UNCHANGED)
    if source is None or source.ndim != 3 or source.shape[2] != 4:
        raise ValueError(f'Missing RGBA costume artwork at {path}')
    art = cv2.resize(source, (512, 512), interpolation=cv2.INTER_AREA)
    ink = cv2.remap(art, (x*512-.5).astype('f'), (y*512-.5).astype('f'), cv2.INTER_LINEAR)
    alpha = (ink[:,:,3] / 255 * facing)[:,:,None]
    tile[:] = np.rint(tile*(1-alpha) + ink[:,:,:3]*alpha)
    return atlas

def fit_outline(fitted, grid):
    # Ease only the front and rear outline at badge height, fading into both
    # the cap and forearm. Keep the central face under the print stationary.
    positions = fitted.attr(MESH,'POSITION')
    normals = fitted.attr(MESH,'NORMAL')
    rings = positions[grid].astype(float)
    new_rings = rings.copy()
    y, z = rings[:,:,1], rings[:,:,2]
    station = smooth((y-1.026)/.062) * smooth((1.235-y)/.070)
    new_rings[:,:,2] -= station * (.0038*smooth((z-.020)/.025) + .0076*smooth((-.052-z)/.025))
    changed = np.abs(new_rings[:,:,2]-z)>1e-10
    rotate = tangent_frame(new_rings) @ tangent_frame(rings).transpose(0,1,3,2)
    rotate = np.concatenate([rotate,rotate[:,:1]], axis=1)
    new_positions, new_normals = positions.copy(), normals.copy()
    new_positions[grid] = new_rings
    normal_zone = changed.copy()
    for axis in (0, 1):
        normal_zone |= np.roll(changed, 1, axis=axis) | np.roll(changed, -1, axis=axis)
    new_normals[grid[normal_zone]] = (rotate @ normals[grid][:,:,:,None])[:,:,:,0][normal_zone]
    return [('POSITION', new_positions), ('NORMAL', new_normals)]


def merge_sites(actual, original, previous, target, label):
    sites = (original != previous).any(-1) | (previous != target).any(-1)
    current = actual[sites]
    allowed = [(current == version[sites]).all(-1) for version in (original, previous, target)]
    if not np.logical_or.reduce(allowed).all():
        raise ValueError(f'Conflicting change in {label} at the left sleeve edit')
    if np.array_equal(current, target[sites]):
        return False
    actual[sites] = target[sites]
    return True


def stack(source, tags):
    result = j6.stack(source, [t for t in tags if t != 'aj70'])
    if 'aj70' not in tags:
        return result
    base = Splice(str(j6.SOURCE))
    fitted = j6.stack(j6.SOURCE, ['aj60'])
    for attr in ('indices','TEXCOORD_0','JOINTS_0','WEIGHTS_0'):
        if not np.array_equal(base.attr(MESH,attr), result.attr(MESH,attr)):
            raise ValueError(f'Incompatible sleeve {attr}')
    grid = sleeve_grid(fitted)
    for attr, target in fit_outline(fitted, grid):
        actual = result.attr(MESH, attr)
        if merge_sites(actual, base.attr(MESH, attr), fitted.attr(MESH, attr), target, attr):
            result.put_attr(MESH, attr, actual)
        fitted.put_attr(MESH, attr, target)
    before, old, actual = [decode(m.image_bytes(IMAGE)) for m in (base, fitted, result)]
    new = paint(fitted, grid, old)
    if merge_sites(actual, before, old, new, IMAGE):
        result.replace_image(IMAGE, png_bytes(actual))
    return result

if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('source', type=Path)
    parser.add_argument('output', type=Path)
    parser.add_argument('tags', nargs='+', choices=['aj70','aj61','aj62'])
    args = parser.parse_args()
    if args.source.resolve() == args.output.resolve():
        parser.error('Choose a separate output file.')
    model = stack(args.source, args.tags)
    args.output.parent.mkdir(exist_ok=True, parents=True)
    fd, tmp = tempfile.mkstemp(dir=args.output.parent, suffix='.glb')
    os.close(fd)
    try:
        model.save(tmp)
        os.replace(tmp, args.output)
    finally:
        Path(tmp).unlink(missing_ok=True)
