# h13score.py CAND SEED : score out/jr14_picks_CAND_sSEED.txt (lines: NN pick conf) against out/jr14_key_CAND_sSEED.json; per-trial table + totals by region group
import sys, json
H = '/home/jade/Documents/vibesong/work/jade_r15/hair3/out'; c, s = sys.argv[1:3]; key = {k['trial']: k for k in json.load(open(f'{H}/jr14_key_{c}_s{s}.json'))}; tot = {}
for ln in open(f'{H}/jr14_picks_{c}_s{s}.txt'):
    n, p, cf = ln.split(); k = key[int(n)]; r = 'tie' if p == 'tie' else ('cand' if p == k['cand'] else 'base'); g = k['shot'].split('__')[0] if '__' in k['shot'] else 'full'; g = g.rstrip('RL2')
    tot.setdefault(g, dict(cand=0, base=0, tie=0))[r] += 1; tot.setdefault('ALL', dict(cand=0, base=0, tie=0))[r] += 1; print(n, k['shot'], 'cand side', k['cand'], '->', r, cf)
print(tot); print('picked A:', sum(ln.split()[1] == 'A' for ln in open(f'{H}/jr14_picks_{c}_s{s}.txt')), 'B:', sum(ln.split()[1] == 'B' for ln in open(f'{H}/jr14_picks_{c}_s{s}.txt')))
