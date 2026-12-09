"""Investigate a single continuous cloth section between the cuff and the upper sleeve."""

import sys
from pathlib import Path
from collections import defaultdict
import numpy as np
from contacts import Rig, poses, tree, overlaps
from scipy.optimize import milp, Bounds, LinearConstraint
from scipy.sparse import coo_matrix, vstack, csr_matrix
from roll import edges, cc
from ab_build import primitive
from sleeve_cut import replace


def fit(src, out, pat):
    r = Rig(src, meshes=["MaxShirt"])
    m = r.M["MaxShirt"]
    f = m["F"]
    z = np.load(pat)
    ref = z["points"]
    gr = z["groups"]
    pan = z["panels"]
    u, first, ix = np.unique(
        ref.round(5), axis=0, return_index=True, return_inverse=True
    )
    strip = (gr == 1) & (pan == 1) & (ref[f, 1].mean(1) < 1.12)
    V = r.skin("MaxShirt", poses()["standing"])
    all_new = []
    extra_ref = []
    W = m["W"].copy()
    J = m["J"].copy()
    P = m["P"].copy()
    nn = r.g.get(primitive(r.g, "MaxShirt")["attributes"]["NORMAL"])
    uv = r.g.get(primitive(r.g, "MaxShirt")["attributes"]["TEXCOORD_0"])
    from sweep import transitions
    from scipy.spatial import cKDTree

    def unit(v):
        return v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-10)

    base = transitions(2)
    table = base.copy()
    dense = transitions(32)
    extra = {
        "rom_elbows": [7, 8, 9, 25, 26, 27, 28, 29, 30, 31],
        "rom_guitar": [8, 9, 10, 11],
        "D_hold": [12, 13, 14],
    }
    for state, indexes in extra.items():
        for i in indexes:
            name = f"{state}_{i}/32"
            table[name] = dense[name]
    allworld = [r.skin("MaxShirt", pose) for pose in table.values()]
    mats = np.array([r.mats(pose) for pose in table.values()])

    def sample_ring(low, up, side):
        nonlocal W, J, P, V, nn, uv, allworld
        radius, fraction, lift, bias = 0.052, 0.34, 0.85, 0.0
        if src.endswith("g.glb") and side > 0:
            radius, fraction, lift, bias = 0.053, 0.55, 0.9, 0.010
        n = 26
        u = np.arange(n) / n
        ang = u * 2 * np.pi
        goal = []
        nm = "Left" if side == 1 else "Right"
        for world, pose in zip(allworld, table.values()):
            L = world[low].mean(0)
            U = world[up].mean(0)
            axis = unit(U - L)
            _, js = r.fk(pose)
            projected = js[nm + "ForeArm"] - L
            shift = projected - axis * (projected @ axis)
            lateral = unit(
                0.52 * unit(world[low[0]] - L) + 0.48 * unit(world[up[0]] - U)
            )
            lateral = unit(lateral - axis * (lateral @ axis))
            back = unit(np.cross(lateral, axis))
            c = fraction * U + (1 - fraction) * L + lift * shift
            outward = js[nm + "ForeArm"] - js["Spine2"]
            outward[1] = 0
            c += bias * unit(outward - axis * (outward @ axis))
            goal.append(
                c
                + radius
                * (np.cos(ang)[:, None] * lateral + np.sin(ang)[:, None] * back)
            )
        goal = np.array(goal)
        upper = r.bi[nm + "Arm"]
        lower = r.bi[nm + "ForeArm"]
        best = np.full(n, np.inf)
        bp = np.zeros((n, 3))
        bw = np.zeros(n)
        for w in np.linspace(0.08, 0.94, 39):
            A = (1 - w) * mats[:, upper] + w * mats[:, lower]
            H = A[: len(base), :3, :3].reshape(-1, 3)
            y = (
                (goal - A[:, None, :3, 3])[: len(base)]
                .transpose(0, 2, 1)
                .reshape(-1, n)
            )
            b = np.linalg.lstsq(H, y, rcond=None)[0]
            err = np.linalg.norm(H @ b - y, axis=0)
            idx = err < best
            best[idx] = err[idx]
            bp[idx] = b[:, idx].T
            bw[idx] = w
        off = len(P)
        ids = np.arange(off, off + n)
        addj = np.tile([upper, lower, 0, 0], (n, 1))
        addw = np.c_[1 - bw, bw, np.zeros((n, 2))]
        P = np.vstack([P, bp])
        J = np.vstack([J, addj])
        W = np.vstack([W, addw])
        for i, (pose, M) in enumerate(zip(table.values(), mats)):
            A = np.einsum("nj,njab->nab", addw, M[addj])
            pos = (A[:, :3, :3] @ bp[..., None])[:, :, 0] + A[:, :3, 3]
            allworld[i] = np.vstack([allworld[i], pos])
        V = allworld[0]
        closest = cKDTree(V[: len(ref)]).query(V[ids])[1]
        nn = np.vstack([nn, nn[closest]])
        uv = np.vstack([uv, uv[closest]])
        extra_ref.extend(ref[closest])
        return ids

    for sign in (-1, 1):
        sf = f[strip & (ref[f[:, 0], 0] * sign > 0)]
        e, c = edges(ix[sf])
        e = e[c == 1]
        rings = cc(e, len(u))
        rings.sort(key=lambda k: u[k, 1].mean())
        adj = defaultdict(list)
        for a, b in e:
            adj[a].append(b)
            adj[b].append(a)

        def ordered(ring):
            C = V[first[ring]]
            center = C.mean(0)
            theta = np.arctan2(C[:, 2] - center[2], C[:, 0] - center[0])
            start = int(ring[np.argmin(abs(theta))])
            a = start
            seq = [a]
            prev = None
            while True:
                b = next(i for i in adj[a] if i != prev)
                if b == start:
                    break
                seq.append(b)
                prev, a = a, b
            ids = first[np.array(seq)]
            C = V[ids] - center

            def area(c):
                return np.sum(
                    c[:, 0] * np.roll(c[:, 2], -1) - c[:, 2] * np.roll(c[:, 0], -1)
                )

            if area(C) < 0:
                ids = ids[np.r_[0, np.arange(len(ids) - 1, 0, -1)]]
            return ids

        bot, top = map(ordered, rings)
        middle = sample_ring(bot, top, sign)
        for bot, top in [(bot, middle), (middle, top)]:
            # Find a sewn triangulation that clears the other cloth and skin at every
            # key pose. Candidate strips form directed paths on the two boundary cycles.
            from sweep import transitions

            rskin = Rig(src, meshes=["MaxBody"])
            geom = []
            for name, pose in table.items():
                world = allworld[list(table).index(name)]
                body = rskin.skin("MaxBody", pose)
                geom.append(
                    (
                        name,
                        world,
                        tree(
                            world,
                            np.vstack([f[~strip], all_new]) if all_new else f[~strip],
                        ),
                        tree(body, rskin.M["MaxBody"]["F"]),
                    )
                )
            B = len(bot)
            T = len(top)
            E = []
            cand = []
            cost = []
            starts = []
            ends = []
            C = V[bot].mean(0)
            centerTop = V[top].mean(0)
            for i in range(B + 1):
                for j in range(-T // 2, 3 * T // 2 + 1):
                    if abs(i / B - j / T) > 0.31:
                        continue
                    for di, dj in [(1, 0), (0, 1)]:
                        if i + di > B or abs((i + di) / B - (j + dj) / T) > 0.31:
                            continue
                        ids = (
                            [bot[i % B], bot[(i + 1) % B], top[j % T]]
                            if di
                            else [bot[i % B], top[(j + 1) % T], top[j % T]]
                        )
                        E.append(((i, j), (i + di, j + dj)))
                        cand.append(ids)
                        cost.append(
                            0.1
                            + np.linalg.norm(
                                (V[bot[i % B]] - C) - (V[top[j % T]] - centerTop)
                            )
                            * 8
                        )
            cand = np.array(cand)
            ok = np.ones(len(cand), bool)
            for name, world, fixed, skin in geom:
                valid = np.flatnonzero(ok)
                test = tree(world, cand[valid])
                h = overlaps(test, skin)
                if len(h):
                    ok[valid[h[:, 0]]] = False
                h = overlaps(test, fixed)
                if len(h):
                    near = np.linalg.norm(
                        world[cand[valid[h[:, 0]]]][:, :, None]
                        - world[
                            (np.vstack([f[~strip], all_new]) if all_new else f[~strip])[
                                h[:, 1]
                            ]
                        ][:, None, :],
                        axis=-1,
                    ).min((1, 2))
                    ok[valid[h[near > 0.0001, 0]]] = False
            kept = np.flatnonzero(ok)
            print(sign, "safe candidates", len(kept), "/", len(cand), flush=True)
            nodes = sorted(set(q for i in kept for q in E[i]))
            node = {n: i for i, n in enumerate(nodes)}
            wrap = [
                j
                for j in range(-T // 3, T // 3 + 1)
                if (0, j) in node and (B, j + T) in node
            ]
            if not wrap:
                raise ValueError("No safe connection at the seam")
            a = []
            v = []
            c = []
            es = {i: k for k, i in enumerate(kept)}
            M = len(kept) + len(wrap)
            for k, i in enumerate(kept):
                for pt, sgn in zip(E[i], [1, -1]):
                    a.append(node[pt])
                    c.append(k)
                    v.append(sgn)
            for k, j in enumerate(wrap):
                for pt, sgn in [((0, j), -1), ((B, j + T), 1)]:
                    a.append(node[pt])
                    c.append(len(kept) + k)
                    v.append(sgn)
                a.append(len(nodes))
                c.append(len(kept) + k)
                v.append(1)
            A = coo_matrix((v, (a, c)), shape=(len(nodes) + 1, M)).tocsr()
            rhs = np.r_[np.zeros(len(nodes)), 1]
            baseline = LinearConstraint(A, rhs, rhs)
            bad = set()
            rng = np.random.default_rng(223)
            obj = np.r_[np.array(cost)[kept], np.zeros(len(wrap))] + rng.uniform(
                0, 0.00001, M
            )
            use = {E[i0] for i0 in kept}
            print(
                "unconnectable low/high",
                [
                    i
                    for i in range(B)
                    if not any(a[0] == i and b[0] == i + 1 for a, b in use)
                ],
                [
                    j
                    for j in range(T)
                    if not any(a[1] % T == j and b[1] == a[1] + 1 for a, b in use)
                ],
                flush=True,
            )
            for it in range(18):
                cons = [baseline]
                if bad:
                    pairs = np.array(list(bad))
                    Cbad = coo_matrix(
                        (
                            np.ones(pairs.size),
                            (np.repeat(np.arange(len(pairs)), 2), pairs.ravel()),
                        ),
                        shape=(len(pairs), M),
                    ).tocsr()
                    cons.append(LinearConstraint(Cbad, -np.inf, 1))
                res = milp(
                    obj,
                    integrality=np.ones(M),
                    bounds=Bounds(np.zeros(M), np.ones(M)),
                    constraints=cons,
                    options={"time_limit": 6},
                )
                if res.x is None:
                    raise ValueError(
                        "No collision-free strip through the fixed rims: " + res.message
                    )
                chosen = np.flatnonzero(res.x[: len(kept)] > 0.5)
                tri = cand[kept[chosen]]
                previous = len(bad)
                for name, world, _, _ in geom:
                    shape = tree(world, tri)
                    h = overlaps(shape, shape)
                    h = h[h[:, 0] < h[:, 1]]
                    if len(h):
                        near = np.linalg.norm(
                            world[tri[h[:, 0]]][:, :, None]
                            - world[tri[h[:, 1]]][:, None, :],
                            axis=-1,
                        ).min((1, 2))
                        for row in h[near > 0.0001]:
                            bad.add(tuple(sorted(chosen[row])))
                print(sign, it, len(bad), flush=True)
                if len(bad) == previous:
                    break
            else:
                raise ValueError("Self-crossing strip")
            tri = tri.tolist()
            T = centerTop
            for piece in tri:
                q = V[piece]
                center = (C + T) * 0.5
                d = q.mean(0) - center
                axis = T - C
                d -= axis * ((d @ axis) / (axis @ axis))
                if np.cross(q[1] - q[0], q[2] - q[0]) @ d < 0:
                    piece.reverse()
            all_new.extend(tri)
    ff = np.vstack([f[~strip], all_new])
    g = r.g
    a = primitive(g, "MaxShirt")["attributes"]
    for k, arr in [
        ("POSITION", P),
        ("NORMAL", nn),
        ("TEXCOORD_0", uv),
        ("JOINTS_0", J),
        ("WEIGHTS_0", W),
    ]:
        replace(g, a[k], arr)
    replace(g, primitive(g, "MaxShirt")["indices"], ff)
    g.save(out)
    np.savez(
        "tmp/" + Path(out).stem + "_pattern.npz",
        faces=ff,
        groups=np.r_[gr[~strip], np.ones(len(all_new), int)],
        panels=np.r_[pan[~strip], np.ones(len(all_new), int)],
        cut=z["cut"],
        points=np.vstack([ref, extra_ref]),
    )


if __name__ == "__main__":
    fit(*sys.argv[1:])
