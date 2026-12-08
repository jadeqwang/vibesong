# CPU preview: posed MaxBody + garments + guitar (no metal) from front / q34 / side. usage: xmg_preview.py POSE.json SHOTNAME PLACE.json OUT.jpg
import sys, json, numpy as np, cv2
sys.path.insert(0, __file__.rsplit('/', 1)[0])
from xmg_rig import Rig; import xmg_guitar as G, xmg_place as PL, xmg_cpuview as CV
from scipy.spatial.transform import Rotation as Rot
def scene(r, pose, T, metal=False, extra=()):
    Ms = r.mats(pose); parts = []
    for n, c in (('MaxBody', (225, 180, 150)), ('MaxShirt', (170, 190, 225)), ('MaxJeans', (70, 100, 160)), ('MaxShoes', (230, 225, 210))):
        parts.append(dict(V=r.skin(n, pose, Ms), F=r.M[n]['F'], rgb=c))
    cols = dict(GuitarBody=(215, 165, 95), GuitarNeck=(222, 180, 110), GuitarBoard=(70, 45, 30), GuitarGuard=(235, 230, 215), GuitarBlack=(20, 20, 20), GuitarMetal=(160, 160, 165))
    for p in G.parts():
        if p['name'] == 'GuitarMetal' and not metal: continue
        parts.append(dict(V=PL.apply(T, p['V']), F=p['F'], rgb=cols[p['name']]))
    return parts + list(extra)
def cam(yaw, pitch=0):
    # camera at yaw (deg, viewer convention: yaw 0 = in front looking -z); image x right, y down, z depth
    R0 = np.array([[1, 0, 0], [0, -1, 0], [0, 0, -1.0]])
    return R0 @ Rot.from_euler('YX', [-yaw, 0], degrees=True).as_matrix() if not pitch else R0 @ Rot.from_euler('XY', [pitch, -yaw], degrees=True).as_matrix()
if __name__ == '__main__':
    PJ, NAME, PLJ, OUT = sys.argv[1:5]
    import os; r = Rig(os.environ.get('XMG_BUILD', '/home/jade/Documents/vibesong/work/max_r1/tmp/collab_clothes/build/xmc87.glb'))
    pose = [s for s in json.load(open(PJ)) if s['name'] == NAME][0]['pose']; T = PL.T_of(json.load(open(PLJ)))
    P = scene(r, pose, T)
    c0 = np.array([0.05, 1.0, 0.0])
    ims = [CV.view(P, cam(y), 520, 520, 600, c0=c0) for y in (0, 35, 90)]
    cv2.imwrite(OUT, np.hstack(ims)); print('PREVIEW', OUT)
