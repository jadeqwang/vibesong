# per-phase posture table for bench candidates (anim/<cand>.glb, song-time clips starting at the timemap song_range[0]) + the
# SMPL mocap actor of the take. phases: beats 224-228 idle, 228-236 walk, 236-244 run, 244-248 walk, 248-252 idle (seq_demo).
#   .venv/bin/python posture_table.py cand [cand ...]
import sys, os, json, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import charlie_posture as cp
R = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
B = [x['t'] for x in json.load(open(f'{R}/../../analysis/timing.json'))['beat_grid']['beats']]
PH = {'idle': (224, 228), 'walk': (228, 236), 'run': (236, 244)}
def table(c):
    tm = json.load(open(f'{R}/takes/{c}.tm.json')); t0 = tm['song_range'][0]
    times, J, Rh = cp.anim_joints(f'{R}/anim/{c}.glb'); S = cp.posture_series(J, Rh); ts = times + t0
    TS = cp.take_series(f'{R}/takes/{c}.json'); tt = np.array(tm['song'])
    out = {}
    for ph, (a, b) in PH.items():
        m = (ts >= B[a]) & (ts < B[b]); mt = (tt >= B[a]) & (tt < B[b])
        out[ph] = {'char_trunk': round(float(S['trunk_lean_deg'][m].mean()), 1), 'char_head_fwd_cm': round(float(S['head_fwd_cm'][m].mean()), 1),
                   'char_neckhead': round(float(S['neckhead_lean_deg'][m].mean()), 1),
                   'actor_trunk': round(float(TS['trunk_lean_deg'][mt].mean()), 1), 'actor_head_fwd_cm': round(float(TS['head_fwd_cm'][mt].mean()), 1)}
    return out
if __name__ == '__main__':
    for c in sys.argv[1:]: print(c, json.dumps(table(c)))
