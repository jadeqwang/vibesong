# cast_fix mc2: still frames of a bench candidate: bench camera + close cameras that follow the dumped pelvis
# (close_r: his right side from +z, close_f: front 3/4, close_l: his left side from -z), via the playthru runner --shots.
#   .venv/bin/python stills.py <cand> t1,t2,... [cams=bench,close_r,close_f] [outdir]
import sys, os, json, math, subprocess, numpy as np
R = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
c = sys.argv[1]; ts = [float(x) for x in sys.argv[2].split(',')]; cams = (sys.argv[3] if len(sys.argv) > 3 else 'bench,close_r,close_f').split(',')
out = os.path.abspath(sys.argv[4] if len(sys.argv) > 4 else f'{R}/out/cf_mc2/charlie/st_{c}')
D = json.load(open(f'{R}/out/{c}.pose.json')); ch = list(D['characters'].values())[0]; T = np.array(ch['t']); jn = ch['joints']
P = np.array(ch['pos']).reshape(len(T), len(jn), 3); hips = P[:, jn.index('Hips')]
S = json.load(open(f'{R}/godot/shots_{c}.json')); b = S['shots']['bench']; tc = np.array(b['t'])
def look(pos, tgt):
    f = np.array(tgt) - np.array(pos); f /= np.linalg.norm(f); z = -f; x = np.cross([0, 1, 0], z); x /= np.linalg.norm(x); y = np.cross(z, x)
    M = np.stack([x, y, z], 1); w = math.sqrt(max(0, 1 + M[0, 0] + M[1, 1] + M[2, 2])) / 2
    return [float((M[2, 1] - M[1, 2]) / (4 * w)), float((M[0, 2] - M[2, 0]) / (4 * w)), float((M[1, 0] - M[0, 1]) / (4 * w)), float(w)]
OFF = {'close_r': ([0.3, 0.88, 1.3], 0.0), 'close_f': ([1.0, 0.9, 0.85], 0.0), 'close_l': ([0.3, 0.88, -1.3], 0.0)}
for k, (o, _) in OFF.items():
    hx = np.interp(tc, T, hips[:, 0]); hz = np.interp(tc, T, hips[:, 2])
    pos = [[float(x + o[0]), o[1], float(z + o[2])] for x, z in zip(hx, hz)]; q = [look(p, [x, 0.8, z]) for p, x, z in zip(pos, hx, hz)]
    S['shots'][k] = {'mode': 'track', 't': b['t'], 'pos': pos, 'quat_xyzw': q, 'fov_y_deg': [27.0] * len(tc), 'near': 0.05, 'far': 100}
json.dump(S, open(f'{R}/godot/shots_{c}_cf.json', 'w'))
run = json.load(open(f'{R}/godot/run_{c}.json')); run['shots'] = f'shots_{c}_cf.json'; json.dump(run, open(f'{R}/godot/run_{c}_cf.json', 'w'), indent=1)
os.makedirs(out, exist_ok=True)
for cam in cams:
    d = f'{out}/{cam}'; os.makedirs(d, exist_ok=True)
    cmd = ['flock', '/tmp/vibesong-gpu.lock', f'{R}/tools/godotw.sh', '--path', f'{R}/godot', '--resolution', '960x540', '--', '--run', f'{R}/godot/run_{c}_cf.json',
           '--cam', cam, '--from', str(min(ts) - 0.3), '--to', str(max(ts) + 0.05), '--fps', '30', '--shots', ','.join(map(str, ts)), '--shot_dir', d]
    r = subprocess.run(cmd, capture_output=True, text=True, timeout=600); print(cam, r.returncode, sorted(os.listdir(d))[:8])
