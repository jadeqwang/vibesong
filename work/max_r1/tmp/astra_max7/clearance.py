"""Fit the rolled sleeve lining around the forearm, and inset covered torso skin."""

import sys, json
from pathlib import Path
import numpy as np
from scipy.spatial import cKDTree
from ab_build import primitive, ramp
from xmg_rig import Rig
from shirtparts import load
from contacts import poses


def fit(src, dst):
    r = Rig(src, meshes=["MaxShirt", "MaxBody"])
    g = r.g
    is_guitar = "guitar" in src
    bp = r.M["MaxBody"]["P"].copy()
    bx, by, bz = bp.T.copy()
    dom = np.array(r.names)[
        r.M["MaxBody"]["J"][np.arange(len(bp)), r.M["MaxBody"]["W"].argmax(1)]
    ]
    # The collar stand passes through two hidden clavicle ridges on the source.
    # Inset only the covered shoulder of MaxBody, leaving the separate head and neck top intact.
    patch = np.exp(
        -(((abs(bx) - 0.057) / 0.022) ** 4)
        - ((by - 1.335) / 0.037) ** 4
        - ((bz + 0.007) / 0.026) ** 4
    )
    bp[:, 1] -= 0.012 * patch * ramp((1.36 - by) / 0.014)
    # In the extreme crossed-arm guitar ROM, the rolled sleeve presses into the
    # right waist. Reduce the covered under-shirt proxy locally on that flank.
    waist = (
        np.exp(-(((by - 0.998) / 0.075) ** 4) - ((bz - 0.005) / 0.081) ** 4)
        * ramp((-bx - 0.06) / 0.03)
        * (np.char.startswith(dom, "Spine"))
    )
    bp[:, 0] += 0.039 * waist
    g.put(primitive(g, "MaxBody")["attributes"]["POSITION"], bp)
    m = r.M["MaxShirt"]
    p = m["P"].copy()
    f = m["F"]
    orig = p.copy()
    label = load("../astra_max5/build/om42a.glb")[3]
    pattern = np.load("tmp/" + Path(src).stem + "_pattern.npz")
    standing = pattern["points"]
    select = np.r_[
        np.isin(label, [3, 4, 5, 6, 13, 14]), np.ones(len(p) - len(label), bool)
    ]
    if is_guitar:
        pose = poses()["D_hold"]
        v = r.skin("MaxShirt", pose)
        _, j = r.fk(pose)
        M = (r.mats(pose)[m["J"]] * m["W"][..., None, None]).sum(axis=1)[:, :3, :3]
        std = Rig("../astra_max5/build/om42a.glb", meshes=[])
        q0, j0 = std.fk(poses()["standing"])
        q1, _ = r.fk(pose)
        for s, sg in [("Left", 1), ("Right", -1)]:
            E = j[s + "ForeArm"]
            axis = j[s + "Hand"] - E
            axis /= np.linalg.norm(axis)
            along = (v - E) @ axis
            normal = v - E - along[:, None] * axis
            rad = np.linalg.norm(normal, axis=1)
            sel = select & (sg * standing[:, 0] > 0) & (along > 0.006) & (along < 0.178)
            lower = ramp((along[sel] - 0.006) / 0.044) * ramp(
                (1.075 - standing[sel, 1]) / 0.045
            )
            # The input cuff rings wind around opposite sides of the forearm.
            # Transfer the circumferential order from the standing sleeve while
            # preserving each guitar ring's axial station and hence its length.
            a0 = j0[s + "Hand"] - j0[s + "ForeArm"]
            a0 /= np.linalg.norm(a0)
            u = standing[sel] - j0[s + "ForeArm"]
            dr = u - (u @ a0)[:, None] * a0
            dr = (q1[s + "ForeArm"] * q0[s + "ForeArm"].inv()).apply(dr)
            dr /= np.maximum(np.linalg.norm(dr, axis=1)[:, None], 0.0001)
            replacement = dr * np.maximum(rad[sel], 0.045)[:, None]
            delta = (replacement - normal[sel]) * lower[:, None]
            p[sel] += np.linalg.solve(M[sel], delta[..., None])[:, :, 0]
    # Correct the shading at the lining rim while preserving its outer-roll normals.
    a = primitive(g, "MaxShirt")["attributes"]
    g.put(a["POSITION"], p)
    g.save(dst)


if __name__ == "__main__":
    fit(*sys.argv[1:])
