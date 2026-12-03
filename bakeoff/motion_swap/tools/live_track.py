# (ms follow-up) bake a hero's LIVE smooth-cast track from a Godot cast pose dump into the drop behaviour's data, so the drop's paint and
# springCam can follow the body Godot actually shows (not the engine's old MotionTrack). Engine units (m * 44.375).
#   .venv/bin/python bakeoff/motion_swap/tools/live_track.py <pose.json> [hero=jade] [from=91.5] [to=94.3]
#   -> bakeoff/godot_native/data/drop_live_<hero>.json {from, hz, hips: [[x, y, z]..], hand_r: [[x, y, z]..], _doc}
# Re-run after the hero's motion changes (the drop render then follows the new body).
import json, sys, os, numpy as np
D = json.load(open(sys.argv[1])); h = sys.argv[2] if len(sys.argv) > 2 else 'jade'
a = float(sys.argv[3]) if len(sys.argv) > 3 else 91.5; b = float(sys.argv[4]) if len(sys.argv) > 4 else 94.3
C = D['characters'][h]; t = np.array(C['t'], float); ji = {n: i for i, n in enumerate(C['joints'])}; U = 44.375
def tr(j):
    X = np.array([[np.nan] * 3 if p[ji[j]] is None else p[ji[j]] for p in C['pos']], float) * U
    for d in range(3):
        ok = np.isfinite(X[:, d]); X[:, d] = np.interp(t, t[ok], X[ok, d])
    return X
hz = 120.0; ts = np.arange(a, b + 1e-9, 1 / hz); H = tr('Hips'); R = tr('RightHand')
out = {'_doc': f'{h} live smooth-cast track from {os.path.basename(sys.argv[1])} (motion_swap/tools/live_track.py), engine units', 'from': a, 'hz': hz,
       'hips': [[round(float(np.interp(x, t, H[:, d])), 3) for d in range(3)] for x in ts], 'hand_r': [[round(float(np.interp(x, t, R[:, d])), 3) for d in range(3)] for x in ts]}
p = os.path.join(os.path.dirname(os.path.abspath(__file__)), f'../../godot_native/data/drop_live_{h}.json'); json.dump(out, open(p, 'w')); print(os.path.normpath(p), len(ts))
