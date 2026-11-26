import sys, json, os, numpy as np
E = json.loads(sys.argv[1]); order = sys.argv[2]
sys.argv = ['x', '82.0', '2.0', order, '110']
import opt2 as O
p = O.pos_of(E); tr = {n: p[n] @ O.r for n in O.H}; sh = {n: O.shx(p[n]) for n in O.H}
dj = np.hypot(O.CP[:, 0] - p['jade'][:, 0], O.CP[:, 2] - p['jade'][:, 1])
print('S', {n: round(abs(complex(E[n][0] - O.P0[n][0], E[n][1] - O.P0[n][1])) / O.NAT[n], 2) for n in O.H})
for k in range(0, len(O.Tm), 5):
    if O.Tm[k] < 83.0: continue
    print(f"{O.Tm[k]:.2f} " + '  '.join(f"{a[0]}{b[0]} tr {tr[b][k]-tr[a][k]:5.1f} sh {(sh[b][k]-sh[a][k])/O.PPU[k]:5.1f}" for a, b in zip(O.ORDER, O.ORDER[1:])) + f"  dJ {dj[k]:5.0f}  " + ' '.join(f"{n[0]}{p[n][k][0]:.0f}/{p[n][k][1]:.0f}" for n in O.H))
