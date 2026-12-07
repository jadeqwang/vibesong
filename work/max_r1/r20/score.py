# r20/score.py KEY P1.jsonl P2.jsonl : side bias per run + agreed tally cand-base-split (count only when both orders agree on the same build)
import sys, json
key = json.load(open(sys.argv[1])); R = [{json.loads(l)['file'].replace('.jpg', ''): json.loads(l)['pick'] for l in open(f) if l.strip()} for f in sys.argv[2:4]]
for i, r in enumerate(R):
    c = [list(r.values()).count(x) for x in ('1', '2')]; print(f'p{i+1} side1 {c[0]} side2 {c[1]} tie {len(r)-sum(c)} max-side {max(c)/max(1,sum(c)):.0%}')
def build(p, left, pick):  # which build was picked
    if pick not in ('1', '2'): return None
    if p == 1: L = left
    else: L = 'B' if left == 'A' else 'A'
    return L if pick == '1' else ('B' if L == 'A' else 'A')
W = {'B': 0, 'A': 0, 'S': 0}; det = []
for k, v in key.items():
    a, b = build(1, v['p1_left'], R[0].get(k)), build(2, v['p1_left'], R[1].get(k))
    r = a if (a == b and a) else 'S'; W[r] += 1; det.append((v['name'], a, b))
print(f"cand-base-split {W['B']}-{W['A']}-{W['S']}"); print('base wins:', [n for n, a, b in det if a == b == 'A'])
