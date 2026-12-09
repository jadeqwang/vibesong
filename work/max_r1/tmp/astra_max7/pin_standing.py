"""Resolve a near-full-flex contact while holding the registered standing position and normal."""

import sys
from pathlib import Path
import numpy as np
from contacts import Rig, poses, tree, overlaps
from sweep import transitions
from ab_build import primitive


def fix(src, dest, patname):
    r = Rig(src, meshes=["MaxShirt", "MaxBody"])
    g = r.g
    m = r.M["MaxShirt"]
    a = primitive(g, "MaxShirt")["attributes"]
    z = np.load(patname)
    ref = z["points"]
    gr = z["groups"]
    pan = z["panels"]
    f = m["F"]
    sleeve = (gr == 1) & (pan == 1)
    F = f[sleeve]
    P = m["P"].copy()
    W = m["W"].copy()
    J = m["J"]
    N = g.get(a["NORMAL"]).copy()
    state = transitions(32)
    near = state["rom_elbows_30/32"]
    v = r.skin("MaxShirt", near)
    obj = tree(v, F)
    h = overlaps(obj, obj)
    h = h[h[:, 0] < h[:, 1]]
    distance = np.linalg.norm(
        v[F[h[:, 0]]][:, :, None] - v[F[h[:, 1]]][:, None, :], axis=-1
    ).min((1, 2))
    pts = np.unique(F[h[distance > 0.0001]])
    candidates = pts[
        (J[pts, 0] == r.bi["RightArm"]) & (J[pts, 1] == r.bi["RightForeArm"])
    ]
    if not len(candidates):
        raise ValueError("Could not identify the inside elbow corner.")
    # The intermediate ring has two upper-arm weights only. Its UV copies
    # share one bind position and receive the same correction.
    vid = candidates[np.argmax(W[candidates, 1])]
    use = (P == P[vid]).all(1) & (J == J[vid]).all(1) & (W == W[vid]).all(1)
    adj = use[f].any(1)
    moving = f[adj]
    fixed = f[~adj]
    ss = r.mats(poses()["standing"])
    K = np.array([i for i, w in enumerate(W[vid]) if w > 0])
    before = W[vid].copy()
    I = J[vid]
    A = np.einsum("j,jab->ab", before, ss[I])
    point = A[:3, :3] @ P[vid] + A[:3, 3]
    normal = N[use] @ A[:3, :3].T
    tests = []
    for name, pose in state.items():
        if not (
            name == "standing"
            or name.startswith(("rom_elbows", "D_hold", "rom_guitar"))
        ):
            continue
        M = r.mats(pose)
        v = r.skin("MaxShirt", pose, M)
        # Broad phase only needs the local elbow, with a 3 cm movement margin.
        t = v[moving]
        lo = t.min((0, 1)) - 0.03
        hi = t.max((0, 1)) + 0.03

        def local(V, F):
            tri = V[F]
            ok = ((tri.max(1) >= lo) & (tri.min(1) <= hi)).all(1)
            return tree(V, F[ok]) if ok.any() else None, F[ok]

        other, faces = local(v, fixed)
        body, _ = local(r.skin("MaxBody", pose, M), r.M["MaxBody"]["F"])
        tests.append((name, t.copy(), M[I], other, v[faces], body))
    selected = False
    for amount in [
        0.001,
        0.002,
        0.003,
        0.004,
        0.006,
        0.008,
        0.012,
        0.016,
        0.025,
        0.04,
        0.06,
        0.09,
        0.12,
    ]:
        for sign in [1, -1]:
            w = before.copy()
            w[K[0]] += sign * amount
            w[K[1]] -= sign * amount
            B = np.einsum("j,jab->ab", w, ss[I])
            pos = np.linalg.solve(B[:3, :3], point - B[:3, 3])
            passed = True
            for name, template, M, other, verts, body in tests:
                current = template.copy()
                T = np.einsum("j,jab->ab", w, M)
                current[use[moving]] = T[:3, :3] @ pos + T[:3, 3]
                shape = tree(
                    current.reshape(-1, 3),
                    np.arange(current.shape[0] * 3).reshape(-1, 3),
                )
                if body is not None and len(overlaps(shape, body)):
                    passed = False
                    break
                if other is None:
                    continue
                h = overlaps(shape, other)
                if len(h):
                    d = np.linalg.norm(
                        current[h[:, 0]][:, :, None] - verts[h[:, 1]][:, None, :],
                        axis=-1,
                    ).min((1, 2))
                    if (d > 0.0001).any():
                        passed = False
                        break
            if passed:
                selected = True
                break
        if selected:
            break
    if not selected:
        raise ValueError("No pinned elbow weighting cleared the sampled bends.")
    P[use] = pos
    W[use] = w
    nn = np.linalg.solve(B[:3, :3], normal.T).T
    N[use] = nn / np.linalg.norm(nn, axis=1)[:, None]
    for key, x in [("POSITION", P), ("WEIGHTS_0", W), ("NORMAL", N)]:
        g.put(a[key], x)
    g.save(dest)
    np.savez("tmp/" + Path(dest).stem + "_pattern.npz", **{k: z[k] for k in z.files})
    print(
        "Elbow weight correction",
        before.tolist(),
        w.tolist(),
        int(use.sum()),
        "UV copies across",
        len(tests),
        "poses",
    )


if __name__ == "__main__":
    fix(*sys.argv[1:])
