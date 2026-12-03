# act3 smooth cast, verse 2 FIRST PERSON (103.581-104.803): the W unit's eye camera = the ENGINE's eye rig (voxel head + 10 u up), which
# floats ~0.26-0.36 m above the smooth Jade's head. This measures (camera - smooth eye) over the FP shot from a cast dump + W's
# hero_tracks.json and writes the median as a placement offset (cast/v2_fp_offset.json, applied by tools/v2_cast.py in the FP window):
# her eyes sit at the camera, head/torso hidden (hide_bones), arms + hands + pencils on the tripod in view.
#   .venv/bin/python tools/v2_fp_offset.py ../godot_native/out/act3_cast/<tag>.pose.json
import json, sys, os, numpy as np
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
H = json.load(open(f'{R}/../drop_oracle/world_v2a/hero_tracks.json')); T = np.array(H['t'], float)
D = json.load(open(sys.argv[1])); C = D['characters']['jade']; P = np.array([[[np.nan] * 3 if q is None else q for q in fr] if fr is not None else [[np.nan] * 3] * len(C['joints']) for fr in C['pos']], float); t = np.array(C['t']); ji = {n: i for i, n in enumerate(C['joints'])}   # (ms) hidden frames = None
cur = json.load(open(f'{R}/cast/v2_fp_offset.json'))['offset'] if os.path.exists(f'{R}/cast/v2_fp_offset.json') else [0, 0, 0]
d = []
for tt in np.arange(103.60, 104.57, 1 / 30):   # (ms) Jade is not drawn 104.58-104.803 (no pose in the dump there)
    k = int(np.argmin(abs(T - tt))); cam = np.array(H['cam'][k]['pos']) / 44.375; j = int(np.argmin(abs(t - tt)))
    head = P[j, ji['Head']]; fw = P[j, ji['HeadTop_End']] - head; nk = head - P[j, ji['Neck']]
    f2 = np.cross(P[j, ji['LeftShoulder']] - P[j, ji['RightShoulder']], [0, 1, 0]); f2 /= np.linalg.norm(f2)   # facing (left x up)
    eye = head + nk / np.linalg.norm(nk) * 0.09 + f2 * 0.08
    d.append(cam - (eye - np.array(cur)))   # the offset already applied in that dump is part of `eye`
d = np.array(d); off = np.median(d, 0)
json.dump({'_doc': f'median (engine FP camera - smooth Jade eye) 103.6-104.79 from {sys.argv[1]} (tools/v2_fp_offset.py); spread p10/p90 per axis '
           + str(np.round(np.percentile(d, [10, 90], 0), 3).tolist()), 'offset': list(np.round(off, 4))}, open(f'{R}/cast/v2_fp_offset.json', 'w'), indent=1)
print('fp offset', np.round(off, 3), 'p10/p90', np.round(np.percentile(d, [10, 90], 0), 3).tolist())
