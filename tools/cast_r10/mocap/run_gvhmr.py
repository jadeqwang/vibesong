# walk_mocapB: GVHMR (zju3dv, SIGGRAPH Asia 2024) on one reference clip, EVERY person track (not just the biggest).
# Run from out/dev/mocap_r12/run (inputs/checkpoints -> ../dl/ckpt):  ../venv/bin/python ../work/run_gvhmr.py <video> <outdir> [min_cover]
# No SMPL / SMPL-X body model files are used: GVHMR only needs the SMPL-X joint skeleton (get_skeleton + parents) at inference
# (EnDecoder.fk_v2 for the static-joint / IK post-processing). That is stubbed with a FIXED neutral skeleton (22 joints) taken from the
# SMPL-H rest pose of our HY-Motion glb (work/rest22.json), so betas are ignored. Output per track: smpl_<id>.pt with the global and
# in-camera SMPL-X params (global_orient, body_pose 21x3, transl, betas), K, bbx and the ViTPose 2D keypoints.
import sys, json, os
from pathlib import Path
import numpy as np
import torch
import torch.nn as nn

HERE = Path(__file__).resolve().parent
REST = torch.tensor(json.load(open(HERE / 'rest22.json')), dtype=torch.float32)  # (22, 3) metres, SMPL frame (y up, z fwd, +x = left)
PARENTS22 = [-1, 0, 0, 0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 9, 9, 12, 13, 14, 16, 17, 18, 19]


class FixedSkel(nn.Module):
    """stand-in for SmplxLiteV437Coco17: parents + get_skeleton only (no vertices; training losses are never called)"""
    def __init__(self):
        super().__init__()
        p = torch.tensor(PARENTS22 + [0] * 33, dtype=torch.long)
        self.register_buffer('parents', p, False)
        self.register_buffer('J_template', torch.cat([REST, REST[:1].repeat(33, 1)]), False)

    def get_skeleton(self, betas):
        return self.J_template.to(betas.device).expand(*betas.shape[:-1], 55, 3)


import hmr4d.utils.smplx_utils as su
_orig = su.make_smplx
su.make_smplx = lambda type='neu_fullpose', **kw: FixedSkel() if type == 'supermotion_v437coco17' else _orig(type, **kw)

from hydra import initialize_config_module, compose
from hmr4d.configs import register_store_gvhmr
from hmr4d.utils.video_io_utils import get_video_lwh
from hmr4d.utils.preproc import Tracker, Extractor, VitPoseExtractor
from hmr4d.utils.geo.hmr_cam import get_bbx_xys_from_xyxy, estimate_K
from hmr4d.utils.geo_transform import compute_cam_angvel
from hmr4d.utils.seq_utils import get_frame_id_list_from_mask, linear_interpolate_frame_ids, frame_id_to_mask, rearrange_by_mask
from hmr4d.utils.net_utils import moving_average_smooth
from hmr4d.model.gvhmr.gvhmr_pl_demo import DemoPL
import hydra

video, outdir = sys.argv[1], Path(sys.argv[2]); min_cover = float(sys.argv[3]) if len(sys.argv) > 3 else 0.6
outdir.mkdir(parents=True, exist_ok=True)
# STATIC=1: GVHMR's static-camera post-process (travel from the in-camera translation: wrong when the camera tracks the subject);
# STATIC=0 (default): zero camera rotation, travel from the network's velocities + the planted-foot post-process
STATIC = os.environ.get('STATIC', '0') == '1'
L, W, H = get_video_lwh(video)
print(f'[gvhmr] {video}: {L} frames {W}x{H}')

# ---- tracks (all people)
trk_path = outdir / 'tracks.pt'
if trk_path.exists(): tracks = torch.load(trk_path)
else:
    tracker = Tracker(); hist = tracker.track(video)
    id2f, id2b, ids = tracker.sort_track_length(hist, video)
    tracks = {}
    for tid in ids:
        fr = torch.tensor(id2f[tid]); bb = torch.tensor(id2b[tid])
        if len(fr) < min_cover * L: continue
        mask = frame_id_to_mask(fr, L); b = rearrange_by_mask(bb, mask); miss = get_frame_id_list_from_mask(~mask)
        b = linear_interpolate_frame_ids(b, miss)
        # frames before the first / after the last detection: hold the nearest box
        f0, f1 = int(fr.min()), int(fr.max()); b[:f0] = b[f0]; b[f1 + 1:] = b[f1]
        b = moving_average_smooth(b, window_size=5, dim=0); b = moving_average_smooth(b, window_size=5, dim=0)
        tracks[int(tid)] = {'bbx_xyxy': b.float(), 'cover': len(fr) / L, 'frames': fr}
    torch.save(tracks, trk_path); del tracker
print('[gvhmr] tracks:', {k: (round(v['cover'], 2), [round(x) for x in v['bbx_xyxy'][0].tolist()]) for k, v in tracks.items()})

if os.environ.get('TRACK_ONLY'): sys.exit(0)
with initialize_config_module(version_base='1.3', config_module='hmr4d.configs'):
    register_store_gvhmr()
    cfg = compose(config_name='demo', overrides=[f'video_name={Path(video).stem}', 'static_cam=True', 'verbose=False', 'use_dpvo=False'])
model = hydra.utils.instantiate(cfg.model, _recursive_=False)
model.load_pretrained_model(cfg.ckpt_path); model = model.eval().cuda()

vp = VitPoseExtractor(); ex = Extractor()
K = estimate_K(W, H).repeat(L, 1, 1)
for tid, tr in tracks.items():
    o = outdir / f'smpl_{tid}.pt'
    if o.exists(): continue
    bbx_xys = get_bbx_xys_from_xyxy(tr['bbx_xyxy'], base_enlarge=1.2).float()
    kp2d = vp.extract(video, bbx_xys)
    feat = ex.extract_video_features(video, bbx_xys)
    data = {'length': torch.tensor(L), 'bbx_xys': bbx_xys, 'kp2d': kp2d, 'K_fullimg': K, 'cam_angvel': compute_cam_angvel(torch.eye(3).repeat(L, 1, 1)), 'f_imgseq': feat}
    with torch.no_grad():
        pred = model.predict(data, static_cam=STATIC)
    sc = pred['net_outputs']['static_conf_logits'][0].detach().cpu()
    res = {'global': {k: v.detach().cpu() for k, v in pred['smpl_params_global'].items()}, 'incam': {k: v.detach().cpu() for k, v in pred['smpl_params_incam'].items()},
           'K': K[0], 'bbx_xyxy': tr['bbx_xyxy'], 'bbx_xys': bbx_xys, 'kp2d': kp2d, 'static_conf_logits': sc, 'cover': tr['cover'], 'size': (W, H), 'L': L}
    torch.save(res, o); print(f'[gvhmr] track {tid}: saved {o}')
print('[gvhmr] done')
