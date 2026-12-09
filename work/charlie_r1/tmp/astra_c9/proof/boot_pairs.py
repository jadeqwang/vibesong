"""Build boot triangles and opposing edge casts from the candidate's own skinned pose."""
import json
import sys
from pathlib import Path
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "opus_c3"))
import glbpose

model, views, out_dir = map(Path, sys.argv[1:4])
res = out_dir / "boot_pairs"
data = glbpose.load(str(model), meshes=["boots_work"])
boots = data["meshes"]["boots_work"]
assert len(boots) == 1
boot = boots[0]
turn = [sh for sh in json.loads(views.read_text()) if sh["name"].startswith("xcc_body_p")]
assert len(turn) == 4
motion = json.loads((Path("../../opus_c7/body/build/ac4y_romshots.json")).read_text())
assert len(motion) == 8
extra = [sh for sh in json.loads((out_dir / "production_shots.json").read_text()) if not sh["name"].endswith("_proxy")]
for group, shots in [("turn", turn), ("motion", motion), ("production", extra)]:
    for sh in shots:
        base = res / (group + "_" + sh["name"])
        base.mkdir(parents=True, exist_ok=True)
        mats = np.einsum("nk,nkij->nij", boot["W"], glbpose.bone_mats(data, sh["pose"])[boot["J"]])
        verts = np.einsum("nij,nj->ni", mats[:, :3, :3], boot["V"]) + mats[:, :3, 3]
        for side in [-1, 1]:
            tris = boot["F"][(side * boot["V"][boot["F"], 0] > 0).all(1)]
            edges = np.unique(np.sort(tris[:, [0, 1, 1, 2, 2, 0]].reshape(-1, 2), axis=1), axis=0)
            assert len(edges) > 100 and np.isfinite(verts[tris]).all()
            verts[tris].astype("<f4").tofile(base / f"f{side}.bin")
            verts[edges].astype("<f4").tofile(base / f"e{side}.bin")
