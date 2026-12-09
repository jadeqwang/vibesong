"""Opening and construction measurements in fixed native turnaround pixels."""

import json
from pathlib import Path
import numpy as np, cv2
from am_standing import registered, art
from contacts import Rig, poses
from ab_build import primitive
from shirtparts import load
from proj import project


def endpoints(p, v):
    xy = project(np.array(p).reshape(-1, 3), v).reshape(2, 2, 2)
    length = np.linalg.norm(xy[:, 1] - xy[:, 0], axis=1)
    return dict(
        rolls=xy[:, 0].round(3).tolist(),
        tips=xy[:, 1].round(3).tolist(),
        point_chords=length.round(2).tolist(),
        tip_spread=round(float(abs(xy[1, 1, 0] - xy[0, 1, 0])), 2),
    )


def skin(im, v):
    x = {"front": 235, "q34": 564}[v]
    b, g, r = im.astype(int).transpose(2, 0, 1)
    warm = (r - b > 40) & (g - b > 14) & (r - g > 15)
    _, lab = cv2.connectedComponents(warm.astype("uint8"))
    roi = lab[210:309, x - 45 : x + 46]
    ends = np.nonzero(roi == lab[230, x])
    return int(210 + ends[0].max())


def calc():
    # Manual traces use the inner front fold at the end of the roll and
    # the free point. Approximate two-pixel repeatability on the soft ink.
    drawn = {
        "front": np.array([[[203, 239], [182, 262]], [[267, 241], [289, 264]]]),
        "q34": np.array([[[538, 232], [528, 255]], [[595, 232], [616, 255]]]),
    }
    _, _, _, L = load("../astra_max5/build/om42a.glb")
    result = {}
    for tag in ["eyes_am70", "am90"]:
        r = Rig("build/" + tag + ".glb", meshes=["MaxShirt"])
        v = r.skin("MaxShirt", poses()["standing"])
        m = r.M["MaxShirt"]
        pr = primitive(r.g, "MaxShirt")
        uv = r.g.get(pr["attributes"]["TEXCOORD_0"])
        pts = []
        centers = []
        if tag == "eyes_am70":
            for side in [-1, 1]:
                ids = np.flatnonzero(L == 7)
                row = []
                for level in [0.03133, 0.06155]:
                    ix = ids[
                        (abs(uv[ids, 1] - level) < 0.00001) & (v[ids, 0] * side > 0)
                    ]
                    row.append(v[ix[uv[ix, 0].argmax()]])
                pts.append(row)
            centers = [v[np.flatnonzero(L == i)].mean(0) for i in range(8, 13)]
        else:
            pieces = json.loads(Path("audit/am90_pieces.json").read_text())
            for side in [-1, 1]:
                a, b = pieces["stand-1"]
                offset = m["F"][a:b].min()
                land = json.loads(Path("audit/am90_landmarks.json").read_text())
                ids = np.array(land["leaf_indices" + str(side)]) + offset
                pts.append(v[ids])
            for i in range(6):
                a, b = pieces["button" + str(i)]
                q = v[np.unique(m["F"][a:b])]
                centers.append((q.min(0) + q.max(0)) / 2)
        byview = {}
        for view, d, im, mask, _ in registered("audit/" + tag + "/basebody"):
            if view not in drawn:
                continue
            stats = endpoints(pts, view)
            # Use a common reference row through the drawn collar roll,
            # independent of the neck height and thickness of the model.
            level = {"front": 240, "q34": 232}[view]
            stats.update(
                lowest_skin_row=skin(im, view),
                opening_from_fixed_row=skin(im, view) - level,
            )
            byview[view] = stats
            ref = drawn[view]
            result.setdefault("drawing", {})[view] = dict(
                rolls=ref[:, 0].tolist(),
                tips=ref[:, 1].tolist(),
                point_chords=np.linalg.norm(ref[:, 1] - ref[:, 0], axis=1)
                .round(2)
                .tolist(),
                tip_spread=int(np.ptp(ref[:, 1, 0])),
                lowest_skin_row=skin(art, view),
                opening_from_fixed_row=skin(art, view) - level,
            )
        points = project(centers, "front")
        closed = points[1:] if tag == "am90" else points
        byview["buttons"] = dict(
            count=len(centers),
            projected_centers=points.round(2).tolist(),
            closed_pitch=np.diff(closed[:, 1]).round(2).tolist(),
        )
        if tag == "am90":
            a, b = pieces["facing1"]
            i = m["F"][a:b].min()
            ys = np.unique(
                np.r_[
                    np.linspace(0.748, 1.317, 75),
                    [
                        0.748,
                        0.785,
                        0.85,
                        0.93,
                        1.01,
                        1.09,
                        1.17,
                        1.21,
                        1.235,
                        1.251,
                        1.271,
                        1.290,
                        1.309,
                        1.317,
                    ],
                ]
            )
            ids = np.arange(i, i + len(ys) * 24).reshape(-1, 24)
            row = ids[np.argmin(abs(project(v[ids[:, 5]], "front")[:, 1] - 380))]
            width = abs(
                project(v[row[[0, 11]]], "front")[1, 0]
                - project(v[row[[0, 11]]], "front")[0, 0]
            )
            byview["placket_px"] = round(float(width), 2)
        else:
            byview["placket_px"] = 12
        result[tag] = byview
    result["drawing"]["buttons"] = dict(
        count=6, closed_rows=[310, 355, 399, 445, 489], closed_pitch=[45, 44, 46, 44]
    )
    result["drawing"]["placket_px"] = 13
    Path("audit/measurements.json").write_text(json.dumps(result, indent=1))
    return result


if __name__ == "__main__":
    calc()
