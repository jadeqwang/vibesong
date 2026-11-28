"""fret_hold: derive fretboard geometry from guitar prop GLBs -> bakeoff/common/fret/guitars.json (engine-neutral, reusable).

usage: .venv/bin/python bakeoff/common/tools/fret_geom.py [props_dir] [out_json]
Per guitar (file stem): nut_x / bridge_x / scale from the string meshes (material 'chrome' boxes that run bridge->nut), string
centres y + top z (numbered 6 = low E on the +Y bass edge .. 1), fretboard box (material 'rosewood_board': top z, half widths at
the body end and at the nut), neck back z (material '*neck*'). The models have no fret wires: frets are equal-tempered from the
string scale length (fretlib.frets_x). Guitar frame = prop local (+X to the headstock, +Y bass side, +Z out of the top).
"""
import sys, os, json
import numpy as np
sys.path.insert(0, os.path.dirname(__file__))
from fretlib import Glb


def prims(path):
    g = Glb(path); out = {}
    for m in g.j['meshes']:
        for p in m['primitives']:
            nm = g.j['materials'][p['material']]['name']
            out.setdefault(nm, []).append((g.acc(p['attributes']['POSITION']).astype(float), g.acc(p['indices']).astype(int)))
    return {k: (np.concatenate([a for a, _ in v]), v[0][1]) for k, v in out.items()}


def components(P, I):
    T = I.reshape(-1, 3); par = list(range(len(P)))
    def f(a):
        while par[a] != a: par[a] = par[par[a]]; a = par[a]
        return a
    for t in T:
        for k in (1, 2):
            a, b = f(t[0]), f(t[k])
            if a != b: par[a] = b
    r = np.array([f(i) for i in range(len(P))])
    return [P[r == c] for c in np.unique(r)]


def guitar(path):
    pr = prims(path)
    board = pr['rosewood_board'][0]
    neck = [v for k, v in pr.items() if 'neck' in k][0][0]
    # strings: chrome components longer than 0.4 m along x
    comps = [Q for Q in components(*pr['chrome']) if np.ptp(Q[:, 0]) > 0.4]
    x0 = float(np.median([Q[:, 0].min() for Q in comps])); x1 = float(np.median([Q[:, 0].max() for Q in comps]))
    ys = np.array([0.5 * (Q[:, 1].min() + Q[:, 1].max()) for Q in comps]); ztop = np.array([Q[:, 2].max() for Q in comps])
    # merge the box faces of one string (centres within 3 mm)
    order = np.argsort(ys); groups = []
    for i in order:
        if groups and abs(ys[i] - np.mean([ys[k] for k in groups[-1]])) < 0.003: groups[-1].append(i)
        else: groups.append([i])
    strings = []
    for gi in groups:
        ylo = min(comps[k][:, 1].min() for k in gi); yhi = max(comps[k][:, 1].max() for k in gi)
        strings.append({'y': round(0.5 * (ylo + yhi), 5), 'z_top': round(float(max(ztop[k] for k in gi)), 5), 'r': round(0.5 * (yhi - ylo), 5)})
    assert len(strings) == 6, (path, len(strings))
    strings.sort(key=lambda s: -s['y'])          # +Y (bass) first -> string 6
    S = {str(6 - i): s for i, s in enumerate(strings)}
    bx0 = float(board[:, 0].min()); bx1 = float(board[:, 0].max())
    def hw_at(x):
        Q = board[np.abs(board[:, 0] - x) < 1e-3]; return float(np.abs(Q[:, 1]).max())
    nx = neck[(neck[:, 0] > bx0 + 0.01) & (neck[:, 0] < x1 - 0.01)]
    return {'source': os.path.basename(path), 'nut_x': round(x1, 5), 'bridge_x': round(x0, 5), 'scale': round(x1 - x0, 5),
            'strings': S,
            'board': {'z_top': round(float(board[:, 2].max()), 5), 'x_body': round(bx0, 5), 'half_w_body': round(hw_at(bx0), 5),
                      'half_w_nut': round(hw_at(bx1), 5)},
            'neck': {'z_back': round(float(neck[:, 2].min()), 5), 'round': 0.004,
                     'note': 'neck = tapered box (board width) from z_back to board.z_top; back edges rounded by `round` in the sdf'}}


if __name__ == '__main__':
    props = sys.argv[1] if len(sys.argv) > 1 else 'bakeoff/common/props'
    out = sys.argv[2] if len(sys.argv) > 2 else 'bakeoff/common/fret/guitars.json'
    doc = {'_doc': __doc__.strip().splitlines()[0], 'frame': '+X headstock, +Y bass side, +Z top; metres; strings 6 (low E) .. 1'}
    for f in sorted(os.listdir(props)):
        if f.endswith('.glb'):
            doc[f[:-4]] = guitar(os.path.join(props, f))
    json.dump(doc, open(out, 'w'), indent=1)
    print(json.dumps(doc, indent=1))
