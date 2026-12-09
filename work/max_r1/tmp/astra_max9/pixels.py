"""Save exact before/after RGB coordinates and compare all published R8 eye windows."""

import sys, json
from pathlib import Path
import cv2, numpy as np

sys.path.append(str(Path("../astra_max8").resolve()))
from regions import boxes
from play_windows import orbit, project_boxes
from headgate_helpers import collar


def rgb(p):
    im = cv2.imread(str(p), cv2.IMREAD_COLOR)
    if im is None:
        raise ValueError(p)
    return im


def runs(d):
    return {
        str(y): np.flatnonzero(np.diff(np.r_[False, d[y], False])).tolist()
        for y in np.flatnonzero(d.any(1))
    }


def cloth(p):
    a = rgb(p).astype("int16")
    return cv2.dilate(
        np.uint8((a[:, :, 0] + a[:, :, 2]) // 2 - a[:, :, 1] > 60),
        np.ones((3, 3), "uint8"),
    ).astype(bool)


def windows(mode, v):
    if mode == "eyes":
        return orbit[v]
    if mode == "match":
        return project_boxes()[v]
    if mode == "basebody":
        return {
            "body_y+000": [(343, 148, 380, 178), (386, 148, 423, 178)],
            "body_y+024": [(330, 146, 357, 180), (358, 146, 402, 180)],
            "body_y+085": [(340, 144, 369, 176)],
            "body_y+180": [],
        }[v]
    if mode == "blinktest":
        return boxes("front")
    return [np.multiply(b, 2 if mode == "detail2" else 1) for b in boxes(v[5:])]


def audit(stem):
    summary = {}
    coords = {}
    base7 = Path("../astra_max7/audit")
    base8 = Path("../astra_max8/audit")
    for tag, mode, n in [
        ("am90", "scored", 13),
        ("am90g", "scored", 13),
        ("am90", "detail2", 6),
        ("am90", "blinktest", 5),
        ("am90g", "eyes", 9),
        ("am90g", "match", 7),
        ("am90", "basebody", 4),
    ]:
        tag = tag.replace("am90", stem)
        g = "g" if tag.endswith("g") else ""
        oldtag = "eyes_am70" + g
        A = Path("audit") / tag / mode
        B = base7 / oldtag / mode if mode == "scored" else Path("audit") / oldtag / mode
        reference = base8 / ("am80" + g) / mode
        if not B.is_dir():
            B = reference
        key = tag + "/" + mode
        summary[key] = {}
        coords[key] = {}
        files = sorted(A.glob("*.png"))
        assert len(files) == n, (A, len(files))
        for f in files:
            a = rgb(f)
            b = rgb(B / f.name)
            eye = rgb(reference / f.name)
            d = (a != b).any(2)
            w = np.zeros(d.shape, bool)
            for x, y, X, Y in windows(mode, f.stem):
                w[max(0, y) : Y, max(0, x) : X] = True
            row = {
                "changed": int(d.sum()),
                "window_px_vs_r8": int(((a != eye).any(2) & w).sum()),
                "window_px_vs_start": int((d & w).sum()),
            }
            if mode in ["scored", "match"]:
                ids = "scored_id" if mode == "scored" else "matchid"
                pair = [p.parent / ids / f.name for p in [B, A]]
                old, new = [collar(x) for x in pair]
                cm = cloth(pair[0]) | cloth(pair[1])
                row.update(
                    collar_rows=[old, new],
                    above_each=[int(d[:y].sum()) for y in (old, new)],
                    above_either_noncloth=int((d & ~cm)[: max(old, new)].sum()),
                )
                bare_old = rgb(Path("audit") / ("am9probe_" + oldtag) / mode / f.name)
                bare_new = rgb(Path("audit") / ("am9probe_" + tag) / mode / f.name)
                collar_effect = (bare_old != b).any(2) | (bare_new != a).any(2)
                row["above_either_noncollar"] = int(
                    (d & ~collar_effect)[: max(old, new)].sum()
                )
                coords[key][f.stem] = runs(d)
            summary[key][f.stem] = row
    Path("audit/pixels.json").write_text(json.dumps(summary, indent=1))
    Path("audit/head_frame_runs.json").write_text(
        json.dumps(coords, separators=(",", ":"))
    )
    for key, rows in summary.items():
        print(
            key,
            "eye-window delta",
            sum(r["window_px_vs_r8"] for r in rows.values()),
            "above starting/new",
            np.sum([r.get("above_each", [0, 0]) for r in rows.values()], 0),
            "noncloth above either line",
            sum(r.get("above_either_noncloth", 0) for r in rows.values()),
        )
    assert all(
        r["window_px_vs_r8"]
        == r["window_px_vs_start"]
        == r.get("above_either_noncollar", 0)
        == 0
        for rows in summary.values()
        for r in rows.values()
    )


if __name__ == "__main__":
    audit(sys.argv[1] if len(sys.argv) > 1 else "am90")
