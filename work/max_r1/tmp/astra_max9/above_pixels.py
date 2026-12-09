"""List each changed pixel above the starting or release collar line per camera."""

import json
from pathlib import Path
from pixels import rgb, runs

root = Path("audit")
summary = json.loads((root / "pixels.json").read_text())
out = {}
for key, rows in summary.items():
    tag, mode = key.split("/")
    if mode not in ["match", "scored"]:
        continue
    oldtag = "eyes_am70" + ("g" if tag.endswith("g") else "")
    base = (Path("../astra_max7/audit") if mode == "scored" else root) / oldtag / mode
    data = {}
    for name, row in rows.items():
        a, b = row["collar_rows"]
        file = name + ".png"
        d = (rgb(root / tag / mode / file) != rgb(base / file)).any(2)
        data[name] = {
            "starting_collar_row": a,
            "release_collar_row": b,
            "above_start": runs(d[:a]),
            "above_release": runs(d[:b]),
        }
    out[key] = data
(root / "above_collar_runs.json").write_text(json.dumps(out, separators=(",", ":")))
