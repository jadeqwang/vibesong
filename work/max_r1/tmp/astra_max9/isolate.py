"""Counterfactual render probes. Remove only the stand and leaves from either garment."""

import json, sys
from pathlib import Path
import numpy as np
from ab_build import GLB, primitive
from shirtparts import load
from sleeve_cut import replace

for suffix in ["", "g"]:
    for key in ["eyes_am70", "am90"]:
        tag = key + suffix
        g = GLB("build/" + tag + ".glb")
        pr = primitive(g, "MaxShirt")
        f = g.get(pr["indices"]).reshape(-1, 3)
        if key == "eyes_am70":
            _, _, _, label = load("../astra_max5/build/om42a.glb")
            pat = np.load("../astra_max7/tmp/am70" + suffix + "_pattern.npz")
            remove = (pat["groups"] == 3) & np.isin(f[:, 0], np.flatnonzero(label == 7))
        else:
            ranges = json.load(open("audit/" + tag + "_pieces.json"))
            remove = np.zeros(len(f), bool)
            for k, (a, b) in ranges.items():
                if k.startswith(("leaf", "stand")):
                    remove[a:b] = True
        assert remove.sum() > 900
        replace(g, pr["indices"], f[~remove])
        dest = "am9probe_" + tag
        g.save("build/" + dest + ".glb")
        if suffix:
            Path("audit/" + dest + "_match.json").write_bytes(
                Path("audit/am90g_match.json").read_bytes()
            )
