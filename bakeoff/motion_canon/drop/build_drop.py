# Recommended canonical motion over the drop's first stretch (86.385-88.033) -> a smooth-cast dir for native_main --smooth_cast.
#   .venv/bin/python drop/build_drop.py        (writes drop/takes, drop/anim, drop/cast)
# Per hero: loco_compose (canonical set + drop/seq_<hero>.json) [+ Jade: her keyed slashes layered from the engine dump] -> retarget
# (--song, place clip) -> playthru-character-v1 copied from ../act3_cast/cast/<hero>.json with our clip, timemap and a FIXED
# placement that puts the hips where the engine's dumped hips stand at 87.5 s (same blocking as the master).
import json, os, subprocess, sys, numpy as np
R = os.path.dirname(os.path.abspath(__file__)); PY = sys.executable; PT = os.path.expanduser('~/Documents/playthru/motion')
SETS = {'jade': 'jade_rec', 'max': 'max_rec', 'charlie': 'charlie_rec'}; ANCHOR = 87.5
for d in ('takes', 'anim', 'cast'): os.makedirs(f'{R}/{d}', exist_ok=True)
SRC = os.path.normpath(f'{R}/../../act3_cast/cast')
def rebase(o, dst):   # relative paths in a config copied from act3_cast/cast -> relative to dst
    if isinstance(o, dict): return {k: rebase(v, dst) for k, v in o.items()}
    if isinstance(o, list): return [rebase(v, dst) for v in o]
    if isinstance(o, str) and o.startswith('../') and os.path.splitext(o)[1] in ('.glb', '.json', '.png'):
        return os.path.relpath(os.path.normpath(os.path.join(SRC, o)), dst)
    return o
def run(c):
    r = subprocess.run(c, capture_output=True, text=True)
    if r.returncode: raise SystemExit(r.stderr[-1500:])
    return r.stdout
for h, sid in SETS.items():
    tk = f'{R}/takes/drop_{h}.json'; tm = f'{R}/takes/drop_{h}.tm.json'
    print(run([PY, f'{PT}/loco_compose.py', '--set', f'{R}/../sets/{sid}.json', '--seq', f'{R}/seq_{h}.json', '--out-take', tk, '--out-tm', tm])[-600:])
    if h == 'jade':   # the three slashes (86.63 / 86.87 / 87.10) + settle, upper body from the engine dump, on canonical legs
        print(run([PY, f'{PT}/take_layer.py', '--base', tk, '--over', f'{R}/../../act3_cast/takes/drop_a1_jade.json', '--out', tk,
                   '--window', '86.42', '87.86', '--blend', '0.18', '--joints', 'upper']))
    print(run([PY, f'{PT}/retarget.py', '--char', f'{R}/../../common/characters/{h}.glb', '--take', tk, '--timemap', tm, '--song',
               '--out', f'{R}/anim/drop_{h}.glb', '--clip', f'drop_{h}', '--align', 'none'])[-200:])
    s = json.load(open(f'{R}/anim/drop_{h}.report.json'))['scale']
    T = json.load(open(tk)); P = np.array(T['P'])[:, 0]; t = T['t0'] + np.arange(len(P)) / T['fps']
    E = json.load(open(f'{R}/../../act3_cast/takes/drop_a1_{h}.json')); EP = np.array(E['P'])[:, 0]; et = E['t0'] + np.arange(len(EP)) / E['fps']
    ia = int(np.argmin(abs(t - ANCHOR))); ie = int(np.argmin(abs(et - ANCHOR)))
    pos = EP[ie, [0, 2]] - s * (P[ia, [0, 2]] - P[0, [0, 2]])
    src = json.load(open(f'{SRC}/{h}.json'))   # appearance (model, hand props, hair) = whatever act3_cast uses now
    c = rebase(src, f'{R}/cast')
    c['_doc'] = f'{h}: RECOMMENDED canonical motion ({sid}) over the drop first stretch (motion_canon drop/build_drop.py)'
    c['timemap'] = f'../takes/drop_{h}.tm.json'; c['clips'] = {'song': f'../anim/drop_{h}.glb', 'song_t0': float(t[0])}
    c['start_t'] = float(t[0]); c['active_range'] = [float(t[0]), float(t[-1])]
    c['placement'] = {'mode': 'fixed', 'position': [float(pos[0]), float(pos[1])], 'yaw_deg': 0.0}
    if 'instrument' in c:
        c['instrument']['solve_range'] = [float(t[0]), float(t[-1])]
        if h == 'max': c['instrument']['free_hands'] = [fh for fh in c['instrument']['free_hands'] if fh['hand'] == 'Left']   # right hand rests on the body
    json.dump(c, open(f'{R}/cast/{h}.json', 'w'), indent=1)
    # the frozen CURRENT motion with the same appearance (only clip / timemap / ranges / placement from the frozen copy)
    cur = json.load(open(f'{R}/cur_cast/{h}.json')); cc = rebase(src, f'{R}/cur_cast')
    for k in ('_doc', 'timemap', 'clips', 'start_t', 'active_range', 'placement'): cc[k] = cur[k]
    if 'instrument' in cc: cc['instrument']['free_hands'] = cur['instrument']['free_hands']; cc['instrument']['solve_range'] = cur['instrument']['solve_range']
    json.dump(cc, open(f'{R}/cur_cast/{h}.json', 'w'), indent=1)
    print(h, 'scale', round(s, 3), 'placement', pos.round(3).tolist(), 'clip', round(t[0], 3), round(t[-1], 3))
