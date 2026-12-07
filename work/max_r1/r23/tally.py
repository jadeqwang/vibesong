# r23/tally.py (copy of r22) KEY ANS_P1 ANS_P2 : both-orders agreement (cand = B, base r22x1 = A). Prints run side shares (discard >70%), per-pair result, totals cand-base-split.
import sys, json, collections
key = json.load(open(sys.argv[1])); R = [{json.loads(l)['file'].replace('.jpg', ''): json.loads(l)['pick'] for l in open(f) if l.strip()} for f in sys.argv[2:4]]
for i, r in enumerate(R):
    c = collections.Counter(r.values()); n = sum(c.values()); print(f'run p{i+1}: n={n} 1={c["1"]} 2={c["2"]} TIE={c["TIE"]} maxside={max(c["1"], c["2"]) / max(1, n):.0%}')
def build(p, left, pick):
    if pick not in ('1', '2'): return None
    L = left if p == 1 else ('B' if left == 'A' else 'A'); return L if pick == '1' else ('B' if L == 'A' else 'A')
T = [0, 0, 0]; rows = []
for k, v in sorted(key.items(), key=lambda kv: kv[1]['name']):
    x, y = build(1, v['p1_left'], R[0].get(k)), build(2, v['p1_left'], R[1].get(k)); r = 0 if x == y == 'B' else 1 if x == y == 'A' else 2
    T[r] += 1; rows.append(f"{v['name']:22s} {['CAND', 'BASE', 'split'][r]}")
print('\n'.join(rows)); print('cand-base-split', '-'.join(map(str, T)))
