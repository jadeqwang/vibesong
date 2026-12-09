"""Bun g: polish f. (1) round the crown: soft-clamp d's folded crest (and any crown hair) under a smooth dome
envelope, which removes the spike; (2) fill the crown-to-ball dip with thick swept locks laid under the same
envelope, so the profile outline is one curve; (3) flow-aligned UVs on the scalp + fold so they sample the clean
striped half of JadeBunHairStreak instead of the baked Hunyuan half (the light blotches).
usage: sculpt_g.py [key=value ...] -> out/hair_g.npz (+ out/src_g.npy)"""
import json, sys
from pathlib import Path
import numpy as np
import trimesh
from scipy.interpolate import PchipInterpolator
from scipy.ndimage import gaussian_filter1d
import scipy.sparse as sp
from scipy.sparse.linalg import lsqr
from scipy.sparse.csgraph import connected_components
from hair_geometry import unit, join, shellgrid

DEFAULT = dict(peak=1.660, mid=1.652, back=1.638, saddle=1.634, ball=1.640, w=.014, lat=4.0, widen=.3, fold_top=1.662, spike=1.675, fold_z0=-.015, nlocks=11, uvremap=1, lift=0.0, lift_y0=1.56,
               across=30.0, along=6.0, tw=3.0, knot_clamp=1)

def smooth(x):
    t = np.clip(x, 0, 1); return t * t * (3 - 2 * t)

def envelope(p):
    # sagittal dome height y0(z) (forward = +z): crown front .. peak .. saddle-free run .. ball top .. ball back
    zk = np.array([.10, .06, .02, -.01, -.035, -.06, -.08, -.10, -.13, -.17])
    yk = np.array([1.612, 1.640, p['peak'] - .003, p['peak'], p['mid'], p['back'], p['saddle'], p['ball'], 1.628, 1.585])
    f = PchipInterpolator(zk[::-1], yk[::-1], extrapolate=True)
    return lambda x, z: f(np.clip(z, -.17, .10)) - p['lat'] * x ** 2

def clamp(V, sel, env, w):
    y = V[:, 1]; e = env(V[:, 0], V[:, 2]); d = y - (e - w)
    m = sel & (d > 0)
    y2 = y.copy(); y2[m] = e[m] - w + w * np.tanh(d[m] / w)
    return y2, m

def remesh_normals(h, moved):
    mesh = trimesh.Trimesh(h['V'], h['F'], process=False)
    n = mesh.vertex_normals[moved].copy()
    n *= np.sign((n * h['N'][moved]).sum(1, keepdims=True) + 1e-10)
    h['N'][moved] = n
    h['flow'][moved] = unit(h['flow'][moved] - n * (n * h['flow'][moved]).sum(1, keepdims=True))

def top_locks(h, env, p, rng):
    """Thick swept locks from the crown back into the front-top of the knot, filling the dip under the envelope."""
    scalp = trimesh.Trimesh(h['V'], h['F'], process=False)
    n = int(p['nlocks']); out = None
    u = np.linspace(0, 1, 72); phi = np.arange(14) * 2 * np.pi / 14
    for i, x0 in enumerate(np.linspace(-.048, .048, n)):
        ph = i * 2.17
        z = .035 - .125 * u                          # crown (z=+.035) back to the knot front-top (z=-.09)
        x = x0 * (1 - .45 * smooth(u)) + .004 * np.sin(np.pi * u * 1.5 + ph)
        top = env(x, z) - .0025 - .002 * (1 + np.sin(ph)) / 2
        # supporting hair surface straight below (first hit from above, ignoring the knot's upper loops at the back)
        org = np.c_[x, np.full_like(x, 1.80), z]
        loc, idx, _ = scalp.ray.intersects_location(org, np.tile([0, -1., 0], (len(u), 1)), multiple_hits=True)
        bot = np.full(len(u), np.nan)
        for j in range(len(u)):
            ys = loc[idx == j, 1]; ys = ys[ys < top[j] + .004]
            if len(ys): bot[j] = ys.max()
        ok = ~np.isnan(bot)
        bot = np.interp(u, u[ok], bot[ok]) if ok.any() else top - .004
        bot = np.minimum(bot, top - .003)
        # tuck: the last 20% dives into the knot
        dive = smooth((u - .80) / .20)
        cy = (top + bot) / 2 - .010 * dive; hy = np.maximum((top - bot) / 2, .0018) + .0012
        hy *= 1 - .55 * dive
        path = np.c_[x, cy, z]
        tan = unit(np.gradient(path, axis=0)); up = np.array([0, 1., 0])
        across = unit(np.cross(up, tan)); nrm = unit(np.cross(tan, across))
        fade = .05 + .95 * np.sin(np.pi * np.clip(u * 1.15, 0, 1)) ** .5
        width = (.0075 + .0025 * (1 + np.sin(ph * 1.3)) / 2) * fade
        rail = path[:, None] + width[:, None, None] * across[:, None] * np.cos(phi)[None, :, None] \
            + (hy * fade)[:, None, None] * nrm[:, None] * np.sin(phi)[None, :, None]
        uv = np.stack(np.broadcast_arrays(.73 + .14 * np.cos(phi)[None, :], (.10 + .78 * u)[:, None]), axis=-1)
        card = shellgrid(rail, np.gradient(rail, axis=0), uv); card['region'][:] = 1
        out = card if out is None else join(out, card)
    return out

def flow_uv(h, sel, p):
    """Per-triangle gradient least squares. Across coordinate t: d t / d(flow) = 0 (strong) and d t / d(across) = 1
    (weak), so iso-t lines (the texture's stripes) follow the strands. Along coordinate s: d s / d(flow) = 1.
    u = ping-pong of t into the striped right half [.5, 1] (no wrap seam)."""
    from scipy.sparse.linalg import spsolve
    F = h['F'][sel[h['F']].all(1)]
    ids = np.unique(F); remap = -np.ones(len(h['V']), int); remap[ids] = np.arange(len(ids)); nv = len(ids)
    P = h['V'][F]; Fi = remap[F]
    C = np.array([0., 1.556, -.106])
    o = h['flow'] * np.sign(((C - h['V']) * h['flow']).sum(1) + 1e-9)[:, None]
    fl = unit(o[F].sum(1))
    nrm = np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0]); A2 = np.linalg.norm(nrm, axis=1)
    ok = A2 > 1e-10; P, Fi, fl, nrm, A2 = P[ok], Fi[ok], fl[ok], nrm[ok], A2[ok]
    n = nrm / A2[:, None]
    fl = unit(fl - n * (fl * n).sum(1, keepdims=True)); bx = unit(np.cross(n, fl))
    # gradient basis: grad t = sum_i t_i (n x e_i) / A2, e_i = edge opposite vertex i
    E = [P[:, 2] - P[:, 1], P[:, 0] - P[:, 2], P[:, 1] - P[:, 0]]
    gb = [np.cross(n, e) / A2[:, None] for e in E]
    w = np.sqrt(A2 / 2)
    m = len(Fi); rows = np.repeat(np.arange(m), 3)
    def op(dirn, wt):
        vals = np.stack([(g * dirn).sum(1) for g in gb], 1) * (w * wt)[:, None]
        return sp.coo_matrix((vals.ravel(), (rows, Fi.ravel())), shape=(m, nv))
    reg = sp.identity(nv) * 1e-4
    At = sp.vstack([op(fl, p['tw']), op(bx, 1.0)]).tocsr(); bt = np.r_[np.zeros(m), w]
    As = sp.vstack([op(fl, 1.0), op(bx, .3)]).tocsr(); bs = np.r_[w, np.zeros(m)]
    t = spsolve((At.T @ At + reg).tocsc(), At.T @ bt)
    s_ = spsolve((As.T @ As + reg).tocsc(), As.T @ bs)
    tri = lambda q: 1 - np.abs(np.mod(q, 2) - 1)
    h['UV'][ids, 0] = .5 + .5 * tri(t * p['across'] * 2)
    h['UV'][ids, 1] = .05 + .9 * tri(s_ * p['along'])
    return nv

def drop_spike(h, src, sel, ymax):
    """Delete whole connected strand loops of `sel` that reach above ymax (the crown spike is one d fold loop)."""
    F = h['F']; n = len(h['V'])
    A = sp.coo_matrix((np.ones(len(F) * 2), (np.r_[F[:, 0], F[:, 1]], np.r_[F[:, 1], F[:, 2]])), shape=(n, n))
    _, lab = connected_components(A, directed=False)
    top = np.full(lab.max() + 1, -9.); np.maximum.at(top, lab, h['V'][:, 1])
    kill = sel & (top[lab] > ymax)
    keepf = ~kill[F].any(1)
    used = np.zeros(n, bool); used[F[keepf].ravel()] = True
    new = -np.ones(n, int); new[used] = np.arange(used.sum())
    h2 = {k: (new[F[keepf]] if k == 'F' else v[used]) for k, v in h.items()}
    return h2, src[used], int(kill.sum())

def make(p):
    h = dict(np.load('out/hair_f.npz')); src = np.load('out/src_f.npy')
    h = {k: v.copy() for k, v in h.items()}
    h, src, n_spike = drop_spike(h, src, src == 4, p['spike'])
    env = envelope(p); V = h['V']
    fold = src == 4
    # fold (d's upper crest loops): widen the upper part (fuller front crest) and scale its height above 1.60 so the
    # loops keep their shape but top out at fold_top instead of 1.670
    t = smooth((V[:, 1] - 1.60) / .05)
    V[fold, 0] *= 1 + p['widen'] * t[fold]
    fs = (p['fold_top'] - 1.60) / (V[fold, 1].max() - 1.60)
    up = fold & (V[:, 1] > 1.60); V[up, 1] = 1.60 + (V[up, 1] - 1.60) * fs
    # shoulders: stretch the crown's sides upward (continuous deformation, no gaps)
    sh = (src == 2) | (src == 3)
    ly = smooth((V[:, 1] - p['lift_y0']) / .05) * smooth((np.abs(V[:, 0]) - .01) / .05) * smooth((V[:, 2] + .09) / .04)
    V[sh, 1] += p['lift'] * ly[sh]
    # soft clamp of the scalp, side cards and the knot's top loops under the dome (fold excluded: keeps its loops)
    crown = ((src == 2) | (src == 3)) & (V[:, 2] > -.085)
    knot_top = (src == 0) & (V[:, 1] > 1.63) & (p['knot_clamp'] > 0)
    y2, moved = clamp(V, crown | knot_top, env, p['w'])
    V[:, 1] = y2
    # the fold's back half (behind the crown) also goes under the dome, blended so loops do not kink
    yf, mf = clamp(V, fold, env, p['w'])
    bw = smooth((p['fold_z0'] - V[:, 2]) / .025)
    V[fold, 1] = V[fold, 1] + (yf[fold] - V[fold, 1]) * bw[fold]
    moved = moved | fold | (sh & (ly > 0))
    remesh_normals(h, moved)
    locks = top_locks(h, env, p, None)
    n_uv = flow_uv(h, (src == 2) | (src == 4), p) if p['uvremap'] else 0
    h = join(h, locks); src = np.r_[src, np.full(len(locks['V']), 5)]
    return h, src, dict(uv_remapped_vertices=int(n_uv), lock_vertices=int(len(locks['V'])), clamped=int(moved.sum()),
                        spike_vertices_removed=n_spike, fold_scale=round(float(fs), 3))

if __name__ == '__main__':
    p = {**DEFAULT, **{s.split('=')[0]: float(s.split('=')[1]) for s in sys.argv[1:] if '=' in s}}
    out = next((s for s in sys.argv[1:] if s.endswith('.npz')), 'out/hair_g.npz')
    h, src, info = make(p)
    np.savez(out, **h); np.save(out.replace('.npz', '_src.npy'), src)
    Path(out.replace('.npz', '.json')).write_text(json.dumps(dict(params=p, **info), indent=1))
    print(info)
