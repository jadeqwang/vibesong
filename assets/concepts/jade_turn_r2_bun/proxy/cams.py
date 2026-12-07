"""Turnaround cameras for the bun proxy: the solved r2 cameras of Jade r34x1 (work/jade_r15/build/r34x1_shots.json),
same convention as work/jade_r15/godot/viewer.gd (orbit yaw/pitch, look-at, local roll, ortho S = vertical size in m),
mapped to the bun images' padded 1024x1280 frame (r2 1024x1024 image + 256 px headroom on top)."""
import json, numpy as np
ROOT = "/home/jade/Documents/vibesong"
SH = {s["name"]: s for s in json.load(open(ROOT + "/work/jade_r15/build/r34x1_shots.json"))}
PAD = 256
def basis(yaw, pitch, roll):
    y, p = np.radians(yaw), np.radians(pitch)
    z = np.array([np.sin(y) * np.cos(p), np.sin(p), np.cos(y) * np.cos(p)])   # camera back axis (target -> camera)
    x = np.cross([0, 1, 0], z); x /= np.linalg.norm(x); yv = np.cross(z, x)
    r = np.radians(roll); x2 = np.cos(r) * x + np.sin(r) * yv; y2 = -np.sin(r) * x + np.cos(r) * yv
    return x2, y2, z
class Cam:
    def __init__(self, yaw, pitch, roll, target, ortho, res=1024, dx=0.0, dy=0.0, s=1.0):
        self.x, self.y, self.z = basis(yaw, pitch, roll); self.t = np.array(target, float); self.S = ortho; self.res = res
        self.dx, self.dy, self.s = dx, dy, s
    def project(self, P):
        P = np.atleast_2d(P) - self.t; k = self.res / self.S * self.s
        u = 512 + P @ self.x * k + self.dx; v = 512 - P @ self.y * k + PAD + self.dy
        return np.stack([u, v], -1), P @ self.z          # pixel coords, depth toward camera (bigger = nearer)
def cam(view, **kw):
    if view == "head_back":   # no solved back camera in r2: mirror of the front solve; scale/offset fitted to the back image (fit_back in proxy.py)
        f = SH["head_front"]; b = json.load(open(ROOT + "/assets/concepts/jade_turn_r2_bun/proxy/back_fit.json"))
        return Cam(180 + f["yaw"], f["pitch"], -f["roll"], [-f["target"][0], f["target"][1], -f["target"][2]], f["ortho"], **{**b, **kw})
    s = SH[view]; return Cam(s["yaw"], s["pitch"], s["roll"], s["target"], s["ortho"], **kw)
