"""Registered native-detail garment cameras and R8 continuity cameras."""

import json
from pathlib import Path
import numpy as np
from proj import basis, regs, AZ


def read(p):
    return json.loads(Path(p).read_text())


def save(p, d):
    Path(p).write_text(json.dumps(d, separators=(",", ":")))


shots = read("../astra_body/audit/ab2/body_cam.json")
hi = []
for view, cam in zip(AZ, shots):
    tg, rt, up, _ = basis(view)
    k, dx, dy = regs()[view]
    # Frame a 190 x 192 drawing-pixel crop across both points, first buttons
    # and the top of the patch. Render its own camera at four times that scale.
    cx = {"front": 237, "q34": 583, "side": 900, "back": 1274}[view]
    cy = 285
    move = (((cx - dx) / k - 384) * rt - ((cy - dy) / k - 512) * up) * 1.85 / 1024
    hi.append(
        dict(
            cam,
            name=view,
            target=(tg + move).tolist(),
            pos=(np.array(cam["pos"]) + move).tolist(),
            ortho=192 * 1.85 / 1024 / k,
            res=[760, 768],
        )
    )
for tag in ["eyes_am70", "am90"]:
    save("audit/" + tag + "_detail.json", hi)
hi = []
for cam in read("../astra_max5/audit/am60_match.json")[:2]:
    ref = cam["name"] == "mt_front"
    cx, cy = (175, 115) if ref else (148, 118)
    yaw = np.radians(cam["yaw"])
    rt = np.array([np.cos(yaw), 0, -np.sin(yaw)])
    move = ((cx - 250) * rt - (cy - 235) * np.array([0, 1, 0])) * 0.852 / 470
    hi.append(
        dict(
            cam,
            target=(np.array(cam["target"]) + move).tolist(),
            ortho=192 * 0.852 / 470,
            res=[760, 768],
        )
    )
for tag in ["eyes_am70g", "am90g"]:
    save("audit/" + tag + "_detail.json", hi)
for nm in ["detail2", "blinktest"]:
    save("audit/am90_" + nm + ".json", read("../astra_max8/audit/" + nm + ".json"))
save("audit/am90g_eyes.json", read("../astra_max5/audit/am60_eyes.json"))
for cam, view in zip(shots, AZ):
    tg, rt, up, _ = basis(view)
    k, dx, dy = regs()[view]
    cx = {"front": 246, "q34": 590, "side": 905, "back": 1275}[view]
    cy = 392 if view != "back" else 251
    move = (((cx - dx) / k - 384) * rt - ((cy - dy) / k - 512) * up) * 1.85 / 1024
    hi_cam = dict(
        cam,
        name=view + "_sewing",
        target=(tg + move).tolist(),
        pos=(np.array(cam["pos"]) + move).tolist(),
        ortho=232 * 1.85 / 1024 / k,
        res=[656, 928],
    )
    for tag in ["eyes_am70", "am90"]:
        dest = "audit/" + tag + "_detail.json"
        save(dest, read(dest) + [hi_cam])
