import json, sys, numpy as np
T = json.load(open(sys.argv[1])); N = T['names']; J = {n: i for i, n in enumerate(N)}; P = np.array(T['P']); fps = T['fps']
t = T['t0'] + np.arange(len(P)) / fps; step = int(fps * float(sys.argv[2]) if len(sys.argv) > 2 else fps * 0.05)
pel = P[:, 0]; v = np.linalg.norm(np.gradient(pel[:, [0, 2]], axis=0), axis=1) * fps
cL = np.array(T['contact']['L']['flag']) if 'contact' in T else None; cR = np.array(T['contact']['R']['flag']) if 'contact' in T else None
for i in range(0, len(P), step):
    if t[i] < 86.0 or t[i] > 88.1: continue
    h = pel[i, 1] - min(P[:, J['L_Foot'], 1].min(), P[:, J['R_Foot'], 1].min())
    fL = np.linalg.norm(np.gradient(P[:, J['L_Foot']], axis=0)[i]) * fps; fR = np.linalg.norm(np.gradient(P[:, J['R_Foot']], axis=0)[i]) * fps
    print(f"{t[i]:.3f} v={v[i]:.2f} pelH={h:.3f} x={pel[i,0]:.2f} z={pel[i,2]:.2f} footv L{fL:.2f}{'*' if cL is not None and cL[i] else ' '} R{fR:.2f}{'*' if cR is not None and cR[i] else ' '}")
