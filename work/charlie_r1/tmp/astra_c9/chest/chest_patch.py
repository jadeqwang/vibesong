"""Local, portrait-protected Charlie oc7 chest adjustment. Call apply_chest(glb)."""
from pathlib import Path
import json
import sys
import numpy as np

HERE = Path(__file__).resolve().parent
C3 = HERE.parents[1] / "opus_c3"
C7 = HERE.parents[1] / "opus_c7"
sys.path.insert(0, str(C3))
import glbpose
from camlib import cam_axes


def smooth(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def portrait_clearance(rig, primitive, faces, shots):
    """Worst clearance below the frame among all triangles incident to each vertex."""
    v = primitive["V"]
    clear = np.full(len(v), np.inf)
    for s in shots:
        skin = glbpose.bone_mats(rig, s["pose"])
        m = np.einsum("nk,nkij->nij", primitive["W"], skin[primitive["J"]])
        posed = np.einsum("nij,nj->ni", m[:, :3, :3], v) + m[:, :3, 3]
        _, up = cam_axes(s["yaw"], s["pitch"], s["roll"])
        h = s["res"][1]
        below = -(posed - s["target"]) @ up * (h / s["ortho"]) - h / 2
        least = below[faces].min(1)
        for idx in faces.T:
            np.minimum.at(clear, idx, least)
    _, group = np.unique(np.round(v, 6), return_inverse=True, axis=0)
    group = group.ravel()
    merged = np.full(group.max() + 1, np.inf)
    np.minimum.at(merged, group, clear)
    return merged[group], group


def chest_delta(v, clearance, proxy=False):
    x, y, z = v.T
    side = 1 - smooth(.086, .123 if proxy else .118, np.abs(x))
    chest = smooth(1.065, 1.139, y) * (1 - smooth(1.17, 1.204, y))
    # Keep the affected faces away from the bottom of every canonical portrait.
    guard = smooth(3, 23, clearance)
    back = (.012 if proxy else .0103) * smooth(.021, .082, -z)
    back *= .72 + .28 * smooth(1.128, 1.165, y)
    front = .0083 * smooth(.021, .078, z)
    # Ease into the protected upper chest to avoid a small notch along the breastbone.
    front *= 1 - smooth(1.151, 1.187, y)
    return side * chest * guard * (back - front)


def area_normals(v, f, group):
    n = np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]])
    out = np.zeros((group.max() + 1, 3))
    for ids in f.T:
        np.add.at(out, group[ids], n)
    out /= np.maximum(np.linalg.norm(out, axis=1, keepdims=True), 1.e-12)
    return out[group]


def apply_chest(glb, source=None):
    """Update the oc7 tee and its underlying chest proxy; return mesh statistics."""
    src = source or C7 / "build/oc7_final.glb"
    names = ("suit04_tee", "CharlieBody")
    rig = glbpose.load(str(src), meshes=names)
    shots = []
    for filename in ("oc02_render.json", "oc02_render_expr.json"):
        shots += json.loads((C3 / "build" / filename).read_text())
    stats = {}
    for name in names:
        mesh = next(m for m in glb.J["meshes"] if m["name"] == name)
        # Several of CharlieBody's material groups share position and normal accessors.
        prim_id = 0 if name == "suit04_tee" else 1
        primitive = mesh["primitives"][prim_id]
        attrs = primitive["attributes"]
        v = glb.get(attrs["POSITION"]).astype(float)
        p = rig["meshes"][name][prim_id]
        f = np.vstack([
            glb.get(q["indices"]).reshape(-1, 3)
            for q in mesh["primitives"] if q["attributes"]["POSITION"] == attrs["POSITION"]
        ]).astype(int)
        clear, group = portrait_clearance(rig, p, f, shots)
        dz = chest_delta(v, clear, proxy=(name == "CharlieBody"))
        referenced = np.zeros(len(v), dtype=bool)
        referenced[f] = True
        dz[~referenced] = 0
        changed = np.abs(dz) > 1.e-8
        dz[~changed] = 0
        new = v.copy()
        new[:, 2] += dz
        n = glb.get(attrs["NORMAL"]).astype(float)
        adjusted = n[changed] + (area_normals(new, f, group) - area_normals(v, f, group))[changed]
        n[changed] = adjusted / np.maximum(np.linalg.norm(adjusted, axis=1, keepdims=True), 1.e-12)
        glb.put(attrs["POSITION"], new)
        glb.put(attrs["NORMAL"], n)
        stats[name] = dict(vertices=int(changed.sum()), z_mm=[round(1000*dz.min(),3),round(1000*dz.max(),3)],
                           min_portrait_margin_px=round(float(clear[changed].min()),2),
                           y_m=[round(float(k(v[changed,1])),4) for k in (np.min,np.max)])
    return stats


if __name__ == "__main__":
    from male.xcc_glb import GLB
    src, dst = sys.argv[1:]
    b = GLB(src)
    print(json.dumps(apply_chest(b, src), indent=2))
    b.save(dst)
