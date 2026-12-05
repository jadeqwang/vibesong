# r4/tally.py RUN ANSWERS.json [ANSWERS2.json ..] : per candidate vs baseline: match / appeal wins, 'more render-like' picks; answers = [{"item":i,"match":"A|B","appeal":"A|B","render":"A|B"}, ...]
import sys, json, collections
K = {k['item']: k for k in json.load(open(f'/home/jade/Documents/vibesong/work/max_r1/hair2/out/judge_{sys.argv[1]}/key.json'))}
for f in sys.argv[2:]:
    A = json.load(open(f)); T = collections.defaultdict(lambda: collections.Counter()); V = collections.defaultdict(lambda: collections.Counter())
    for a in A:
        k = K[a['item']]; c = k['cand']
        for q in ('match', 'appeal', 'render'):
            pick = k[a[q]] if a.get(q) in ('A', 'B') else None
            if pick is None: continue
            T[c][q] += (pick == c); T[c][q + '_n'] += 1
            vv = k['shot'].split('_', 1)[0] + '_' + ('prof' if 'profile' in k['shot'] else 'back' if 'back' in k['shot'] else 'front')
            V[(c, vv)][q] += (pick == c); V[(c, vv)][q + '_n'] += 1
    print('==', f)
    for c, t in T.items(): print(f'  {c}: match {t["match"]}/{t["match_n"]}  appeal {t["appeal"]}/{t["appeal_n"]}  more-render-like {t["render"]}/{t["render_n"]}  (counts = candidate picked over baseline)')
    for (c, vv), t in sorted(V.items()): print(f'     {c:6s} {vv:12s} match {t["match"]}/{t["match_n"]} appeal {t["appeal"]}/{t["appeal_n"]}')
