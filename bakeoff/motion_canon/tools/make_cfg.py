# motion_canon bench: one candidate -> playthru character config + run config + follow-track shot list (Godot test bench).
#   .venv/bin/python tools/make_cfg.py <cand> <hero> [--z 0] [--yaw 14]
# Needs takes/<cand>.json + .tm.json (loco_compose) and anim/<cand>.glb (retarget --song). Camera: side 3/4 track following the
# smoothed pelvis (same rule for every candidate), 30 fps keys.
import sys, json, os, math, argparse, numpy as np
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ap = argparse.ArgumentParser(); ap.add_argument('cand'); ap.add_argument('hero'); ap.add_argument('--yaw', type=float, default=24.0)
ap.add_argument('--dist', type=float, default=3.7); ap.add_argument('--fov', type=float, default=27.0); a = ap.parse_args()
HEIGHT = {'jade': 1.6088, 'max': 1.5891, 'charlie': 1.582}
c, h = a.cand, a.hero
T = json.load(open(f'{R}/takes/{c}.json')); TM = json.load(open(f'{R}/takes/{c}.tm.json'))
rep = json.load(open(f'{R}/anim/{c}.report.json')) if os.path.exists(f'{R}/anim/{c}.report.json') else None
s = rep['scale'] if rep else 0.85
P = np.array(T['P'])[:, 0]; t = np.array(TM['song']); x = s * (P[:, 0] - P[0, 0])
cfg = {'format': 'playthru-character-v1', '_doc': f'motion_canon bench candidate {c} (tools/make_cfg.py)', 'id': h,
       'model': f'../../common/characters/{h}.glb', 'height_m': HEIGHT[h], 'timemap': f'../takes/{c}.tm.json', 'ground_y': 0.0,
       'clips': {'song': f'../anim/{c}.glb', 'song_t0': float(t[0])}, 'start_t': float(t[0]), 'present_from': -1e9, 'active_range': [float(t[0]), float(t[-1])],
       'placement': {'mode': 'fixed', 'position': [0.0, 0.0], 'yaw_deg': 0.0}, 'feet_ik': {'enabled': True, 'blend': True},
       'springs': {'overrides': [{'contains': 'Hem', 'stiffness': 2.0}]}, 'surface_exclude': ['hair_hatless'],
       'hidden_meshes': ['hair_hatless'] if h == 'charlie' else []}
if h in ('max', 'charlie'):
    g = json.load(open(f'{R}/../godot2/cast/{h}.json'))['instrument']
    ins = {'config': '../../godot2/instruments/' + os.path.basename(g['config']), 'placement': g['placement'], 'strap': {'mode': 'ribbon'},
           'solve_range': [float(t[0]), float(t[-1])]}
    if h == 'max':   # right hand rests on the body (strum point, no strum signal), left arm free = the mocap's
        ins['free_hands'] = [{'hand': 'Left', 'window': [t[0] - 1, 999], 'blend_s': 0.001}]
    else:            # acoustic slung on the back, both hands free
        ins['free_hands'] = [{'hand': 'Left', 'window': [t[0] - 1, 999], 'blend_s': 0.001}, {'hand': 'Right', 'window': [t[0] - 1, 999], 'blend_s': 0.001}]
        ins['carry'] = [{'mode': 'slung', 'window': [t[0] - 1, 999], 'blend_s': 0.001, 'x_dir': [0.55, 0.83, 0.0], 'z_dir': [0.0, 0.0, -1.0], 'pos': [-0.05, 0.16], 'clearance_m': 0.03}]
    cfg['instrument'] = ins
os.makedirs(f'{R}/cast', exist_ok=True); json.dump(cfg, open(f'{R}/cast/{c}.json', 'w'), indent=1)
# camera: smoothed pelvis x (box 1.2 s twice), side 3/4 from +z, looking a little back along the travel and down at the body
fps = 30; tc = np.arange(t[0], t[-1] + 1e-6, 1 / fps); xc = np.interp(tc, t, x)
def box(v, w):
    w = max(1, int(w)); k = np.ones(w) / w; return np.convolve(np.pad(v, (w // 2, w - 1 - w // 2), mode='edge'), k, 'valid')
xc = box(box(xc, 1.2 * fps), 1.2 * fps); yaw = math.radians(a.yaw); pitch = math.radians(-6)
cy, sy, cp, sp = math.cos(yaw / 2), math.sin(yaw / 2), math.cos(pitch / 2), math.sin(pitch / 2)
q = [cy * sp, sy * cp, -sy * sp, cy * cp]   # yaw (y) * pitch (x), xyzw
pos = [[float(xx + a.dist * math.sin(yaw)), 1.15, float(a.dist * math.cos(yaw))] for xx in xc]
shots = {'format': 'playthru-shots-v1', 'camera_fps': fps, 'shots': {'bench': {'mode': 'track', 't': [float(v) for v in tc], 'pos': pos, 'quat_xyzw': [q] * len(tc),
         'fov_y_deg': [a.fov] * len(tc), 'near': 0.05, 'far': 300}}}
json.dump(shots, open(f'{R}/godot/shots_{c}.json', 'w'))
run = {'format': 'playthru-run-v1', '_doc': f'motion_canon bench {c}', 'clock': {'from': float(t[0]) + 0.4, 'to': float(t[-1]), 'fps': 30, 'preroll': 0.2,
       'beats': {'times': [float(b) for b in [x['t'] for x in json.load(open(f'{R}/../../analysis/timing.json'))['beat_grid']['beats']]]}},
       'characters': [f'../cast/{c}.json'], 'shots': f'shots_{c}.json', 'default_shot': 'bench', 'set_scene': 'res://bench.tscn', 'ground_y': 0.0, 'cuts': [],
       'dump': {'config': 'bench', 'surf_every': 4}}
json.dump(run, open(f'{R}/godot/run_{c}.json', 'w'), indent=1)
print(c, h, 'scale', round(s, 3), 'travel', round(float(x[-1]), 2), 'm', 'song', round(t[0], 3), round(t[-1], 3))
