"""r4_cleanup.py SKIN_IN SKIN_OUT [json]: geometry-aware clean-up of a projected face texture (both routes):
- lid margins: head texels within `lid_d` of an eyeball surface: upper lid -> lash ink (one crisp line along the whole margin,
  incl. the margin's thickness faces), lower lid -> skin (no ragged bits);
- lower-lid specks: dark texels below the eye centre within `lower_r` of the eyeball (outside the margin) -> skin;
- mouth seam: texels within `seam_h` of the lip seam (inside the mouth corners) -> lip-line colour; mouth-bag texels
  (behind the lip surface) -> dark rose. Skin fill = normalised-convolution of nearby clean texels."""
import sys, os, json, numpy as np
from PIL import Image
from scipy import ndimage as ndi
from scipy.spatial import cKDTree
sys.path.insert(0, os.path.dirname(__file__)); from r4_lib import load_dump
a = sys.argv[1:]; C = json.loads(a[2]) if len(a) > 2 else {}
D = C.get('dump', 'out/jade_r4/dump'); U = np.load(C.get('uvmaps', os.path.join(D, 'uvmaps_2048.npz')))
pos, nrm, valid = U['pos'], U['nrm'], U['valid']; RES = pos.shape[0]
tex = np.asarray(Image.open(a[0]).convert('RGB')).astype(float) / 255
J = np.array(json.load(open(C.get('corr', '/home/jade/Documents/vibesong/bakeoff/face_mh/out/jade/fit/corr.json')))['J3'])
def fill(t, bad, sig=5):
    ok = valid & ~bad; num = np.stack([ndi.gaussian_filter(t[..., k] * ok, sig) for k in range(3)], -1)
    den = ndi.gaussian_filter(ok.astype(float), sig)[..., None]; return np.where(bad[..., None], num / np.maximum(den, 1e-6), t)
out = tex.copy(); rep = {}
P = pos.reshape(-1, 3)
for side in ('L', 'R'):
    e = load_dump(os.path.join(D, f'dump_Eye.{side}.npz'))['sk_Basis']; ec = (e.max(0) + e.min(0)) / 2
    kd = cKDTree(e); d, _ = kd.query(P, distance_upper_bound=0.01); d = d.reshape(RES, RES)
    near = valid & (d < C.get('lid_d', 0.0009)) & (np.abs(pos[..., 0] - ec[0]) < 0.03)
    upper = near & (pos[..., 2] > ec[2] + C.get('upper_off', -0.001))
    lower = near & ~upper
    ink = np.array(C.get('ink', [45, 32, 32])) / 255
    # upper margin: ink, but only where the texel is already darkish or adjacent to the lash (keeps inner corner soft)
    lum = out @ [0.3, 0.59, 0.11]
    out[upper] = out[upper] * 0.25 + ink * 0.75
    # lower lid: ragged bits -> skin; dark specks below the eye centre near the ball
    zone = valid & (d < C.get('lower_r', 0.0035)) & (pos[..., 2] < ec[2] - 0.002) & ~upper
    speck = zone & (lum < C.get('speck_lum', 0.55))
    bad = lower | speck
    out = fill(out, bad); rep[side] = dict(upper=int(upper.sum()), lower=int(lower.sum()), specks=int(speck.sum()))
# mouth seam
seam_z = float(np.nanmean(J[[13, 14, 78, 308]][:, 2])); c0, c1 = J[61][0], J[291][0]; cxm = (c0 + c1) / 2; hw = abs(c1 - c0) / 2
lip_y = float(np.nanmean(J[[13, 14]][:, 1]))
inx = np.abs(pos[..., 0] - cxm) < hw * C.get('seam_frac', 0.92)
seam = valid & inx & (np.abs(pos[..., 2] - seam_z) < C.get('seam_h', 0.0004)) & (pos[..., 1] < lip_y + 0.004)
cov = np.asarray(Image.open(C['cover']).convert('L')).astype(float) / 255 if C.get('cover') else np.ones((RES, RES))
bag = valid & (np.abs(pos[..., 0] - cxm) < hw + 0.002) & (np.abs(pos[..., 2] - seam_z) < 0.008) & (cov < 0.004) & (pos[..., 1] > lip_y) & (pos[..., 1] < lip_y + 0.03)
lc = np.array(C.get('lip_line', [150, 82, 84])) / 255
w = np.clip(1 - np.abs(pos[..., 0] - cxm) / (hw * C.get('seam_frac', 0.92)), 0, 1) ** 0.5
out[seam] = out[seam] * (1 - 0.8 * w[seam, None]) + lc * 0.8 * w[seam, None]
deep = (pos[..., 1] > lip_y + C.get('bag_deep', 0.004)) & (np.abs(pos[..., 0] - cxm) < hw * C.get('bag_deep_frac', 0.6))
out[bag & deep] = np.array(C.get('bag', [120, 60, 66])) / 255
out[bag & ~deep] = np.array(C.get('bag_near', [214, 150, 148])) / 255
# nostrils: soften dark paint round the nostrils (Jade: speck by the left nostril)
for ni in (98, 327):
    c = J[ni]; m = valid & (np.linalg.norm(pos - c, axis=-1) < C.get('nostril_r', 0.0035))
    l2 = out @ [0.3, 0.59, 0.11]; dk = m & (l2 < C.get('nostril_lum', 0.62))
    sk_ = fill(out, dk, 4); out = np.where(dk[..., None], out * (1 - C.get('nostril_soft', 0.7)) + sk_ * C.get('nostril_soft', 0.7), out)
    rep[f'nostril{ni}'] = int(dk.sum())
# grazing texels round the mouth corners and nostrils (geometric flaps): take the colour of the facing skin nearby
fz = -nrm[..., 1]
mbox = valid & (np.abs(pos[..., 0] - cxm) < hw + 0.003) & (np.abs(pos[..., 2] - seam_z) < 0.004) & (pos[..., 1] < lip_y + 0.006) & ~seam
nbox = valid & (np.linalg.norm(pos[..., [0, 2]] - J[1][[0, 2]], axis=-1) < 0.013) & (pos[..., 2] < J[1][2] + 0.002) & (pos[..., 1] < J[1][1] + 0.016)
gr = (mbox | nbox) & (fz < C.get('graze', 0.3))
out = fill(out, gr, 3); rep['grazing'] = int(gr.sum())
rep['seam'] = int(seam.sum()); rep['bag'] = int(bag.sum())
inv = ~valid; _, (iy, ix) = ndi.distance_transform_edt(inv, return_indices=True); out = out[iy, ix]
Image.fromarray((np.clip(out, 0, 1) * 255).astype(np.uint8)).save(a[1]); print('CLEANUP', rep)
