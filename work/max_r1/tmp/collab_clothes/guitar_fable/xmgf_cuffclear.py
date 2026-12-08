# xmgf: band-vs-skin clearance at the roll band, rest or posed. For each skin vertex inside the band's t range: signed distance to the MaxShirt surface
# (trimesh; + = skin inside the cloth tube... reported as radial margin = nearest band vertex radius - skin radius about the local skin centre).
# usage: xmgf_cuffclear.py BASE.glb [POSE.json]
import sys, os, json, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from xmg_rig import Rig
r = Rig(sys.argv[1], meshes=('MaxBody', 'MaxShirt')); pose = json.load(open(sys.argv[2]))['pose'] if len(sys.argv) > 2 else {}
B0 = r.M['MaxBody']['P']; S0 = r.M['MaxShirt']['P']; B = r.skin('MaxBody', pose); S = r.skin('MaxShirt', pose)
for sd, nm in ((1, 'Left'), (-1, 'Right')):
    a0 = r.pos[nm + 'Arm']; ax = r.pos[nm + 'Hand'] - a0; ax /= np.linalg.norm(ax)
    mb = B0[:, 0] * sd > 0.2; ms = S0[:, 0] * sd > 0.2; tb = (B0[mb] - a0) @ ax; t_s = (S0[ms] - a0) @ ax; tc = t_s[S0[ms][:, 0] * sd > 0.25].max()
    Bp = B[mb]; Sp = S[ms]; out = []
    for lo in np.arange(tc - 0.07, tc + 0.001, 0.01):
        kb = (tb >= lo) & (tb < lo + 0.01); ks = (t_s >= lo - 0.012) & (t_s < lo + 0.022)
        if kb.sum() < 4 or ks.sum() < 4: out.append('  .  '); continue
        c = Bp[kb].mean(0); n_ = np.linalg.svd(Bp[kb] - c)[2][2]                       # slice plane normal ~ limb axis (posed)
        def pol(P): q = P - c; q = q - np.outer(q @ n_, n_); e1 = np.linalg.svd(Bp[kb] - c)[2][0]; e2 = np.cross(n_, e1); return np.linalg.norm(q, axis=1), np.arctan2(q @ e2, q @ e1)
        rb, ab = pol(Bp[kb]); rs, as_ = pol(Sp[ks]); worst = 9
        for r_, a_ in zip(rb, ab):
            da = np.abs((as_ - a_ + np.pi) % (2 * np.pi) - np.pi); k = da < np.radians(25)
            if k.any(): worst = min(worst, rs[k].min() - r_)
        out.append('%+5.0f' % (worst * 1000))
    print(nm, 'rest' if not pose else 'posed', 'band end t %.3f | min (cloth r - skin r) mm per 1 cm slice, last = cuff end:' % tc, ' '.join(out))
