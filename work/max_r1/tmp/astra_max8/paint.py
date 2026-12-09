"""Rebuild the selected eye paint from Max's approved turnaround and source GLB."""
import argparse
from hashlib import sha256
import json
from pathlib import Path

import cv2
import numpy as np
from PIL import Image

from soften import mix
from sources import ROOT, ref
from textures import Textures


def apply_paint(src, dst):
    if Path(src).resolve() == Path(dst).resolve():
        raise ValueError('Choose a separate output GLB')
    recipe = json.loads((ROOT / 'calibration.json').read_text())
    glb = Textures(src)
    edited = {}
    original_lash = glb.image('r8c21_lash')

    for patch in recipe['patches']:
        name = patch['name']
        if name not in edited:
            if sha256(glb.encoded(name)).hexdigest() != recipe['original'][name]:
                raise ValueError(f'Source changed in eye texture {name}')
            edited[name] = np.array(glb.image(name))
        x, y, right, bottom = patch['rect']
        tile = edited[name][y:bottom, x:right]
        yy, xx = np.mgrid[y:bottom, x:right]
        texels = np.stack([xx, yy, np.ones_like(xx)], -1)
        screen = texels @ np.asarray(patch['map']).T
        radius_squared = (((screen - patch['center']) / patch['radii'])**2).sum(2)
        high = patch['kind'] == 'high'
        mask = np.clip((1 - radius_squared) * (4 if high else 3), 0, 1)
        if high and patch['right']:
            mask *= np.clip((657 - screen[:, :, 0]) / 3, 0, 1)

        with Image.open(ref / f"head_{patch['view']}.png") as artwork:
            drawing = np.asarray(artwork.convert('RGB'), dtype='f4')
        interpolation = cv2.INTER_LINEAR if high else cv2.INTER_CUBIC
        rgb = cv2.remap(drawing, screen.astype('f4'), None, interpolation)
        blended = tile[:, :, :3] * (1 - mask[:, :, None]) + rgb * mask[:, :, None]
        tile[:, :, :3] = np.clip(np.rint(blended), 0, 255)
        if high:
            opacity = 250 * np.clip((210 - rgb[:, :, 0]) / 70, 0, 1) * mask
        else:
            opacity = patch['alpha'] * mask
        tile[:, :, 3] = np.maximum(tile[:, :, 3], np.rint(opacity).astype('u1'))
        glb.replace(name, Image.fromarray(edited[name]))

    final_lash = mix(original_lash, glb.image('r8c21_lash'), recipe['front_strength'])
    glb.replace('r8c21_lash', final_lash)
    glb.save(dst)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('input', type=Path)
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    apply_paint(args.input, args.output)
