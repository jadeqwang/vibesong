# xmgf: open boundary loops of MaxShirt on the sleeves (welded by position). loops(r) -> list of dict(side, idx (unwelded vert ids per loop vertex, ordered), c, n, dev)
import numpy as np, collections
def loops(P, F):
    key = np.round(P, 5); _, inv = np.unique(key, axis=0, return_inverse=True); Fw = inv[F]; E = collections.Counter()
    for a, b in ((0, 1), (1, 2), (2, 0)):
        for e in zip(Fw[:, a], Fw[:, b]): E[tuple(sorted(e))] += 1
    adj = collections.defaultdict(list)
    for (a, b), c in E.items():
        if c == 1: adj[a].append(b); adj[b].append(a)
    grp = collections.defaultdict(list); [grp[w].append(i) for i, w in enumerate(inv)]
    seen = set(); out = []
    for s in list(adj):
        if s in seen: continue
        order = [s]; seen.add(s); v = s
        while True:
            nx = [w for w in adj[v] if w not in seen]
            if not nx: break
            v = nx[0]; seen.add(v); order.append(v)
        c = np.array([P[grp[w][0]] for w in order])
        if np.abs(c[:, 0]).min() < 0.2: continue
        ct = c.mean(0); u, s_, vt = np.linalg.svd(c - ct); n = vt[2]; dev = (c - ct) @ n; rad = np.linalg.norm((c - ct) - np.outer(dev, n), axis=1)
        out.append(dict(side='Left' if ct[0] > 0 else 'Right', w=order, idx=[grp[w] for w in order], c=ct, n=n, dev=dev, rad=rad, P=c))
    return out
if __name__ == '__main__':
    import sys; from xmg_rig import Rig
    r = Rig(sys.argv[1], meshes=('MaxShirt',)); m = r.M['MaxShirt']
    for L in loops(m['P'], m['F']):
        a0 = r.pos[L['side'] + 'Arm']; ax = r.pos[L['side'] + 'Hand'] - a0; ax /= np.linalg.norm(ax)
        print(L['side'], 'n', len(L['w']), 't %.3f' % ((L['c'] - a0) @ ax), 'plane dev mm %+.1f..%+.1f' % (1000 * L['dev'].min(), 1000 * L['dev'].max()), 'radius mm %.1f..%.1f' % (1000 * L['rad'].min(), 1000 * L['rad'].max()), 'n.ax %.2f' % abs(L['n'] @ ax))
