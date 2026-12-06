# r5/tally5.py RUN ANSWERS.json : zoom items: match/appeal (candidate wins / n); balance items: 'balance' answer, plus per-pair order consistency
import sys, json, collections
K = {k['item']: k for k in json.load(open(f'/home/jade/Documents/vibesong/work/max_r1/hair2/out/judge_{sys.argv[1]}/key.json'))}
A = json.load(open(sys.argv[2])); T = collections.Counter(); side = collections.Counter(); bal = collections.defaultdict(list)
for a in A:
    k = K[a['item']]; c = k['cand']
    for q in (('match', 'appeal') if k['kind'] == 'z' else ('balance',)):
        if a.get(q) not in ('A', 'B'): continue
        T[q] += k[a[q]] == c; T[q + '_n'] += 1; side[a[q]] += 1
        if q == 'balance': bal[k['shot']].append(k[a[q]] == c)
print(sys.argv[2], f"{c}: match {T['match']}/{T['match_n']} appeal {T['appeal']}/{T['appeal_n']} balance {T['balance']}/{T['balance_n']} {dict(bal)}  sides A/B {side['A']}/{side['B']}")
