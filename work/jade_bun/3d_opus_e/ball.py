"""Bun e: a round messy ball. d's seated Hunyuan strand surface is remapped radially onto a target ellipsoid (local relief, folds
and strand flow kept; flow/normals carried by the map's Jacobian), a closed inset core fills it, and loose wrap loops give the
back a twisted-knot read. Scalp, locks, under-shell and nape are d's unchanged.
usage: ball.py OUT.npz [key=value ...]   (also writes OUT_knot.json for fit_c2)"""
import sys, json, numpy as np, trimesh
from scipy.ndimage import gaussian_filter
from scipy.interpolate import RegularGridInterpolator
from hair_geometry import join, subset, shellgrid, lifted_loop, unit

P = dict(cy=1.590, cz=-.118, rx=.057, ry=.057, rz=.054, rot=0., noise=.05, thick=.8, seed=3, loops=1, inset=.004, lift=0.,
         squash_low=0., crown=1., ch=.024)
for a in sys.argv[2:]:
    k, v = a.split('='); P[k] = float(v)
C1 = np.array([0, P['cy'], P['cz']])

d = np.load('out/hair_d.npz'); d = {k: d[k] for k in d.files}
start = np.flatnonzero(d['region'] == 4)[0]; ncore = 86 * 120
F = d['F']
base = subset(d, F[(d['region'][F] != 4).all(1)])
sf = F[(F >= start + ncore).all(1)]
strands = subset(d, sf)
V0 = strands['V']; C0 = (np.percentile(V0, 3, 0) + np.percentile(V0, 97, 0)) / 2

def rx(a):
    a = np.radians(a); c, s = np.cos(a), np.sin(a); return np.array([[1, 0, 0], [0, c, -s], [0, s, c]])
ROT = rx(P['rot'])

# directional envelope of the strand surface (p92 radius per lat-long bin, smoothed, holes filled)
NT, NP = 36, 72
def sph(u):
    th = np.arccos(np.clip(u[:, 1], -1, 1)); ph = np.arctan2(u[:, 2], u[:, 0]); return th, ph
dd = (V0 - C0) @ ROT.T; r = np.linalg.norm(dd, axis=1); th, ph = sph(dd / r[:, None])
it = np.clip((th / np.pi * NT).astype(int), 0, NT - 1); ip = ((ph + np.pi) / (2 * np.pi) * NP).astype(int) % NP
env = np.full((NT, NP), np.nan)
for i in range(NT):
    for j in range(NP):
        m = (it == i) & (ip == j)
        if m.sum() > 3: env[i, j] = np.percentile(r[m], 92)
w = np.isfinite(env).astype(float); e0 = np.nan_to_num(env)
for _ in range(6):   # fill holes by repeated normalised blur
    num = gaussian_filter(e0 * w, (1.5, 1.5), mode=('nearest', 'wrap')); den = gaussian_filter(w, (1.5, 1.5), mode=('nearest', 'wrap'))
    fill = num / np.maximum(den, 1e-9); e0 = np.where(w > 0, e0, fill); w = np.maximum(w, (den > 1e-3).astype(float))
env = gaussian_filter(e0, (1.2, 1.2), mode=('nearest', 'wrap'))
tg = (np.arange(NT) + .5) / NT * np.pi; pg = (np.arange(NP + 2) - .5) / NP * 2 * np.pi - np.pi
envw = np.concatenate([env[:, -1:], env, env[:, :1]], 1)
ENV = RegularGridInterpolator((tg, pg), envw, bounds_error=False, fill_value=None)

rng = np.random.default_rng(int(P['seed'])); waves = [(unit(rng.normal(size=3)), rng.uniform(2, 4.5), rng.uniform(0, 6.3)) for _ in range(6)]
def target_r(u):   # u: unit dirs in the world frame
    q = u / np.array([P['rx'], P['ry'], P['rz']]); R = 1 / np.linalg.norm(q, axis=1)
    n = sum(np.sin(f * (u @ a) + p) for a, f, p in waves) / np.sqrt(len(waves))
    low = np.clip(-u[:, 1], 0, 1) * np.clip(u[:, 2] + .3, 0, 1)   # underside facing the nape
    return R * (1 + P['noise'] * n) * (1 - P['squash_low'] * low)

def remap(v):
    q = (v - C0) @ ROT.T; r = np.linalg.norm(q, axis=1); u = q / r[:, None]; th, ph = sph(u)
    e = ENV(np.c_[th, ph]); uw = u                       # ROT turns the knot's whorl; the ball frame is the world frame
    R = target_r(uw); rad = R + P['thick'] * (r - e)
    out = C1 + uw * rad[:, None]
    out[:, 1] += P['lift'] * np.clip(uw[:, 1], 0, 1) ** 2 * R
    return out

new = remap(V0); eps = 1e-6
jac = np.stack([(remap(V0 + eps * e) - remap(V0 - eps * e)) / (2 * eps) for e in np.eye(3)], axis=-1)
strands['V'] = new; strands['flow'] = unit(np.einsum('nij,nj->ni', jac, strands['flow']))
strands['N'] = unit(np.linalg.solve(jac.transpose(0, 2, 1), strands['N'][:, :, None])[:, :, 0])

# closed core: target ellipsoid inset under the strands (lat-long grid, poles collapsed)
nt, nph = 86, 120; t = np.linspace(0, np.pi, nt)[:, None]; phs = np.arange(nph) * 2 * np.pi / nph
u = np.stack(np.broadcast_arrays(np.sin(t) * np.cos(phs), np.cos(t), np.sin(t) * np.sin(phs)), -1).reshape(-1, 3)
core = (C1 + u * (target_r(u) - P['inset'])[:, None]).reshape(nt, nph, 3)
core[0] = core[0].mean(0); core[-1] = core[-1].mean(0)
tang = np.gradient(core, axis=0) + .32 * (np.roll(core, -1, axis=1) - np.roll(core, 1, axis=1))
uv = np.stack(np.broadcast_arrays(.72 + .16 * np.cos(3 * phs[None] - 3 * t), .12 + .78 * t / np.pi), axis=-1)
corem = shellgrid(core, tang, uv)
for k in ('UV', 'flow'): corem[k] = corem[k].astype(float)

out = join(base, corem); out = join(out, strands)
# loose wrap loops over the ball: arcs swirling round the back-facing pole (twisted-knot read) + crown flyaway loops
if P['loops'] > 0:
    size = np.array([P['rx'], P['ry'], P['rz']])
    pole = unit(np.array([0, .45, -1.]))                     # visible swirl centre from the back camera (slightly up)
    e1 = unit(np.cross(pole, [1, 0, 0])); e2 = np.cross(pole, e1)
    specs = [  # (start angle, sweep, polar from pole start->end (deg), lift (x R), width, thick)
        (0, 230, (25, 70), .06, .0085, .0035), (120, 220, (30, 80), .05, .0080, .0032), (240, 200, (20, 65), .07, .0075, .0030),
        (60, 160, (55, 105), .05, .0070, .0028), (200, 150, (60, 110), .04, .0065, .0026), (300, 120, (10, 45), .08, .0060, .0024)]
    for a0, sw, (p0, p1), lift, wd, tk in specs:
        s = np.linspace(0, 1, 9); az = np.radians(a0 + sw * s); po = np.radians(p0 + (p1 - p0) * s)
        dirs = np.cos(po)[:, None] * pole + np.sin(po)[:, None] * (np.cos(az)[:, None] * e1 + np.sin(az)[:, None] * e2)
        rr = target_r(dirs) * (1 + lift * np.sin(np.pi * s) ** .8 - .10 * (1 - np.sin(np.pi * s) ** .5))
        g = dirs * rr[:, None] * 1000
        out = join(out, lifted_loop(C1, size, g, wd, tk))
if P['crown'] > 0:   # loose loops arching off the top of the ball: the messy mound that peeks over the crown from the front
    size = np.array([P['rx'], P['ry'], P['rz']]); R = P['ry']; hh = P['ch']
    for (x0, z0), (xa, za, ha), (x1, z1), wd, tk in [
        ((-.030, .020), (-.012, .030, 1.0), (.010, .010), .0060, .0026), ((.005, .028), (.022, .020, .8), (.035, -.005), .0055, .0024),
        ((-.040, -.010), (-.030, .012, .65), (-.010, .025), .0050, .0022), ((.015, .030), (-.004, .042, .55), (-.022, .022), .0048, .0022),
        ((.030, .015), (.040, -.004, .5), (.030, -.030), .0045, .0020)]:
        pts = []
        for x, z, lift in [(x0, z0, 0), ((x0 + xa) / 2, (z0 + za) / 2, .6 * ha), (xa, za, ha), ((xa + x1) / 2, (za + z1) / 2, .6 * ha), (x1, z1, 0)]:
            dirn = unit(np.array([x, np.sqrt(max(R * R - x * x - z * z, 1e-6)), z])); y = target_r(dirn[None])[0] * dirn
            pts.append(y * (.93 if lift == 0 else 1) + [0, hh * lift, 0])
        out = join(out, lifted_loop(C1, size, np.array(pts) * 1000, wd, tk))
out['region'] = out['region'].astype(np.int64)
for k in ('V', 'N', 'UV', 'flow'): out[k] = out[k].astype(np.float64)
np.savez(sys.argv[1], **out)
json.dump(dict(tilt=0., cx=0., cy=P['cy'], cz=P['cz'], params=P), open(sys.argv[1].replace('.npz', '_knot.json'), 'w'))
print('saved', sys.argv[1], 'verts', len(out['V']), 'strands', len(V0), 'C0', C0.round(3), 'env r range', env.min().round(3), env.max().round(3))
