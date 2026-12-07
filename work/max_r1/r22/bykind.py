# r22 copy (kinds open/half/c6/blink).
# r21/bykind.py PACK P1 P2 [PACK P1 P2 ...] : agreed cand-base-split per kind (open/half/blink/smile/sing) + per yaw for blink
import sys, json, collections
T = collections.defaultdict(lambda: [0, 0, 0])
def build(p, left, pick):
    if pick not in ('1', '2'): return None
    L = left if p == 1 else ('B' if left == 'A' else 'A'); return L if pick == '1' else ('B' if L == 'A' else 'A')
a = sys.argv[1:]
for i in range(0, len(a), 3):
    key = json.load(open(a[i])); R = [{json.loads(l)['file'].replace('.jpg', ''): json.loads(l)['pick'] for l in open(f) if l.strip()} for f in a[i+1:i+3]]
    for k, v in key.items():
        x, y = build(1, v['p1_left'], R[0].get(k)), build(2, v['p1_left'], R[1].get(k)); r = 0 if x == y == 'B' else 1 if x == y == 'A' else 2
        kind = v['name'].split('_')[1]; T[kind][r] += 1
        if kind in ('blink', 'half', 'c6'): T[f"{kind}{v['name'].split('_')[2][1:]}"][r] += 1
for k in sorted(T): print(k, '-'.join(map(str, T[k])))
