# Pose body (+ hair) + garments to the solved A-pose and project at the solved body cameras (CPU), for silhouette fitting.
# Garment skin weights = barycentric blend of the nearest Body triangle's vertex weights (same as the later glTF skin).
import sys, json, numpy as np, torch, trimesh, cv2
sys.path.insert(0, '/home/jade/Documents/vibesong/work/max_r1/tmp/collab_clothes/cam')
sys.path.insert(0, '/home/jade/Documents/vibesong/work/max_r1/tmp/collab_clothes/torso/tools')
import xmc_cam_solve as cs
from xmc_floor import project
from xmc_glb import GLB
D = '/home/jade/Documents/vibesong/work/max_r1/tmp/collab_clothes'
CAM = json.load(open(f'{D}/cam/xmc_body_cams.json'))
Q = torch.tensor([np.radians(CAM['pose_deg'][k]) for k in ['abdL', 'flexL', 'elbowL', 'abdR', 'flexR', 'elbowR', 'legL', 'legR']] + [0.0], dtype=torch.float64)
def body_from_glb(path):
    g = GLB(path); pr = g.J['meshes'][0]['primitives'][0]
    P = g.get(pr['attributes']['POSITION']).astype(float); return np.stack([P[:, 0], -P[:, 2], P[:, 1]], 1), g.get(pr['indices']).reshape(-1, 3)
def garment_weights(G, GF, X, WB):
    m = trimesh.Trimesh(G, GF, process=False); cp, d, t = trimesh.proximity.closest_point(m, X)
    bc = trimesh.triangles.points_to_barycentric(m.triangles[t], cp)
    W = (WB[GF[t]] * bc[:, :, None]).sum(1)
    return W / W.sum(1, keepdims=True)
def pose_points(X, W, q=Q):
    Gs, Gt = cs.pose_transforms(q); Gs, Gt = Gs.numpy(), Gt.numpy()
    return np.einsum('nb,bij,nj->ni', W, Gs, X) + W @ Gt
def cam_params(v):
    c = CAM['views'][v]; return torch.tensor([np.radians(c['yaw']), np.radians(c['pitch']), np.radians(c['roll']), c['scale_px_per_m'], c['tx'], c['ty']], dtype=torch.float64)
def proj(X, v): return project(torch.tensor(X), cam_params(v)).numpy()
def raster(xy, F, shape):
    # one fillConvexPoly per triangle (a single fillPoly over many overlapping triangles cancels overlaps -> wireframe holes)
    m = np.zeros(shape, np.uint8); P = np.round(xy[F] * 4).astype(np.int32)
    for t in P: cv2.fillConvexPoly(m, t, 255, lineType=cv2.LINE_8, shift=2)
    return m > 0
def body_weights_glb(path):
    g = GLB(path); pr = g.J['meshes'][0]['primitives'][0]
    J = g.get(pr['attributes']['JOINTS_0']).astype(int); Wt = g.get(pr['attributes']['WEIGHTS_0']).astype(float)
    if Wt.max() > 1.5: Wt = Wt / 255.0
    skin = g.J['skins'][[i for i, n in enumerate(g.J['nodes']) if n.get('mesh') == 0 and 'skin' in n][0] if False else 0]
    node_names = [g.J['nodes'][j]['name'] for j in skin['joints']]
    idx = np.array([cs.bi.get(nm, -1) for nm in node_names]); assert (idx[np.unique(J)] >= 0).all(), 'unknown joint'
    W = np.zeros((len(J), len(cs.names)))
    for c in range(4): np.add.at(W, (np.arange(len(J)), idx[J[:, c]]), Wt[:, c])
    return W / W.sum(1, keepdims=True)
# drawing classes (body_turn.png): shirt (pale/blue-white stripes), jeans (saturated mid blue), shoes (cream, bottom), skin, hair
def drawing_classes():
    im = cv2.imread('/home/jade/Documents/vibesong/assets/concepts/max_turn_r1/body_turn.png')
    hsv = cv2.cvtColor(im, cv2.COLOR_BGR2HSV).astype(int); lab = cv2.cvtColor(im, cv2.COLOR_BGR2LAB).astype(int)
    fig = np.zeros(im.shape[:2], bool)
    for v in ('front', 'q34', 'side', 'back'): fig |= cv2.imread(f'{D}/cam/xmc_mask_{v}.png', 0) > 0
    H, S, V = hsv[..., 0], hsv[..., 1], hsv[..., 2]
    jeans = fig & (H > 95) & (H < 125) & (S > 70) & (V < 200)
    hair = fig & (V < 70)
    skin = fig & (H >= 3) & (H <= 22) & (S > 55) & (V > 90)
    rows = np.arange(im.shape[0])[:, None] * np.ones(im.shape[1])[None]
    shoes = fig & (rows > 820) & ~jeans & ~skin & ~hair
    shirt = fig & ~jeans & ~hair & ~skin & ~shoes & (rows < 640)
    k = np.ones((5, 5), np.uint8)
    cl = {n: cv2.morphologyEx(cv2.morphologyEx(m.astype(np.uint8), cv2.MORPH_OPEN, k), cv2.MORPH_CLOSE, k) > 0 for n, m in
          dict(shirt=shirt, jeans=jeans, shoes=shoes, skin=skin, hair=hair).items()}
    return im, cl

def garment_weights_anchor(S, WB):
    """skin weights from the normal-agreeing anchor triangle saved by xmc_transfer (right leg stays on the right leg)"""
    F = S['gfaces'][S['t_an']]; W = (WB[F] * S['bca'][:, :, None]).sum(1)
    return W / W.sum(1, keepdims=True)
