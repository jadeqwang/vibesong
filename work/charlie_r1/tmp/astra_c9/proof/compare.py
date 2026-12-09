"""Summarize direct oc7f PNG checks, canonical cells, ROM, Jolt and production hand data."""
import hashlib
import json
import sys
from pathlib import Path
import cv2
import numpy as np

tag, phase = sys.argv[1:3]
out_dir = Path("runs") / tag
baseline = Path("../../opus_c7/head/metric/out")
root = Path("metric/out")
cv2.setNumThreads(1)
if phase == "head":
    out = {}
    for suffix in ("", "_id"):
        expected = sorted((baseline / ("oc7f" + suffix)).glob("*.png"))
        renders = (root / (tag + suffix))
        assert {f.name for f in expected} == {f.name for f in renders.glob("*.png")}
        assert len([f for f in expected if f.name.startswith("head_")]) == 13
        checks = {}
        for f in expected:
            new = renders / f.name
            match = f.read_bytes() == new.read_bytes()
            if match:
                changed = 0
            else:
                a, b = (cv2.imread(str(p), cv2.IMREAD_UNCHANGED) for p in (f, new))
                assert a.shape == b.shape
                changed = int(np.count_nonzero(np.any(a != b, axis=2)))
            checks[f.name] = {"byte_identical": match, "changed_pixels": changed}
        out["id" if suffix else "film"] = checks
    (out_dir / "head.json").write_text(json.dumps(out, indent=2))
elif phase == "rom":
    shots = json.loads((out_dir / "rom_shots.json").read_text())
    out = {}
    for sh in shots:
        f = out_dir / "rom" / (sh["name"] + ".png")
        image = cv2.imread(str(f))
        assert image is not None and list(image.shape[:2]) == list(reversed(sh["res"]))
        if sh["name"].endswith("_proxy"):
            b, g, r = cv2.split(image.astype(np.int16))
            leaks = np.minimum(g-r, g-b) > 15
            out[sh["name"].removesuffix("_proxy")] = int(leaks[145:].sum())
    (out_dir / "rom.json").write_text(json.dumps(out, indent=2))
elif phase == "summary":
    def read(name):
        return json.loads((out_dir / (name + ".json")).read_text())
    head, rom, pairs, prod = map(read, ["head", "rom", "boot_pairs/jolt_pairs", "production"])
    cells = [(out_dir / ("cells" + s + ".log")).read_text().strip() for s in ["", "_m"]]
    head_summary = {k: {"scored_byte_matches": sum(s["byte_identical"] for n, s in d.items() if n.startswith("head_")),
                        "scored_views": sum(n.startswith("head_") for n in d),
                        "settle_byte_matches": sum(s["byte_identical"] for n, s in d.items() if n.startswith("zz_")),
                        "changed_pixels": sum(s["changed_pixels"] for s in d.values())} for k, d in head.items()}
    boot_summary = {}
    for group, expected in [("turn", 4), ("motion", 8), ("production", 4)]:
        rows = [s for n, s in pairs.items() if n.startswith(group + "_")]
        assert len(rows) == expected and all(s["tested"] > 0 for s in rows)
        boot_summary[group] = {"poses": len(rows), "edges": sum(s["tested"] for s in rows),
                               "hits": sum(s["edge_hits_on_opposite_boot"] for s in rows)}
    out = {"head_vs_oc7f": head_summary, "canonical_cells": cells, "visible_proxy_pixels": rom,
           "jolt_boot_pairs": boot_summary, "production": prod, "engine_fret": read("engine_fret"), "sha256": (out_dir / "inputs.sha256").read_text().splitlines()}
    ok = (all(d["scored_byte_matches"] == 13 and d["changed_pixels"] == 0 for d in head_summary.values())
          and all("39/39" in c for c in cells) and not any(v for n,v in rom.items() if not n.startswith("strum_"))
          and not any(boot_summary[g]["hits"] for g in ["turn", "motion"]))
    out["canonical_pass"] = ok
    (out_dir / "summary.json").write_text(json.dumps(out, indent=2))
    print(json.dumps(out, indent=2))
    sys.exit(0 if ok else 1)
