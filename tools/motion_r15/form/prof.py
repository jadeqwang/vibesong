import sys, json, numpy as np
sys.argv = [sys.argv[0], '82.0', '2.0', sys.argv[2], '100'] + [sys.argv[1]]
import opt2
from opt2 import *
E = json.loads(sys.argv[5]); p = pos_of(E); tr = {n: p[n] @ r for n in H}; sh = {n: shx(p[n]) for n in H}
print('S', {n: round(np.hypot(E[n][0] - P0[n][0], E[n][1] - P0[n][1]) / NAT[n], 2) for n in H})
for k in range(0, len(Tm), 6):
    print(f"{Tm[k]:.2f} " + '  '.join(f"{a[0]}{b[0]} tr {tr[b][k]-tr[a][k]:5.1f} sh {(sh[b][k]-sh[a][k])/PPU[k]:5.1f}" for a, b in zip(ORDER, ORDER[1:])) + '   ' + ' '.join(f"{n[0]}{p[n][k][0]:.0f}/{p[n][k][1]:.0f}" for n in H))
