# Guitar placement in model space (Godot/glTF: x = Max's left, y up, z forward) from a few readable angles.
import numpy as np
from scipy.spatial.transform import Rotation as Rot
def frame(elev, yaw, tilt, roll=0.0):
    e, a = np.radians(elev), np.radians(yaw)
    u = np.array([np.cos(e) * np.cos(a), np.sin(e), np.cos(e) * np.sin(a)])
    f = np.array([0, 0, 1.0]) - u[2] * u; f /= np.linalg.norm(f)
    f = Rot.from_rotvec(-u * np.radians(tilt)).apply(f)     # tilt > 0: face turns up toward the player's eyes
    b = np.cross(f, u); R = np.c_[u, b, f]
    if roll: R = Rot.from_rotvec(u * np.radians(roll)).as_matrix() @ R
    return R
def T_of(p):
    T = np.eye(4); T[:3, :3] = frame(p['elev'], p['yaw'], p['tilt'], p.get('roll', 0.0)); T[:3, 3] = p['C']; return T
def apply(T, V): return V @ T[:3, :3].T + T[:3, 3]
