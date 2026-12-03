# Natural-motion candidate for the drop's first stretch -> a smooth-cast dir for native_main --smooth_cast (and the bench).
#   .venv/bin/python natural/tools/build_nat.py <cand>      (after tools/mm_all.sh <cand>: takes/<cand>_<hero>.json)
# Per hero: motion-matched take (mm_search) [+ Jade: the engine dump's slash ARMS layered relative to her thorax] -> retarget once for
# the scale -> gaze layer (take_gaze; targets = world points converted into take space) -> retarget (--song, place clip) ->
# playthru-character-v1 copied from ../act3_cast/cast/<hero>.json (appearance = whatever act3_cast uses now) with a FIXED placement
# that puts the standing hips on the hero's MARK (default: the engine's dumped hips at 87.5 s, i.e. the master's blocking).
import json, os, subprocess, sys, numpy as np
N = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); PY = sys.executable; PT = os.path.expanduser('~/Documents/playthru/motion')
B = os.path.normpath(f'{N}/../..'); SRC = f'{B}/act3_cast/cast'
cand = sys.argv[1]; CFG = json.load(open(f'{N}/scripts/{cand}.build.json'))
for d in ('anim', f'cast/{cand}'): os.makedirs(f'{N}/{d}', exist_ok=True)
DST = f'{N}/cast/{cand}'
# world: the carved slab (Room A leaf) = rooma_w.gd BASE (812, 250) engine units, leaf ~4.1 m tall when up; units_per_m 44.375
SLAB = np.array([812.0 / 44.375, 2.0, 250.0 / 44.375])


def rebase(o, dst):
    if isinstance(o, dict): return {k: rebase(v, dst) for k, v in o.items()}
    if isinstance(o, list): return [rebase(v, dst) for v in o]
    if isinstance(o, str) and o.startswith('../') and os.path.splitext(o)[1] in ('.glb', '.json', '.png'):
        return os.path.relpath(os.path.normpath(os.path.join(SRC, o)), dst)
    return o


def glb_calib(path):   # root extras 'playthru_retarget' of a character glb (cast-fix calibration), {} if none
    import struct
    with open(path, 'rb') as f:
        f.read(12); ln, _ = struct.unpack('<II', f.read(8)); js = json.loads(f.read(ln))
    return (js.get('extras') or {}).get('playthru_retarget') or (js.get('scenes', [{}])[js.get('scene', 0)].get('extras') or {}).get('playthru_retarget') or {}


def run(c):
    r = subprocess.run(c, capture_output=True, text=True)
    if r.returncode: raise SystemExit(' '.join(c[:3]) + '\n' + r.stderr[-2500:])
    return r.stdout


def retarget(h, tk, tm, out):
    run([PY, f'{PT}/retarget.py', '--char', f'{B}/common/characters/{json.load(open(f"{SRC}/{h}.json"))["model"].split("/")[-1]}', '--take', tk,
         '--timemap', tm, '--song', '--out', out, '--clip', os.path.splitext(os.path.basename(out))[0], '--align', 'none'])
    return json.load(open(os.path.splitext(out)[0] + '.report.json'))


for h, hc in CFG['heroes'].items():
    src0 = json.load(open(f'{SRC}/{h}.json')); tk0 = f'{N}/takes/{cand}_{h}.json'; tm = f'{N}/takes/{cand}_{h}.tm.json'; tk = f'{N}/takes/{cand}_{h}.final.json'
    T = json.load(open(tk0)); json.dump(T, open(tk, 'w'))
    for L in hc.get('layers', []):   # e.g. Jade's slashes: arms from the engine dump, relative to her own thorax
        print(run([PY, f'{PT}/take_layer.py', '--base', tk, '--over', os.path.normpath(f'{N}/{L["over"]}'), '--out', tk, '--joints', L['joints'],
                   '--ref', L.get('ref', 'Spine3'), '--blend', str(L.get('blend', 0.15)), '--weight', str(L.get('weight', 1.0))] + (['--fk'] if L.get('fk', True) else []) + sum([['--window', str(a), str(b)] for a, b in L['windows']], [])).strip())
    if hc.get('clear'):   # arms out of the torso after the layered action (take_clear)
        print(run([PY, f'{PT}/take_clear.py', '--take', tk, '--out', tk, '--radius', str(hc['clear'])]).strip())
    out = f'{N}/anim/{cand}_{h}.glb'
    s = retarget(h, tk, tm, out)['scale']
    P = np.array(T['P'])[:, 0]; t = T['t0'] + np.arange(len(P)) / T['fps']
    mark_t = hc.get('mark_t', 87.5); mark = hc.get('mark')
    if mark is None:
        E = json.load(open(f'{B}/act3_cast/takes/drop_a1_{h}.json')); EP = np.array(E['P'])[:, 0]; et = E['t0'] + np.arange(len(EP)) / E['fps']
        mark = EP[int(np.argmin(abs(et - mark_t))), [0, 2]] + np.array(hc.get('mark_offset', [0.0, 0.0]))
    ia = int(np.argmin(abs(t - mark_t))); pos = np.array(mark) - s * (P[ia, [0, 2]] - P[0, [0, 2]])
    if hc.get('looks'):   # world targets -> take space: x_take = P0 + (x_world - pos) / s ; y_take = y_world / s
        looks = []
        for a, b, tgt in hc['looks']:
            w = SLAB if tgt == 'slab' else np.array(tgt, float)
            looks += ['--look', str(a), str(b), str(P[0, 0] + (w[0] - pos[0]) / s), str(w[1] / s), str(P[0, 2] + (w[2] - pos[1]) / s)]
        cal = glb_calib(f'{B}/common/characters/{src0["model"].split("/")[-1]}'); po = sum(cal.get('rest_pitch_deg', {}).get(k, 0) for k in ('Neck', 'Head'))
        print(h, f'(pitch offset {po})', run([PY, f'{PT}/take_gaze.py', '--take', tk, '--out', tk, '--pitch-offset', str(po)] + looks).strip())
        s = retarget(h, tk, tm, out)['scale']
    src = json.load(open(f'{SRC}/{h}.json')); c = rebase(src, DST)
    c['_doc'] = f'{h}: NATURAL motion candidate {cand} (motion_canon/natural, mm_search over 100STYLE) over the drop first stretch'
    c['timemap'] = os.path.relpath(tm, DST); c['clips'] = {'song': os.path.relpath(out, DST), 'song_t0': float(t[0])}
    c['start_t'] = float(t[0]); c['active_range'] = [float(t[0]), float(t[-1])]
    c['placement'] = {'mode': 'fixed', 'position': [float(pos[0]), float(pos[1])], 'yaw_deg': 0.0}
    if 'instrument' in c:
        c['instrument']['solve_range'] = [float(t[0]), float(t[-1])]
        if h == 'max': c['instrument']['free_hands'] = [fh for fh in c['instrument']['free_hands'] if fh['hand'] == 'Left']   # right hand rests on the body
    json.dump(c, open(f'{DST}/{h}.json', 'w'), indent=1)
    st = pos + s * (P[int(np.argmin(abs(t - 86.4))), [0, 2]] - P[0, [0, 2]])
    print(f'{h}: scale {s:.3f} mark {np.round(mark, 2).tolist()} @ {mark_t}  hips at 86.4 -> {np.round(st, 2).tolist()} (start mark)  clip {t[0]:.2f}-{t[-1]:.2f}')
