# Hand landmarks on the rest mesh (MaxBody): palm normal, per-finger flexion axes, fingertip pad / tip points rigidly bound to the distal bones.
import numpy as np
FING = ('Index', 'Middle', 'Ring', 'Pinky', 'Thumb')
def analyse(r, side='Left', mesh='MaxBody'):
    P = r.M[mesh]['P']; pos = r.pos; H = {}
    h = pos[f'{side}Hand']; i1, p1, m1 = pos[f'{side}HandIndex1'], pos[f'{side}HandPinky1'], pos[f'{side}HandMiddle1']
    d = m1 - h; d /= np.linalg.norm(d); k = i1 - p1; n = np.cross(d, k); n /= np.linalg.norm(n)
    if np.dot(pos[f'{side}HandThumb3'] - h, n) < 0: n = -n                      # palmar side = the side the thumb sits on
    H['palm_n'] = n; H['dir'] = d; H['palm_c'] = h + 0.55 * (m1 - h) + 0.0 * n
    for f in FING:
        b = [f'{side}Hand{f}{k}' for k in (1, 2, 3)]
        dist = b[2]; vi = r.bone_verts(mesh, dist, 0.6); X = P[vi]
        dd = pos[b[2]] - pos[b[1]]; dd /= np.linalg.norm(dd)
        t = (X - pos[b[2]]) @ dd; tip = X[np.argmax(t)]
        nn = n if f != 'Thumb' else np.cross(dd, np.cross(n, dd))
        # pad: distal verts 45-85 % along, most palmar (for the thumb: the side facing the fingers)
        if f == 'Thumb':
            nn = (pos[f'{side}HandIndex1'] - pos[b[2]]); nn -= (nn @ dd) * dd; nn /= np.linalg.norm(nn)
        sel = (t > 0.45 * t.max()) & (t < 0.85 * t.max()); Y = X[sel]; s = (Y - pos[b[2]]) @ nn
        pad = Y[np.argsort(-s)[:6]].mean(0)
        axes = []
        for k in range(3):
            a0 = pos[b[k]]; a1 = pos[b[k + 1]] if k < 2 else tip; fd = a1 - a0; fd /= np.linalg.norm(fd)
            ax = np.cross(fd, nn); ax /= np.linalg.norm(ax); axes.append(ax)
        H[f] = dict(bones=b, tip=tip, pad=pad, axes=axes, padn=nn)
    return H
