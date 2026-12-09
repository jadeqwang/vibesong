"""Bun c: a readable twisted knot. Two-ply rope (two tapered hair tubes twisted round each other) coiled into a dome
that sits on the upper back of the head; the old bun (region 2) is pulled into its core / crown junction.
All positions bind-space metres. usage: knot.py IN.npz OUT.npz [key=value ...]  (see P)"""
import sys, json, numpy as np, trimesh

P = dict(cx=0.0, cy=1.578, cz=-0.090,     # base centre of the coil (on the scalp-hair surface)
         tilt=38.,                        # axis angle above -z (deg): 0 = straight back, 90 = straight up
         R=0.056, turns=2.15, inner=0.20,  # outer coil radius, number of turns, inner radius as fraction of R
         rope=0.021, rope_in=0.012,        # rope radius outer / inner end
         dome=0.050, sink=0.006,           # dome height (outward along the axis) at the centre; outer turn sunk into the hair
         twist=0.055,                      # ply twist period (m of rope length)
         squash=1.0,                       # >1 widens the coil sideways (x), <1 narrows
         old_s=0.62, old_dy=-0.018, old_dz=-0.020, old_keep_front=1.0, drop_old=0, wrap=0, wz=0.05, nape=0, trim=0, drape=0, patch=0, nape_cut=0, anchor=None, cup=0, lockz=1, core=0, renorm=0,
         seed=7)

def frame(axis):
    a = axis / np.linalg.norm(axis); e1 = np.array([1., 0, 0]); e1 -= a * (a @ e1); e1 /= np.linalg.norm(e1)
    return a, e1, np.cross(a, e1)

def coil(p, surf=None):
    t = np.radians(p['tilt']); a, e1, e2 = frame(np.array([0., np.sin(t), -np.cos(t)])); C = np.array([p['cx'], p['cy'], p['cz']])
    n = 900; th = np.linspace(0, 2 * np.pi * p['turns'], n); f = th / th[-1]
    rho = p['R'] * (1 - (1 - p['inner']) * f)
    hgt = p['dome'] * np.sqrt(np.clip(1 - (rho / p['R']) ** 2, 0, 1)) ** .8 + p['rope'] * (1 - .35 * f) - p['sink']
    rr = p['rope'] + (p['rope_in'] - p['rope']) * f ** .8
    # taper both ends into the mass: the outer start dives into the scalp hair, the inner end into the centre
    rr = rr * np.clip(th / 1.6, .08, 1) ** .7 * np.clip((th[-1] - th) / 1.4, .2, 1) ** .6
    hgt = hgt - p.get('dive', 0.) * p['rope'] * np.clip(1 - th / 1.6, 0, 1) ** 1.5
    plane = C + (rho * np.cos(th) * p['squash'])[:, None] * e1 + (rho * np.sin(th))[:, None] * e2
    if p.get('cup', 0) > 0:   # bend the coil base round the head (sphere radius cup_r): outer turns wrap down onto the scalp
        re = np.linalg.norm(plane - C, axis=1); Rh = p.get('cup_r', .10)
        hgt = hgt - p['cup'] * (Rh - np.sqrt(np.clip(Rh ** 2 - re ** 2, 0, None)))
    if surf is not None and p.get('drape', 0) > 0:   # drape: measure the scalp height along the axis under every coil point; the coil rests on it
        loc, ri, _ = surf.ray.intersects_location(plane + a * .15, np.tile(-a, (len(plane), 1)), multiple_hits=False)
        sh = np.full(len(plane), np.nan); sh[ri] = (loc - C) @ a
        ok = ~np.isnan(sh); sh = np.interp(np.arange(len(sh)), np.where(ok)[0], sh[ok]) if ok.any() else np.zeros(len(sh))
        from scipy.ndimage import gaussian_filter1d
        sh = gaussian_filter1d(sh, 12)
        # outer turns follow the scalp; the dome adds on top, never letting an inner turn sink below the scalp
        hgt = np.maximum(sh + hgt, sh + rr * .7) if p.get('drape_mode', 0) == 0 else sh + hgt
    cen = plane + hgt[:, None] * a
    if surf is not None and p.get('rest', None) is not None:  # slide along the axis to rest
        from scipy.spatial import cKDTree
        tree = cKDTree(surf.vertices[np.unique(surf.faces)]); outer = slice(int(len(cen) * .10), int(len(cen) * .45))
        for _ in range(40):
            dd, _ = tree.query(cen[outer]); gap = (dd - rr[outer]).min()
            if abs(gap + p['rest']) < .001: break
            cen = cen - a * (gap + p['rest']) * .7
    return cen, rr, a

def tube(cen, rad, ring=20, u0=.74, du=.18, vscale=1.):
    """closed tube around a centreline with per-point radius; returns V, F, UV, flow"""
    T = np.gradient(cen, axis=0); T /= np.linalg.norm(T, axis=1)[:, None]
    # parallel-transport frame
    N = np.zeros_like(T); ref = np.cross(T[0], [0, 1., 0]); N[0] = ref / np.linalg.norm(ref)
    for i in range(1, len(T)):
        v = N[i - 1] - T[i] * (T[i] @ N[i - 1]); N[i] = v / np.linalg.norm(v)
    B = np.cross(T, N); phi = 2 * np.pi * np.arange(ring) / ring
    V = cen[:, None] + rad[:, None, None] * (np.cos(phi)[None, :, None] * N[:, None] + np.sin(phi)[None, :, None] * B[:, None])
    m = len(cen); F = []
    for i in range(m - 1):
        for j in range(ring):
            a = i * ring + j; b = i * ring + (j + 1) % ring; F += [[a, b, a + ring], [b, b + ring, a + ring]]
    for j in range(1, ring - 1): F += [[0, j + 1, j], [(m - 1) * ring, (m - 1) * ring + j, (m - 1) * ring + j + 1]]
    s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(cen, axis=0), axis=1))]
    UV = np.stack([np.broadcast_to(u0 + du * np.cos(phi)[None], (m, ring)), np.broadcast_to(((.05 + s * vscale) % .9)[:, None], (m, ring))], -1)
    flow = np.broadcast_to(T[:, None], (m, ring, 3))
    return V.reshape(-1, 3), np.array(F), UV.reshape(-1, 2), flow.reshape(-1, 3)

def plies(cen, rr, twist):
    """two plies twisted round the rope centreline: each ply radius .58 rr, centre offset .46 rr"""
    T = np.gradient(cen, axis=0); T /= np.linalg.norm(T, axis=1)[:, None]
    N = np.zeros_like(T); ref = np.cross(T[0], [0, 1., 0]); N[0] = ref / np.linalg.norm(ref)
    for i in range(1, len(T)):
        v = N[i - 1] - T[i] * (T[i] @ N[i - 1]); N[i] = v / np.linalg.norm(v)
    B = np.cross(T, N); s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(cen, axis=0), axis=1))]; out = []
    for k in range(2):
        ang = 2 * np.pi * s / twist + np.pi * k
        c = cen + (.46 * rr)[:, None] * (np.cos(ang)[:, None] * N + np.sin(ang)[:, None] * B)
        out.append((c, .60 * rr))
    return out

def build(h, p):
    h = {k: h[k].copy() for k in h}
    src_V = h['V'].copy()
    surf = None
    if p.get('drape', 0) > 0:
        fr = h['region'][h['F'][:, 0]]; Fs = h['F'][(fr == 1) | (fr == 3)]
        surf = trimesh.Trimesh(h['V'], Fs, process=False)
    if p.get('rest', None) is not None or p.get('anchor', None) is not None:   # rest on the skull + under-shell thickness (not on loose card tips)
        sys.path.insert(0, '.'); from lib3d import GLB, CORE, load_mesh
        g = GLB(CORE); BV, BF = load_mesh(g, 'Body'); hm = trimesh.Trimesh(BV, BF[BV[BF][:, :, 1].min(1) > 1.45], process=False)
        sm = hm.subdivide().subdivide(); surf = trimesh.Trimesh(sm.vertices + sm.vertex_normals * p.get('patch', .015), sm.faces, process=False)
    if p.get('anchor', None) is not None:   # seat the knot on the skull: ray from the head centre at elevation `anchor` deg (0 = straight back)
        sys.path.insert(0, '.'); from lib3d import GLB, CORE, load_mesh
        g = GLB(CORE); BV, BF = load_mesh(g, 'Body'); hm = trimesh.Trimesh(BV, BF[BV[BF][:, :, 1].min(1) > 1.45], process=False)
        t = np.radians(p['anchor']); dvec = np.array([0, np.sin(t), -np.cos(t)]); O = np.array([0, p.get('hcy', 1.52), p.get('hcz', 0.0)])
        loc, _, _ = hm.ray.intersects_location([O], [dvec]); hit = loc[np.argmax((loc - O) @ dvec)]
        p['cx'], p['cy'], p['cz'] = float(hit[0]), float(hit[1]), float(hit[2]); p['tilt'] = p['anchor'] + p.get('tilt_off', 0.)
    cen, rr, a = coil(p, surf); C = np.array([p['cx'], p['cy'], p['cz']])
    # old bun -> core: scale towards the knot centre (well inside the coil) and drop/push back
    r2 = h['region'] == 2; core = C + a * (p['dome'] * .45)
    V = h['V']; ob = V[r2]
    # keep the forward crown junction (front peak) more, compress the rear mass fully
    w = np.clip((ob[:, 2] + .085) / .05, 0, 1) * p['old_keep_front']    # 1 at z >= -.035 (front of the bun), 0 behind -.085
    s = p['old_s'] + (1 - p['old_s']) * w * .55
    new = core + (ob - ob.mean(0)) * s[:, None] + np.array([0, p['old_dy'], p['old_dz']]) * (1 - w)[:, None]
    V[r2] = new; h['V'] = V
    if p.get('wrap', 0) > 0:   # pull the posterior-upper scalp shell (strands that rose into the old bun) taut onto the head

        sys.path.insert(0, '.'); from lib3d import GLB, CORE, load_mesh
        d = np.load('out/hair_sd_b.npy'); r1 = h['region'] == 1
        w = np.clip((-V[:, 2] - p['wz']) / .03, 0, 1) * np.clip((V[:, 1] - 1.50) / .04, 0, 1)
        cand = r1 & (w > 0) & (d > p['wrap'])
        if cand.any():
            g = GLB(CORE); BV, BF = load_mesh(g, 'Body'); BF = BF[BV[BF][:, :, 1].min(1) > 1.25]
            cp, dist, _ = trimesh.proximity.closest_point(trimesh.Trimesh(BV, BF, process=False), V[cand])
            dn = p['wrap'] + p.get('wsoft', .25) * (d[cand] - p['wrap'])          # soft clamp
            tgt = cp + (V[cand] - cp) * (dn / np.maximum(dist, 1e-6))[:, None]
            V[cand] = V[cand] + (tgt - V[cand]) * w[cand, None]
        h['V'] = V
    if p.get('lockz', 1) != 1:   # narrow the side locks' depth (z) round their per-height median; frontal width (x) kept
        m = (h['region'] == 3) & (np.abs(V[:, 0]) > .045) & (V[:, 1] < 1.50) & (V[:, 2] > -.03)
        for sd in (-1, 1):
            ms = m & (np.sign(V[:, 0]) == sd); yb = np.round(V[ms, 1] / .01).astype(int); zc = np.zeros(ms.sum())
            for b in np.unique(yb): zc[yb == b] = np.median(V[ms, 2][yb == b])
            w = np.clip((1.50 - V[ms, 1]) / .03, 0, 1)            # fade in below the temple
            V[np.where(ms)[0], 2] = zc + (V[ms, 2] - zc) * (1 - (1 - p['lockz']) * w)
        h['V'] = V
    if p.get('nape_cut', 0) > 0:   # clean nape: remove the centre-back cards hanging below the hairline (y < nape_cut)
        m = (h['region'] == 3) & (V[:, 2] < -.02) & (np.abs(V[:, 0]) < .065) & (V[:, 1] < p['nape_cut'])
        kf = ~m[h['F']].any(1); print('nape faces cut', int((~kf).sum())); h['F'] = h['F'][kf]
    if p.get('nape', 0) > 0:   # tidy nape: shorten the hanging centre-back cards to short wisps lying on the neck
        y0 = 1.452; m = (h['region'] == 3) & (V[:, 2] < -.02) & (np.abs(V[:, 0]) < .065) & (V[:, 1] < y0)
        w = np.clip((y0 - V[m, 1]) / .012, 0, 1); q = V[m].copy()
        q[:, 1] = y0 - p['nape'] * (y0 - q[:, 1])
        sys.path.insert(0, '.'); from lib3d import GLB, CORE, load_mesh
        g = GLB(CORE); BV, BF = load_mesh(g, 'Body'); BF = BF[BV[BF][:, :, 1].min(1) > 1.25]
        cp, dist, tri = trimesh.proximity.closest_point(trimesh.Trimesh(BV, BF, process=False), q)
        dn = np.minimum(dist, .007 + .2 * np.maximum(dist - .007, 0)); q2 = cp + (q - cp) * (dn / np.maximum(dist, 1e-6))[:, None]
        V[m] = V[m] + (q2 - V[m]) * w[:, None]; h['V'] = V
    if p.get('trim', 0) > 0:   # drop scalp-shell card tips that still point at the old bun (> trim m off the skull, posterior-upper)
        sys.path.insert(0, '.'); from lib3d import GLB, CORE, load_mesh
        g = GLB(CORE); BV, BF = load_mesh(g, 'Body'); BF = BF[BV[BF][:, :, 1].min(1) > 1.25]
        zone = np.where((h['region'] == 1) & (V[:, 2] < -.03) & (V[:, 1] > 1.55))[0]
        _, dz, _ = trimesh.proximity.closest_point(trimesh.Trimesh(BV, BF, process=False), V[zone])
        bad = np.zeros(len(V), bool); bad[zone[dz > p['trim']]] = True
        kf = ~bad[h['F']].any(1); print('trim faces', int((~kf).sum())); h['F'] = h['F'][kf]
    if p.get('patch', 0) > 0:   # hair under-shell: skull offset by `patch` m over the crown-back (closes the hole the old bun left)
        sys.path.insert(0, '.'); from lib3d import GLB, CORE, load_mesh
        g = GLB(CORE); BV, BF = load_mesh(g, 'Body'); hm = trimesh.Trimesh(BV, BF, process=False)
        cz_ = BV[BF].mean(1); sel = (cz_[:, 1] > 1.47) & (cz_[:, 2] < .03)
        sub = trimesh.Trimesh(BV, BF[sel], process=False); sub.merge_vertices(); sub.remove_unreferenced_vertices()
        n_ = sub.vertex_normals; pv = sub.vertices + n_ * p['patch']
        tgt = np.array([p['cx'], p['cy'], p['cz']]); fl = tgt - pv; fl -= n_ * (fl * n_).sum(1)[:, None]; fl /= np.maximum(np.linalg.norm(fl, axis=1)[:, None], 1e-9)
        uvp = np.c_[.55 + .4 * ((pv[:, 0] + .12) / .24).clip(0, 1), .1 + .8 * ((pv[:, 1] - 1.45) / .25).clip(0, 1)]
        off = len(h['V']); h['F'] = np.vstack([h['F'], sub.faces + off])
        for key, val in [('V', pv), ('N', n_), ('UV', uvp), ('flow', fl), ('region', np.full(len(pv), int(p.get('patch_region', 1))))]:
            h[key] = np.concatenate([h[key], val])
        V = h['V']
    if p.get('drop_old', 0) > 0:   # remove the old bun faces (vertices stay, unreferenced)
        h['F'] = h['F'][~(h['region'][h['F']] == 2).any(1)]   # any face touching an old-bun vertex (junction faces too)
    for (c, r) in plies(cen, rr, p['twist']):
        v, f, uv, fl = tube(c, r, vscale=2.2)
        mesh = trimesh.Trimesh(v, f, process=False)
        if mesh.volume < 0: f = f[:, ::-1]; mesh = trimesh.Trimesh(v, f, process=False)
        off = len(h['V']); h['F'] = np.vstack([h['F'], f + off])
        for key, val in [('V', v), ('N', mesh.vertex_normals), ('UV', uv), ('flow', fl), ('region', np.full(len(v), 4))]:
            h[key] = np.concatenate([h[key], val])
    if p.get('core', 0) > 0:   # hair core filling the coil: convex hull of the coil centreline (tail excluded), shrunk by core*rope
        body = cen[int(len(cen) * .12):]; hull = trimesh.convex.convex_hull(body)
        hull = hull.subdivide().subdivide(); cc = body.mean(0)
        vn = hull.vertex_normals; hv = hull.vertices - vn * p['core'] * p['rope']
        hv = cc + (hv - cc) * 1.0; hm_ = trimesh.Trimesh(hv, hull.faces, process=False)
        rel = hv - cc; ax = rel @ a; ang_ = np.arctan2(rel @ np.cross(a, [1., 0, 0]), rel @ [1., 0, 0])
        fl = np.cross(a, rel); fl -= hm_.vertex_normals * (fl * hm_.vertex_normals).sum(1)[:, None]; fl /= np.maximum(np.linalg.norm(fl, axis=1)[:, None], 1e-9)
        uvc = np.c_[.55 + .4 * (np.abs(ang_) / np.pi), .1 + .8 * np.clip(.5 + ax / .12, 0, 1)]
        off = len(h['V']); h['F'] = np.vstack([h['F'], hm_.faces + off])
        for key, val in [('V', hv), ('N', hm_.vertex_normals), ('UV', uvc), ('flow', fl), ('region', np.full(len(hv), 4))]:
            h[key] = np.concatenate([h[key], val])
    # close the inner hole: short twisted tuft continuing the inner end into a dome
    tip = cen[-1]; ctr = C + a * (cen[-60:] - C).dot(a).mean(); sph = trimesh.creation.icosphere(3, radius=1.)
    v = ctr + a * p['rope_in'] * .5 + sph.vertices * np.array([1., 1., 1.]) * p['rope_in'] * 1.7
    sm = trimesh.Trimesh(v, sph.faces, process=False); off = len(h['V']); h['F'] = np.vstack([h['F'], sph.faces + off])
    tang = np.cross(a, sph.vertices); tang /= np.maximum(np.linalg.norm(tang, axis=1)[:, None], 1e-9)
    for key, val in [('V', v), ('N', sm.vertex_normals), ('UV', np.c_[.74 + .18 * sph.vertices[:, 0], .3 + .2 * sph.vertices[:, 1]]), ('flow', tang), ('region', np.full(len(v), 4))]:
        h[key] = np.concatenate([h[key], val])
    if p.get('renorm', 0) > 0:   # normals of vertices moved by wrap/lockz/nape (stale normals render as black flakes)
        n0 = len(src_V); moved = np.zeros(len(h['V']), bool); moved[:n0] = np.linalg.norm(h['V'][:n0] - src_V, axis=1) > 1e-7
        fm = moved[h['F']].any(1); sub = trimesh.Trimesh(h['V'], h['F'][fm], process=False)
        vn = sub.vertex_normals; old_n = h['N'][moved]; new_n = vn[moved]
        new_n *= np.sign((old_n * new_n).sum(1) + 1e-9)[:, None]   # keep the original facing (double-sided cards)
        h['N'][moved] = new_n
    return h, dict(centre_line=cen, axis=a)

if __name__ == '__main__':
    src, dst = sys.argv[1:3]
    for kv in sys.argv[3:]:
        k, v = kv.split('='); P[k] = float(v)
    h, info = build(dict(np.load(src)), P)
    np.savez(dst, **h); json.dump(P, open(dst.replace('.npz', '_knot.json'), 'w'))
    print('saved', dst, 'verts', len(h['V']))
