"""Attribute changed head-frame pixels using a render with only the collar removed."""

from pathlib import Path
import json
import numpy as np
from pixels import rgb, runs, cloth

out = {}
summary = {}
for tag, mode in [("am90", "scored"), ("am90g", "scored"), ("am90g", "match")]:
    old = "eyes_am70" + ("g" if tag.endswith("g") else "")
    original = Path("../astra_max7/audit" if mode == "scored" else "audit") / old
    release = Path("audit") / tag
    A = Path("audit") / ("am9probe_" + old) / mode
    B = Path("audit") / ("am9probe_" + tag) / mode
    key = tag + "/" + mode
    out[key] = {}
    summary[key] = {}
    for f in sorted((release / mode).glob("*.png")):
        n = rgb(f)
        o = rgb(original / mode / f.name)
        d = (o != n).any(2)
        was = (o != rgb(A / f.name)).any(2)
        now = (n != rgb(B / f.name)).any(2)
        change = d & (was | now)
        out[key][f.stem] = runs(change)
        summary[key][f.stem] = dict(
            all_changed=int(d.sum()),
            collar_attributable=int(change.sum()),
            other_shirt=int((d & ~change).sum()),
        )
    assert len(out[key]) == (7 if mode == "match" else 13)
Path("audit/collar_frame_runs.json").write_text(json.dumps(out, separators=(",", ":")))
Path("audit/collar_pixels.json").write_text(json.dumps(summary, indent=1))
