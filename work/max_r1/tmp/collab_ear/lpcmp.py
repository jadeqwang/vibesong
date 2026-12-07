# collab_ear/lpcmp.py BASE TAG... : LPIPS per view (scores.json + scores_expr.json) vs BASE, max rise flagged
import sys, json
W = '/home/jade/Documents/vibesong/work/max_r1/metric/out'
def L(t):
    d = {}
    for f in ('scores.json', 'scores_expr.json'):
        try: d.update({k: v['lpips'] for k, v in json.load(open(f'{W}/{t}/{f}')).items()})
        except FileNotFoundError: pass
    return d
b = L(sys.argv[1])
for t in sys.argv[2:]:
    c = L(t); dl = {k: c[k] - b[k] for k in b if k in c}
    print(t, ' '.join(f'{k.replace("head_", "")} {b[k]:.4f}->{c[k]:.4f}' for k in b if k in c and abs(dl[k]) >= 5e-5), '| max rise %+.4f' % max(dl.values()), '| n', len(dl))
