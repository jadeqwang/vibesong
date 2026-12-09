"""Lift oc02 rear ringlet texels in their existing UV atlas. Keep black roots and frontal strands."""
import argparse
import cv2
import numpy as np
from scipy.ndimage import distance_transform_edt
from ac_fabric import raster, image_for, put_image
from male.xcc_glb import GLB

def apply(b, gain, nape=False):
    mesh = next(m for m in b.J['meshes'] if m['name'] == 'fringe')
    p = next(p for p in mesh['primitives'] if b.J['materials'][p['material']]['name'] == 'Charlie_Ringlets')
    a = p['attributes']
    pos, uv = b.get(a['POSITION']), b.get(a['TEXCOORD_0'])
    faces = b.get(p['indices']).reshape(-1, 3)
    tex = image_for(b, 'Charlie_Ringlets')
    h, w = tex.shape[:2]
    ids, bary, _ = raster(np.c_[uv * [w, h] - .5, np.zeros(len(uv))], faces, h, w)
    hit = ids >= 0
    z = np.zeros((h, w), np.float32)
    z[hit] = (bary[hit] * pos[faces[ids[hit]], 2]).sum(1)
    nearest = distance_transform_edt(~hit, return_indices=True, return_distances=False)
    rear = np.clip((-.012 - z[tuple(nearest)]) / .060, 0, 1)
    rear *= rear * (3 - 2 * rear)
    if nape:
        # Keep lateral locks and tips beside the face/neck at their source value.
        def ramp(low, high, value):
            u = np.clip((value - low) / (high - low), 0, 1)
            return u * u * (3 - 2 * u)
        for axis, weight in [(0, lambda x: 1 - ramp(.054, .093, abs(x))),
                             (1, lambda y: ramp(1.405, 1.428, y)),
                             (2, lambda z: ramp(.077, .110, -z))]:
            coord = np.zeros_like(z)
            coord[hit] = (bary[hit] * pos[faces[ids[hit]], axis]).sum(1)
            rear *= weight(coord[tuple(nearest)])
    # Lift illuminated strand planes more than their deep gaps.
    value = tex.astype(np.float32)
    value += gain * np.sqrt(value / 28) * rear[:, :, None]
    put_image(b, 'Charlie_Ringlets', np.clip(value + .5, 0, 255).astype(np.uint8))

if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('src')
    parser.add_argument('dst')
    parser.add_argument('--gain', type=float, default=13)
    parser.add_argument('--nape', action='store_true')
    args = parser.parse_args()
    b = GLB(args.src)
    apply(b, args.gain, args.nape)
    b.save(args.dst)
