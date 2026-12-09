"""Give the covered waist proxy clearance under the front jeans during strumming."""
import numpy as np


def waist_relief(v, scale=.003):
    # The four implicated faces lie around a seam spanning two coarse vertex rings.
    x, y, z = v.T
    r2 = ((x + .023) / .052) ** 2 + ((y - .817) / .054) ** 2
    w = np.clip(1 - r2, 0., 1.)
    front = np.clip((z - .045) / .025, 0., 1.)
    # C1 compact weight with a flat tangent at both boundaries.
    return -scale * w * w * (3 - 2*w) * front * front * (3 - 2*front)


def apply_waistband(glb):
    mesh = next(m for m in glb.J['meshes'] if m['name'] == 'CharlieBody')
    prim = next(p for p in mesh['primitives']
                if glb.J['materials'][p['material']]['name'] == 'Charlie_Charcoal_Proxy')
    attrs = prim['attributes']
    v = glb.get(attrs['POSITION']).astype(float)
    faces = glb.get(prim['indices']).reshape(-1, 3)
    keep = np.zeros(len(v), dtype=bool)
    keep[faces] = True
    dz = np.where(keep, waist_relief(v), 0.)
    move = np.abs(dz) > 1.e-8
    out = v.copy()
    out[move, 2] += dz[move]
    glb.put(attrs['POSITION'], out)

    # Transport the normals of this slightly compressed patch by its Jacobian.
    # The rest of this shared accessor includes the visible skin and stays exact.
    n = glb.get(attrs['NORMAL']).astype(float)
    step = .00001
    partial = []
    for axis in range(3):
        dv = np.zeros(3)
        dv[axis] = step
        partial.append((waist_relief(v[move] + dv) - waist_relief(v[move] - dv)) / (2 * step))
    nx, ny, nz = n[move].T
    nz = nz / (1 + partial[2])
    adjusted = np.stack((nx - partial[0] * nz, ny - partial[1] * nz, nz), axis=1)
    n[move] = adjusted / np.maximum(np.linalg.norm(adjusted, axis=1, keepdims=True), 1.e-12)
    glb.put(attrs['NORMAL'], n)
    return dict(vertices=int(move.sum()), max_inset_mm=round(float(-1000*dz.min()), 3))
