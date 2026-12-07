# r25 copy of r24/tally_tag.py (tmp/r25): both-orders agreement per candidate tag (cand=B, base r25b=A); RUN suffix via PK:RUNA,RUNB optional + run side shares (discard >70%)
import sys, json, collections
T = collections.defaultdict(lambda: [0, 0, 0]); rows = collections.defaultdict(list)
def build(p, left, pick):
    if pick not in ('1', '2'): return None
    L = left if p == 1 else ('B' if left == 'A' else 'A'); return L if pick == '1' else ('B' if L == 'A' else 'A')
for pk in sys.argv[1:]:
    key = json.load(open(f'tmp/r25/keys/pk_{pk}.json')); R = []
    for r in ('p1', 'p2'):
        d = {json.loads(l)['file'].replace('.jpg', ''): json.loads(l)['pick'] for l in open(f'tmp/r25/ans/pk_{pk}_{r}.jsonl') if l.strip()}; R.append(d)
        c = collections.Counter(d.values()); n = len(d); s = max(c['1'], c['2']) / max(1, c['1'] + c['2'])
        print(f'{pk} {r}: n={n}/{len(key)} 1={c["1"]} 2={c["2"]} TIE={c["TIE"]} maxside(decisive)={s:.0%} maxside(all)={max(c["1"],c["2"])/n:.0%}')
    for k, v in key.items():
        x, y = build(1, v['p1_left'], R[0].get(k)), build(2, v['p1_left'], R[1].get(k)); r = 0 if x == y == 'B' else 1 if x == y == 'A' else 2
        t = v['name'].split(':')[0]; T[(pk[:2], t)][r] += 1; rows[(pk[:2], t)].append((v['name'].split(':')[1], 'CBs'[r]))
for k in sorted(T): print(k, 'cand-base-split', '-'.join(map(str, T[k])), ' '.join(f'{n}{r}' for n, r in sorted(rows[k])))
