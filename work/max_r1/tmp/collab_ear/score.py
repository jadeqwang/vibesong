# collab_ear/score.py KEY P1.jsonl P2.jsonl : cand(B) / base(A) / split, both orders must agree; per-judge side counts.
import json, sys; from collections import Counter
k = json.load(open(sys.argv[1]))
def rd(f):
    o = {}
    for l in open(f):
        l = l.strip()
        if not l: continue
        d = json.loads(l); o[d['file'].split('/')[-1]] = str(d['pick']).strip()
    return o
a1, a2 = rd(sys.argv[2]), rd(sys.argv[3]); w = Counter(); per = []
for p, a in (('p1', a1), ('p2', a2)): print(p, 'side counts', dict(Counter(a.values())))
for f, v in sorted(k.items()):
    L1 = v['p1_left']; L2 = 'B' if L1 == 'A' else 'A'
    who = lambda x, L: 'T' if x not in ('1', '2') else (L if x == '1' else ('B' if L == 'A' else 'A'))
    r1, r2 = who(a1.get(f), L1), who(a2.get(f), L2); res = r1 if r1 == r2 and r1 != 'T' else 'split'; w[res] += 1; per.append((v['name'], res, r1, r2))
print('cand %d  base %d  split %d' % (w['B'], w['A'], w['split']))
print('base wins:', [n for n, r, _, _ in per if r == 'A'])
