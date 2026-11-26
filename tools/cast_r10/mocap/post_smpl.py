# walk_mocapB: GVHMR SMPL params -> smoothed world joint positions + rotations (FK on the fixed rest skeleton), contacts,
# 2D projection for the debug overlay.  python post_smpl.py <gvhmr outdir> <clip.mp4> [sigma_frames]
# Writes <outdir>/take_<tid>.json (for tools/motion/mocapB_extract.mjs) and <outdir>/overlay.mp4 (skeletons on the clip).
import sys, json, subprocess
from pathlib import Path
import numpy as np
import torch
from scipy.ndimage import gaussian_filter1d
from scipy.spatial.transform import Rotation as Rot

HERE = Path(__file__).resolve().parent
REST = np.array(json.load(open(HERE / 'rest22.json')), dtype=np.float64)
PAR = [-1, 0, 0, 0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 9, 9, 12, 13, 14, 16, 17, 18, 19]
NAMES = ['Pelvis', 'L_Hip', 'R_Hip', 'Spine1', 'L_Knee', 'R_Knee', 'Spine2', 'L_Ankle', 'R_Ankle', 'Spine3', 'L_Foot', 'R_Foot', 'Neck',
         'L_Collar', 'R_Collar', 'Head', 'L_Shoulder', 'R_Shoulder', 'L_Elbow', 'R_Elbow', 'L_Wrist', 'R_Wrist']
BONES = [(i, p) for i, p in enumerate(PAR) if p >= 0]
FPS = 24.0


def smooth_quats(q, sigma):
    """q (L, 4) xyzw: hemisphere-continuous, Gaussian in time, renormalised"""
    q = q.copy()
    for i in range(1, len(q)):
        if np.dot(q[i], q[i - 1]) < 0: q[i] = -q[i]
    if sigma > 0: q = gaussian_filter1d(q, sigma, axis=0, mode='nearest')
    return q / np.linalg.norm(q, axis=1, keepdims=True)


def fk(go, bp, tr, sigma):
    """go (L,3) aa, bp (L,63) aa, tr (L,3) -> P (L,22,3), Q (L,22,4) global xyzw, local quats"""
    L = len(go); aa = np.concatenate([go[:, None], bp.reshape(L, 21, 3)], 1)
    ql = np.stack([smooth_quats(Rot.from_rotvec(aa[:, j]).as_quat(), sigma) for j in range(22)], 1)
    trs = gaussian_filter1d(tr, sigma, axis=0, mode='nearest') if sigma > 0 else tr
    P = np.zeros((L, 22, 3)); Q = np.zeros((L, 22, 4))
    for j in range(22):
        Rl = Rot.from_quat(ql[:, j])
        if PAR[j] < 0: P[:, j] = trs + REST[0]; Q[:, j] = Rl.as_quat()
        else:
            Rp = Rot.from_quat(Q[:, PAR[j]]); P[:, j] = P[:, PAR[j]] + Rp.apply(REST[j] - REST[PAR[j]]); Q[:, j] = (Rp * Rl).as_quat()
    return P, Q


def main():
    out = Path(sys.argv[1]); clip = sys.argv[2]; sigma = float(sys.argv[3]) if len(sys.argv) > 3 else 1.2
    takes = {}
    for f in sorted(out.glob('smpl_*.pt')):
        tid = int(f.stem.split('_')[1]); r = torch.load(f)
        g, c = r['global'], r['incam']
        P, Q = fk(g['global_orient'].numpy().astype(np.float64), g['body_pose'].numpy().astype(np.float64), g['transl'].numpy().astype(np.float64), sigma)
        Pc, _ = fk(c['global_orient'].numpy().astype(np.float64), c['body_pose'].numpy().astype(np.float64), c['transl'].numpy().astype(np.float64), 0)
        # floor: GVHMR's gravity-view frame is y-up; put the floor at the 5th percentile of the lowest foot point
        low = np.minimum(np.minimum(P[:, 7, 1] - 0.08, P[:, 8, 1] - 0.08), np.minimum(P[:, 10, 1] - 0.03, P[:, 11, 1] - 0.03))
        floor = float(np.percentile(low, 5))
        # the global trajectory's height drifts (a few cm over a jump): a LOCAL floor = rolling minimum of the lowest foot point
        # over 1 s, smoothed; every joint is put on it
        from scipy.ndimage import minimum_filter1d
        fl = gaussian_filter1d(minimum_filter1d(low, 25, mode='nearest'), 6, mode='nearest'); P[:, :, 1] -= fl[:, None]
        # contacts: GVHMR's static-joint logits (ankle / foot) OR (low and slow), per side; then a 2-frame majority clean-up
        sc = r['static_conf_logits'].numpy()   # (L, 6): L_Ankle, L_Foot, R_Ankle, R_Foot, L_Wrist, R_Wrist
        cont = {}
        for sd, (ia, ib, ka, kb) in {'L': (7, 10, 0, 1), 'R': (8, 11, 2, 3)}.items():
            m = (P[:, ia] + P[:, ib]) / 2; v = np.zeros(len(P)); v[1:-1] = np.linalg.norm((m[2:] - m[:-2])[:, [0, 2]], axis=1) * FPS / 2; v[0], v[-1] = v[1], v[-2]
            lowf = np.minimum(P[:, ia, 1] - 0.08, P[:, ib, 1] - 0.03)   # ankle ~8 cm, ball ~3 cm above the floor when planted
            net = np.maximum(sc[:, ka], sc[:, kb]) > 0
            heur = (lowf < 0.05) & (v < 0.75)
            cnt = net | heur
            cnt = np.convolve(cnt.astype(float), np.ones(3) / 3, mode='same') > 0.5
            cont[sd] = {'flag': cnt.astype(int).tolist(), 'net': net.astype(int).tolist(), 'heur': heur.astype(int).tolist(), 'v': np.round(v, 3).tolist(), 'h': np.round(lowf, 3).tolist()}
        K = r['K'].numpy(); uv = (Pc @ K.T); uv = uv[..., :2] / uv[..., 2:3]
        takes[tid] = {'P': P, 'uv': uv, 'kp2d': r['kp2d'].numpy(), 'cover': r['cover'], 'x0': float(r['bbx_xyxy'][:, 0].mean())}
        js = {'fps': FPS, 'names': NAMES, 'parents': PAR, 'rest': REST.round(4).tolist(), 'L': int(len(P)), 'sigma': sigma, 'floor': float(floor), 'floor_local': np.round(fl, 4).tolist(),
              'P': np.round(P, 4).tolist(), 'Q': np.round(Q, 5).tolist(), 'contact': cont, 'bbx_x_mean': takes[tid]['x0'], 'cover': r['cover'],
              'betas_mean': r['global']['betas'].mean(0).numpy().round(3).tolist()}
        json.dump(js, open(out / f'take_{tid}.json', 'w'))
        print(f'take {tid}: L {len(P)} x0 {takes[tid]["x0"]:.0f} floor {floor:.3f} pelvis y {np.median(P[:,0,1]):.2f} travel {np.linalg.norm(P[-1,0,[0,2]]-P[0,0,[0,2]]):.2f} m '
              f'contact R {np.mean(cont["R"]["flag"]):.2f} L {np.mean(cont["L"]["flag"]):.2f}')
    # ---- overlay video: SMPL joints (in-camera FK, projected) as coloured bones; ViTPose keypoints as small grey dots
    import cv2
    cap = cv2.VideoCapture(clip); W = int(cap.get(3)); H = int(cap.get(4))
    tmp = out / 'overlay_raw.avi'; wr = cv2.VideoWriter(str(tmp), cv2.VideoWriter_fourcc(*'MJPG'), FPS, (W, H))
    cols = [(60, 220, 255), (255, 140, 60), (120, 255, 120), (255, 80, 200)]
    order = sorted(takes, key=lambda k: takes[k]['x0']); i = 0
    while True:
        ok, im = cap.read()
        if not ok: break
        for n, tid in enumerate(order):
            T = takes[tid]
            if i >= len(T['uv']): continue
            u = T['uv'][i]; col = cols[n % 4]
            for a, b in BONES:
                side = (128, 128, 255) if NAMES[a].startswith('R_') else None
                cv2.line(im, tuple(int(x) for x in u[a]), tuple(int(x) for x in u[b]), side or col, max(2, W // 400), cv2.LINE_AA)
            for k in range(22): cv2.circle(im, tuple(int(x) for x in u[k]), max(3, W // 320), col, -1, cv2.LINE_AA)
            for kp in T['kp2d'][i]:
                if kp[2] > 0.5: cv2.circle(im, (int(kp[0]), int(kp[1])), 2, (90, 90, 90), -1)
            cv2.putText(im, f'track {tid}', tuple(int(x) for x in u[15] + np.array([-30, -40])), cv2.FONT_HERSHEY_SIMPLEX, 0.6 * W / 1280, col, 2)
        cv2.putText(im, f'GVHMR f{i} {i / FPS:.2f}s  (red-ish = right side)', (20, 40), cv2.FONT_HERSHEY_SIMPLEX, 0.8 * W / 1280, (20, 20, 20), 2)
        wr.write(im); i += 1
    wr.release()
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', str(tmp), '-vf', 'scale=960:-2', '-c:v', 'libx264', '-crf', '22', '-pix_fmt', 'yuv420p', str(out / 'overlay.mp4')], check=True)
    tmp.unlink()


main()
