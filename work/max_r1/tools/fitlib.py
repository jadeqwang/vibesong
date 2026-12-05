# r15 fit: shared pieces (new UV layout, targets, differentiable renderer with the SAME shading model as godot/shaders/paint_skin.gdshader)
import sys; sys.path.insert(0, '/home/jade/Documents/vibesong/work/max_r1/tools'); sys.path.insert(0, '/home/jade/Documents/vibesong/work/max_r1/metric')
from r15lib import *
from refprep import masks as cmasks
import torch.nn.functional as F
TEX_W, TEX_H = 4096, 4096
ETEX_W, ETEX_H = 1024, 512
Y0, Y1, V0_, AXZ = 1.305, 1.615, 0.16, -0.01
YC = 1.46   # centre of the spherical face UV (x 0, y YC, z AXZ)
PHI_X = [-90.0, -62.0, 60.0, 90.0]; PHI_V = [0.0, 0.22, 0.92, 1.0]   # elevation (deg) -> v share: most texels to chin..forehead, the rest to neck / crown
SW = dict(body=(0.03, 0.05), eyebag=(0.09, 0.05), inner=(0.15, 0.05))   # flat-colour swatch centres (uv)
UV_POSE = {'u_eye-left-closure': 1.0, 'u_eye-right-closure': 1.0, 'u_mouth-open': 0.5}
LM_GEO = np.array([61,146,91,181,84,17,314,405,321,375,291,308,324,318,402,317,14,87,178,88,95,185,40,39,37,0,267,269,270,409,415,310,311,312,13,82,81,42,183,78,
          33,7,163,144,145,153,154,155,133,173,157,158,159,160,161,246,263,249,390,373,374,380,381,382,362,398,384,385,386,387,388,466,
          1,2,98,327,4,5,195,197,6,168,94,19,20,242,141,370,462,250,48,278,64,294,129,358,152,175,199,200,18])
BROW = [70,63,105,66,107,55,65,52,53,46,300,293,334,296,336,285,295,282,283,276]
EYE_L = [33,7,163,144,145,153,154,155,133,173,157,158,159,160,161,246]; EYE_R = [263,249,390,373,374,380,381,382,362,398,384,385,386,387,388,466]
def new_uvs(D):
    """per-corner UVs for Body (cylindrical face + ear islands + swatches) and Eyes (azimuthal per eye). returns body_uv (3T,2), eye_uv (3Te,2)"""
    b = D['Body']; tri = b['tri']; V = b['V'].copy(); mats = list(b['mats']); mat = b['tri_mat']
    # UVs are taken from an UNFOLDED pose (eyes closed, mouth half open) so the upper-lid fold and the inner lips get their own texels (blink / open mouth do not smear)
    kn = list(b['key_names'])
    for k, w in UV_POSE.items(): V = V + w * (b['keys'][kn.index(k)] - b['keys'][0])
    P = V[tri]                                    # T,3,3
    th = np.arctan2(P[..., 0], P[..., 2] - AXZ)   # 0 = front, + = model's left
    # seam at the back: make each triangle continuous
    span = th.max(1) - th.min(1); wrap = span > np.pi
    th = np.where(wrap[:, None] & (th < 0), th + 2 * np.pi, th)
    phi = np.degrees(np.arctan2(P[..., 1] - YC, np.sqrt(P[..., 0] ** 2 + (P[..., 2] - AXZ) ** 2)))
    u = 0.5 + th / (2 * np.pi); v = V0_ + (1 - V0_) * np.interp(phi, PHI_X, PHI_V)
    uv = np.stack([u, v], -1)
    old = b['loop_uv'][b['tri_loop']]             # T,3,2
    ear = (b['w_ears'][tri] > 0.5).all(1); left = P[..., 0].mean(1) > 0
    for side, u0 in ((left, 0.36), (~left, 0.52)):
        m = ear & side; o = old[m]; lo = o.reshape(-1, 2).min(0); hi = o.reshape(-1, 2).max(0)
        uv[m] = (o - lo) / (hi - lo) * [0.12, 0.11] + [u0, 0.02]
    isface = mat == mats.index('MH_Face')
    body = (mat == mats.index('MH_Skin')) & ~ear
    nostril = (mat == mats.index('MH_Inner')) & (b['V'][tri][:, :, 1].min(1) > 1.42)   # nostril interiors keep the skin UV (textured by the fit, soft shading instead of a flat dark slit)
    uv[body] = SW['body']; uv[mat == mats.index('MH_EyeBag')] = SW['eyebag']; uv[mat == mats.index('MH_Inner')] = SW['inner']   # r17: nostril-interior texturing reverted (it also textured the tear-duct lining: pale flaps and white specks at the eyes, ragged nose base)
    e = D['Eyes']; E = e['V']; et = e['tri']; euv = np.zeros((len(et), 3, 2))
    for s, u0 in ((1, 0.25), (-1, 0.75)):
        vm = E[:, 0] * s > 0; c = E[vm].mean(0); d = E - c; r = np.linalg.norm(d, axis=1) + 1e-9
        al = np.arccos(np.clip(d[:, 2] / r, -1, 1)); ph = np.arctan2(d[:, 1], d[:, 0])
        q = np.stack([u0 + 0.24 * (al / np.pi) * np.cos(ph), 0.5 + 0.48 * (al / np.pi) * np.sin(ph)], 1)
        tm = vm[et].all(1); euv[tm] = q[et[tm]]
    return uv.reshape(-1, 2).astype(np.float32), euv.reshape(-1, 2).astype(np.float32), dict(face=isface, ear=ear, body=body)
def defreckle(bgr, m):
    med = cv2.medianBlur(bgr, 11); g = cv2.cvtColor(bgr, cv2.COLOR_BGR2GRAY).astype(np.int16); gm = cv2.cvtColor(med, cv2.COLOR_BGR2GRAY).astype(np.int16)
    feat = cv2.dilate((m['dark'] | m['sclera'] | m['lips'] | ~m['face']).astype(np.uint8), np.ones((13, 13), np.uint8)).astype(bool)
    spot = ((gm - g) > 5) & ~feat
    spot = cv2.dilate(spot.astype(np.uint8), np.ones((3, 3), np.uint8)).astype(bool)
    out = bgr.copy(); out[spot] = med[spot]
    return out, spot
def target(view):
    """dict: img (defreckled, float RGB 0..1 tensor), face/bg/other masks, w_photo (0 on hair strands crossing the face), lm"""
    bgr = cv2.imread(f'{R2}/{view}.png'); m = cmasks(bgr); img, spot = defreckle(bgr, m)
    p = f'{W15}/metric/ref/{view}_mp.npy'; lm = np.load(p) if os.path.exists(p) and 'profile' not in view else None
    H, W = bgr.shape[:2]; zone = np.zeros((H, W), np.uint8)
    if lm is not None:
        for idx, dil in ((BROW[:10], 14), (BROW[10:], 14), (EYE_L, 30), (EYE_R, 30)):
            z = np.zeros((H, W), np.uint8); cv2.fillConvexPoly(z, cv2.convexHull(lm[idx, :2].astype(np.int32)), 1); zone |= cv2.dilate(z, np.ones((dil, dil), np.uint8))
        nz = np.zeros((H, W), np.uint8); cv2.circle(nz, (int(lm[2, 0]), int(lm[2, 1])), 40, 1, -1); zone |= nz   # nostrils
    else:
        rows = m['face'][404:665]; cx = np.nonzero(rows.any(0))[0]
        if 'profile_l' in view: zone[320:450, cx.min():cx.min() + 150] = 1
        else: zone[320:450, cx.max() - 150:cx.max()] = 1
    # strands: dark pixels in the face connected to the hair, outside the brow/eye zones
    dk = (m['dark'] | m['other']).astype(np.uint8); dk[zone > 0] = 0
    n, lab = cv2.connectedComponents(dk, connectivity=8)
    hair_labels = np.unique(lab[m['other'] & (zone == 0)])
    strand = np.isin(lab, hair_labels[hair_labels > 0]) & m['face']
    strand = cv2.dilate(strand.astype(np.uint8), np.ones((7, 7), np.uint8)).astype(bool)
    edge_other = cv2.dilate(m['other'].astype(np.uint8), np.ones((5, 5), np.uint8)).astype(bool)
    w = (m['face'] & ~strand & ~edge_other).astype(np.float32)
    # eye opening (visible eyeball): sclera + iris blob (lash lines removed by an opening), per reference view
    op = cv2.morphologyEx((m['dark'] & zone.astype(bool)).astype(np.uint8), cv2.MORPH_OPEN, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (15, 15)))
    eyebox = np.zeros((H, W), np.uint8)
    if lm is not None:
        for idx in (EYE_L, EYE_R):
            z = np.zeros((H, W), np.uint8); cv2.fillConvexPoly(z, cv2.convexHull(lm[idx, :2].astype(np.int32)), 1); eyebox |= cv2.dilate(z, np.ones((25, 25), np.uint8))
    else: eyebox = zone.copy(); eyebox[:375] = 0
    eye = cv2.morphologyEx(((m['sclera'] | (op > 0)) & (eyebox > 0)).astype(np.uint8), cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (33, 33)))
    eye_in = cv2.erode(eye, np.ones((5, 5), np.uint8)); lash = (m['dark'] & (eyebox > 0)).astype(np.uint8)
    eye_out = (cv2.dilate(eye | lash, np.ones((7, 7), np.uint8)) == 0) & m['face']
    return dict(view=view, eye_in=eye_in > 0, eye_out=eye_out, img=T(img[..., ::-1].copy() / 255.0), raw=bgr, face=m['face'], bg=m['bg'], other=m['other'], w=w, lm=lm, zone=zone > 0, masks=m)
def sh9(n):
    x, y, z = n[..., 0], n[..., 1], n[..., 2]
    return torch.stack([torch.ones_like(x), y, z, x, x * y, y * z, 3 * z * z - 1, x * z, x * x - y * y], -1)
def vnormals(V, tri, zero_unused=False):
    f = torch.linalg.cross(V[tri[:, 1]] - V[tri[:, 0]], V[tri[:, 2]] - V[tri[:, 0]])
    n = torch.zeros_like(V); n = n.index_add(0, tri[:, 0], f).index_add(0, tri[:, 1], f).index_add(0, tri[:, 2], f)
    used = torch.zeros(len(V), device=V.device).index_fill(0, tri.reshape(-1), 1.0)[:, None]   # vertices of no triangle (bag-only): zero normal, and no 1/0 gradient
    # bag-only vertices get a constant forward normal (never zero: a zero normal interpolated across a triangle makes normalize() gradients explode)
    out = F.normalize(n + (1 - used) * torch.tensor([0.0, 0.0, 1.0], device=V.device), dim=1)
    return out if not zero_unused else out * used
def rot_xy(pitch, yaw):
    cy, sy, cp, sp = torch.cos(yaw), torch.sin(yaw), torch.cos(pitch), torch.sin(pitch); o = torch.zeros_like(yaw); l = torch.ones_like(yaw)
    Ry = torch.stack([cy, o, sy, o, l, o, -sy, o, cy]).reshape(3, 3); Rx = torch.stack([l, o, o, o, cp, -sp, o, sp, cp]).reshape(3, 3)
    return Ry @ Rx
class Scene:
    """Body (deformable) + Eyes (rigid per eye, per-view gaze). One raster pass; skin = tex * SH(view normal) in linear, eyes unlit."""
    def __init__(s, npz, shapes=None):
        s.D = load(npz); b = s.D['Body']; e = s.D['Eyes']
        s.V0 = T(b['V']); s.nb = len(b['V'])
        if shapes:
            kn = list(b['key_names']); d = np.zeros_like(b['V'])
            for k, w in shapes.items(): d += w * (b['keys'][kn.index(k)] - b['keys'][0])
            s.dshape = T(d)
        else: s.dshape = None
        s.btri = T(b['tri'], torch.int64); s.E0 = T(e['V']); s.etri = T(e['tri'], torch.int64)
        buv, euv, s.cls = new_uvs(s.D); s.buv = T(buv); s.euv = T(euv)
        nT = len(b['tri']); nE = len(e['tri'])
        # corner-expanded mesh: positions gathered from [body verts ; eye verts]
        s.vid = torch.cat([s.btri.reshape(-1), s.etri.reshape(-1) + s.nb]); s.ctri = torch.arange((nT + nE) * 3, device=DEV, dtype=torch.int32).reshape(-1, 3)
        s.cuv = torch.cat([s.buv, s.euv]); s.is_eye_tri = torch.cat([torch.zeros(nT, device=DEV), torch.ones(nE, device=DEV)])
        mats = list(b['mats']); mm = b['tri_mat']
        s.tri_inner = T(np.isin(mm, [mats.index('MH_Inner'), mats.index('MH_EyeBag')]).astype(np.float32))
        s.tri_eyebag = torch.cat([T((mm == mats.index('MH_EyeBag')).astype(np.float32)), torch.zeros(len(e['tri']), device=DEV)])   # Max: eye-socket lining drawn double-sided (no cull)
        s.ntri = s.btri[s.tri_inner < 0.5]   # normals from skin triangles only: the hidden mouth/eye bags hang off the lip and lid edges and would bend those normals inward (Blender/Godot cannot reproduce that)
        s.eye_side = T((e['V'][:, 0] > 0).astype(np.float32))    # 1 = model's left (+x)
        s.ec0 = torch.stack([s.E0[s.eye_side > 0.5].mean(0), s.E0[s.eye_side < 0.5].mean(0)])
        # shared-vertex topology for the position-only (antialias) pass
        s.ptri = torch.cat([s.btri, s.etri + s.nb]).int()
    def eyes(s, ec, es, gaze):
        """ec (2,3) centres, es (2,) scale, gaze (2,) pitch,yaw (rad) shared by both eyes"""
        R = rot_xy(gaze[0], gaze[1]); out = torch.zeros_like(s.E0)
        for i, m in enumerate((s.eye_side > 0.5, s.eye_side < 0.5)):
            out = torch.where(m[:, None], (s.E0 - s.ec0[i]) * es[i] @ R.T + ec[i], out)
        return out
    def render(s, Vb, Ve, cam, tex, etex, sh, res=1024, sw=None):
        """returns color (H,W,3 sRGB), skin soft mask, eye soft mask, raster"""
        V = torch.cat([Vb, Ve]); clip, pix, _ = project(V, cam, res)
        c = clip.clone(); c[:, 1] = -c[:, 1]
        B = cam_basis(cam['yaw'], cam['pitch'], cam['roll'])
        # back-face culling like the Godot material (cull_back): the back of the lips / lid folds sits <1 mm behind the front skin, shares its texels,
        # and without culling it wins the depth test in places and gets shaded with an inward normal (the "orange triangles" and torn lids of r15)
        with torch.no_grad():
            fnz = (torch.cross(V[s.ptri[:, 1]] - V[s.ptri[:, 0]], V[s.ptri[:, 2]] - V[s.ptri[:, 0]], dim=1) @ B.T)[:, 2]
            keep = torch.nonzero((fnz > 0) | (s.is_eye_tri > 0.5))[:, 0]   # (Max: tried no-cull on the eye-socket lining: the profile "hole" is the dark socket swatch, not a gap; reverted)
        ptri = s.ptri[keep]; ctri = s.ctri[keep]; is_eye_t = s.is_eye_tri[keep]
        rast, db = dr.rasterize(ctx(), c[None], ptri, (res, res))
        tl = (rast[0, ..., 3].long() - 1).clamp(min=0); tid = keep[tl]; cov = (rast[..., 3:4] > 0).float()
        uv, uvd = dr.interpolate(s.cuv[None], rast, ctri, rast_db=db, diff_attrs='all')
        nb = vnormals(Vb, s.ntri); nrm = torch.cat([nb, torch.zeros_like(Ve)])
        nv, _ = dr.interpolate((nrm @ B.T)[None], rast, ptri); nv = F.normalize(nv, dim=-1)
        is_eye = is_eye_t[tl][None, ..., None] * cov
        alb = dr.texture(tex[None], uv, uvd, filter_mode='linear-mipmap-linear', boundary_mode='wrap', max_mip_level=2)
        shade = (sh9(nv)[..., None] * sh[None, None, None]).sum(-2)          # sh: (9,3)
        skin = lin2srgb(srgb2lin(alb.clamp(0, 1)) * shade.clamp(min=0.0))
        eye = dr.texture(etex[None], uv, uvd, filter_mode='linear-mipmap-linear', boundary_mode='clamp', max_mip_level=4)
        col = torch.where(is_eye > 0.5, eye, skin) * cov
        col = dr.antialias(col, rast, c[None], ptri)
        m_all = dr.antialias(cov, rast, c[None], ptri)
        m_eye = dr.antialias(is_eye, rast, c[None], ptri)
        rast_g = rast.clone(); rast_g[..., 3] = torch.where(rast[..., 3] > 0, (tid + 1).float()[None], rast[..., 3])   # global triangle ids for callers
        return col[0], m_all[0, ..., 0], m_eye[0, ..., 0], dict(rast=rast_g, uv=uv, tid=tid, cov=cov[0, ..., 0], pix=pix, nz=torch.where(is_eye[0, ..., 0] > 0.5, torch.ones_like(nv[0, ..., 2]), nv[0, ..., 2]))
def precond(V0, tri, free_w, lam):
    """dense (I + lam L)^-1 on vertices with free_w > 0 (uniform graph Laplacian)"""
    idx = torch.nonzero(free_w > 0)[:, 0]; n = len(idx); remap = -torch.ones(len(V0), dtype=torch.long, device=DEV); remap[idx] = torch.arange(n, device=DEV)
    e = torch.cat([tri[:, [0, 1]], tri[:, [1, 2]], tri[:, [2, 0]]]); e = remap[e]; e = e[(e >= 0).all(1)]
    A = torch.zeros(n, n, device=DEV, dtype=torch.float64); A[e[:, 0], e[:, 1]] = 1; A[e[:, 1], e[:, 0]] = 1
    L = torch.diag(A.sum(1)) - A
    Minv = torch.linalg.inv(torch.eye(n, device=DEV, dtype=torch.float64) + lam * L).float()
    return idx, Minv, L.float()


def strand_mask(clean, eye_in):
    """r17: thin near-black hair wisps drawn over skin (curtain strands across brow tails and temples). Thin = removed by a 5 px opening; brows and lid lines are thicker and stay."""
    dk = (clean.max(-1) < 125).astype(np.uint8); thick = cv2.morphologyEx(dk, cv2.MORPH_OPEN, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5)))
    st_ = dk & (1 - cv2.dilate(thick, np.ones((7, 7), np.uint8))) & (1 - cv2.dilate(eye_in.astype(np.uint8), np.ones((23, 23), np.uint8)))
    return cv2.dilate(st_, np.ones((5, 5), np.uint8))
