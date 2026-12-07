# Body camera solve for body_turn.png views against the pinned Max Body (aw4w), CPU only.
# Jointly fits: per view scaled-ortho camera (yaw, pitch, roll, scale, tx, ty) + ONE shared A-pose
# (arm abduction/flex, elbow flex, leg abduction, per side) to mediapipe pose landmarks; then reports
# silhouette IoU (body+hair, rasterised with cv2) vs the drawn figure mask, and vertical-extent checks.
# Out: xmc_body_cams.json (cameras + pose + scores), xmc_overlay_<view>.jpg
import numpy as np, torch, json, cv2
from xmc_floor import rot, project, weights, load, VIEWS, YAW0, BODY, FACE, FIGH
D = '/home/jade/Documents/vibesong/work/max_r1/tmp/collab_clothes/cam'
SRC = '/home/jade/Documents/vibesong/assets/concepts/max_turn_r1/body_turn.png'
Z = np.load(f'{D}/xmc_body_rest.npz')
names = list(Z['names']); bi = {n: i for i, n in enumerate(names)}
V0 = torch.tensor(Z['V']); Wv = torch.tensor(Z['W']); Jv = torch.tensor(Z['J']); H = torch.tensor(Z['H']); par = Z['par']
HV = torch.tensor(Z['HV']); F = Z['F']; HF = Z['HF']
# model landmark points ---------------------------------------------------------------
Vn = Z['V']
head = Vn[:, 2] > 1.35
nose_i = int(np.argmin(np.where(head, Vn[:, 1], 9)))
eyeZ = float(Z['H'][bi['LeftEye'], 2])
band = head & (np.abs(Vn[:, 2] - (eyeZ - 0.02)) < 0.015) & (np.abs(Vn[:, 1] - Vn[nose_i, 1] - 0.11) < 0.03)
earL = int(np.argmax(np.where(band, Vn[:, 0], -9))); earR = int(np.argmin(np.where(band, Vn[:, 0], 9)))
def footpts(side):
    fb = bi[side + 'Foot']; tb = bi[side + 'ToeBase']
    m = np.isin(Z['J'][:, 0], [fb, tb]) & (Z['W'][:, 0] > .5)
    idx = np.flatnonzero(m); low = idx[Vn[idx, 2] < 0.05]
    heel = int(low[np.argmax(Vn[low, 1])]); toe = int(low[np.argmin(Vn[low, 1])])
    return heel, toe
heelL, toeL = footpts('Left'); heelR, toeR = footpts('Right')
# landmark -> ('bone', name) or ('vert', idx)
MAP = {0: ('v', nose_i), 2: ('b', 'LeftEye'), 5: ('b', 'RightEye'), 7: ('v', earL), 8: ('v', earR),
       11: ('b', 'LeftArm'), 12: ('b', 'RightArm'), 13: ('b', 'LeftForeArm'), 14: ('b', 'RightForeArm'),
       15: ('b', 'LeftHand'), 16: ('b', 'RightHand'), 23: ('b', 'LeftUpLeg'), 24: ('b', 'RightUpLeg'),
       25: ('b', 'LeftLeg'), 26: ('b', 'RightLeg'), 27: ('b', 'LeftFoot'), 28: ('b', 'RightFoot'),
       29: ('v', heelL), 30: ('v', heelR), 31: ('v', toeL), 32: ('v', toeR)}
LW = {i: 1.0 for i in MAP}
for i in (29, 30, 31, 32): LW[i] = 0.5      # drawn shoes extend beyond the bare foot
for i in (23, 24): LW[i] = 0.5              # mediapipe hips sit off the joint under clothes
IDS = sorted(MAP)
# posing (world-axis rotations about rest joint heads, composed down the hierarchy) -------------
def axrot(axis, a):
    a = a if torch.is_tensor(a) else torch.tensor(a, dtype=torch.float64)
    c, s = torch.cos(a), torch.sin(a); o, l = torch.zeros_like(a), torch.ones_like(a)
    if axis == 'x': return torch.stack([l, o, o, o, c, -s, o, s, c]).reshape(3, 3)
    if axis == 'y': return torch.stack([c, o, s, o, l, o, -s, o, c]).reshape(3, 3)
    return torch.stack([c, -s, o, s, c, o, o, o, l]).reshape(3, 3)
def local_rots(q):
    # q: [abdL, flexL, elbowL, abdR, flexR, elbowR, legL, legR, armtwist unused]
    R = {}
    R['LeftArm'] = axrot('x', q[1]) @ axrot('y', q[0])          # lower (abduction about Y) THEN swing forward/back about X
    R['RightArm'] = axrot('x', q[4]) @ axrot('y', -q[3])
    R['LeftForeArm'] = axrot('z', q[2]); R['RightForeArm'] = axrot('z', -q[5])   # elbow bend (forearm forward)
    R['LeftUpLeg'] = axrot('y', -q[6]); R['RightUpLeg'] = axrot('y', q[7])
    if len(q) > 10:   # posture: Spine1 pitch (+ = lean back) and Neck pitch (+ = nod forward), optional
        R['Spine1'] = axrot('x', -q[9]); R['Neck'] = axrot('x', q[10])
    return R
def pose_transforms(q):
    Rl = local_rots(q); Gs, Gt = [None] * len(names), [None] * len(names)
    I = torch.eye(3, dtype=torch.float64); zero = torch.zeros(3, dtype=torch.float64)
    for b in range(len(names)):   # parents come before children in glTF import order
        Rp, tp = (I, zero) if par[b] < 0 else (Gs[par[b]], Gt[par[b]])
        if names[b] in Rl:
            Rb = Rl[names[b]]; h = H[b]
            Gs[b] = Rp @ Rb; Gt[b] = Rp @ (h - Rb @ h) + tp
        else: Gs[b], Gt[b] = Rp, tp
    return torch.stack(Gs), torch.stack(Gt)
def skin(q, verts_idx=None):
    Gs, Gt = pose_transforms(q)
    V = V0 if verts_idx is None else V0[verts_idx]; J = Jv if verts_idx is None else Jv[verts_idx]; W = Wv if verts_idx is None else Wv[verts_idx]
    out = torch.zeros_like(V)
    for k in range(4):
        out = out + W[:, k:k + 1] * (torch.einsum('nij,nj->ni', Gs[J[:, k]], V) + Gt[J[:, k]])
    return out, Gs, Gt
def landmarks(q):
    vidx = torch.tensor([MAP[i][1] for i in IDS if MAP[i][0] == 'v'])
    Vv, Gs, Gt = skin(q, vidx); out = []; k = 0
    for i in IDS:
        t, ref = MAP[i]
        if t == 'v': out.append(Vv[k]); k += 1
        else:
            b = bi[ref]; out.append(Gs[b] @ H[b] + Gt[b])
    return torch.stack(out)
if __name__ == '__main__':
    L = load(); ids = torch.tensor(IDS)
    T = {v: torch.tensor(L[v][IDS, :2]) for v in VIEWS}
    Wt = {v: torch.tensor(weights(v, L[v])[IDS] * np.array([LW[i] for i in IDS])) for v in VIEWS}
    q = torch.tensor([np.radians(45), 0, 0.1, np.radians(45), 0, 0.1, 0.03, 0.03, 0], dtype=torch.float64, requires_grad=True)
    s0 = FIGH / 1.70
    P = {v: torch.tensor([np.radians(YAW0[v]), 0, 0, s0, L[v][IDS, 0].mean(), L[v][IDS, 1].mean() - 0.0], dtype=torch.float64, requires_grad=True) for v in VIEWS}
    # init ty so the model centroid lands on the landmark centroid
    with torch.no_grad():
        X = landmarks(q)
        for v in VIEWS:
            pr = project(X, P[v]); P[v][4:6] += (T[v] - pr).mean(0)
    opt = torch.optim.Adam([q] + list(P.values()), lr=0.004)
    TOP = {v: float(np.flatnonzero((cv2.imread(f'{D}/xmc_mask_{v}.png', 0) > 0).any(1)).min()) for v in VIEWS}
    hsub = HV[::7]
    for it in range(5000):
        opt.zero_grad(); X = landmarks(q); loss = 0
        Gs_, Gt_ = pose_transforms(q); Hh = hsub @ Gs_[bi['Head']].T + Gt_[bi['Head']]
        for v in VIEWS:
            # one sheet -> one scale: tie every view's scale to the front's
            if v != 'front': loss = loss + 1e3 * ((P[v][3] - P['front'][3]) / P['front'][3]) ** 2 * 1e2
            # silhouette anchor: hair top (soft-min over projected hair verts) on the drawn figure top
            hy = project(Hh, P[v])[:, 1]; top = -torch.logsumexp(-hy / 1.0, 0)
            loss = loss + 4 * torch.sqrt((top - TOP[v]) ** 2 + 1.0)
            r = project(X, P[v]) - T[v]
            loss = loss + (Wt[v][:, None] * torch.sqrt(r ** 2 + 1.0)).sum()
        loss = loss + 50 * (q[8] ** 2)
        for v in VIEWS:   # soft priors: drawings are near eye level, figure upright (sigma 6 deg pitch, 3 deg roll)
            loss = loss + 30 * ((P[v][1] / np.radians(6)) ** 2 + (P[v][2] / np.radians(3)) ** 2)
        loss = loss + 30 * sum((q[i] / np.radians(25)) ** 2 for i in (1, 4))
        # the back view is a BACK view (back of head visible): ortho + near-symmetric figure leave a front/back mirror minimum, so prior yaw ~180
        loss = loss + 30 * ((P['back'][0] - np.pi) / np.radians(15)) ** 2
        loss.backward(); opt.step()
    # ----- report -----
    im = cv2.imread(SRC); res = {'pose_deg': {k: round(float(np.degrees(q[i].item())), 1) for i, k in enumerate(['abdL', 'flexL', 'elbowL', 'abdR', 'flexR', 'elbowR', 'legL', 'legR'])}, 'views': {}}
    with torch.no_grad():
        Vp, Gs, Gt = skin(q); Hp = torch.einsum('ij,nj->ni', Gs[bi['Head']], HV) + Gt[bi['Head']]
        X = landmarks(q)
    allr = []
    for v in VIEWS:
        p = P[v].detach()
        with torch.no_grad():
            r = (project(X, p) - T[v]).numpy(); w = Wt[v].numpy()
            pv = project(Vp, p).numpy(); ph = project(Hp, p).numpy()
        e = np.linalg.norm(r, axis=1); ok = w > 0; allr += list(e[ok])
        m = np.zeros(im.shape[:2], np.uint8)
        for t in np.round(pv[F] * 4).astype(np.int32): cv2.fillConvexPoly(m, t, 255, lineType=cv2.LINE_8, shift=2)   # per triangle: fillPoly over a list cancels overlaps
        for t in np.round(ph[HF] * 4).astype(np.int32): cv2.fillConvexPoly(m, t, 255, lineType=cv2.LINE_8, shift=2)
        dm = cv2.imread(f'{D}/xmc_mask_{v}.png', 0) > 0; mm = m > 0
        iou = (dm & mm).sum() / (dm | mm).sum()
        ys_d = np.flatnonzero(dm.any(1)); ys_m = np.flatnonzero(mm.any(1))
        # head region IoU (above the drawn neck: top 13% of the figure)
        cut = ys_d.min() + 0.13 * (ys_d.max() - ys_d.min())
        hd, hm = dm.copy(), mm.copy(); hd[int(cut):] = 0; hm[int(cut):] = 0
        res['views'][v] = dict(yaw=round(float(np.degrees(p[0].item())), 2), pitch=round(float(np.degrees(p[1].item())), 2), roll=round(float(np.degrees(p[2].item())), 2),
                               scale_px_per_m=round(float(p[3]), 2), tx=round(float(p[4]), 2), ty=round(float(p[5]), 2),
                               lm_rms_pct=round(float(np.sqrt((e[ok] ** 2).mean()) / FIGH * 100), 2), lm_max_pct=round(float(e[ok].max() / FIGH * 100), 2),
                               worst=[int(IDS[i]) for i in np.argsort(-e * ok)[:3]],
                               sil_iou_body_vs_clothed=round(float(iou), 3), sil_iou_head_region=round(float((hd & hm).sum() / max(1, (hd | hm).sum())), 3),
                               top_px_drawn_vs_model=[int(ys_d.min()), int(ys_m.min())], bottom_px_drawn_vs_model=[int(ys_d.max()), int(ys_m.max())])
        ov = im.copy(); ov[mm] = (0.55 * ov[mm] + 0.45 * np.array([60, 60, 230])).astype(np.uint8)
        cnt, _ = cv2.findContours(dm.astype(np.uint8), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE); cv2.drawContours(ov, cnt, -1, (0, 160, 0), 1)
        for (x, y), (a, b) in zip(project(X, p).numpy(), T[v].numpy()):
            cv2.line(ov, (int(x), int(y)), (int(a), int(b)), (255, 0, 0), 1); cv2.circle(ov, (int(a), int(b)), 3, (255, 0, 0), -1)
        xs = np.flatnonzero(dm.any(0)); cv2.imwrite(f'{D}/xmc_overlay_{v}.jpg', ov[:, max(0, xs.min() - 30):xs.max() + 30])
    res['ALL_lm_rms_pct'] = round(float(np.sqrt(np.mean(np.square(allr))) / FIGH * 100), 2)
    res['model_height_m'] = round(float(max(Vp[:, 2].max(), Hp[:, 2].max()) - Vp[:, 2].min()), 3)
    res['camera_model'] = 'scaled orthographic; model Z-up facing -Y (Blender coords of aw4w.glb import); image x = rotated X * s + tx, image y = -rotated Z * s + ty; R = Ry(roll) Rx(pitch) Rz(yaw)'
    json.dump(res, open(f'{D}/xmc_body_cams.json', 'w'), indent=1); print(json.dumps(res, indent=1))
