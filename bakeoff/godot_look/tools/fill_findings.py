# fill tools/findings_tmpl.html with the numbers of a run: fill_findings.py <tag> -> out/<tag>/findings.html
import sys, json, re, numpy as np
T = sys.argv[1]; R = '/home/jade/Documents/vibesong/bakeoff/godot_look/out'
def summ(tag):
    M = json.load(open(f'{R}/{tag}/metrics.json')); o = {}
    for cam, rows in M.items():
        o[cam] = {k: float(np.mean([x[k] for x in rows if x[k] is not None])) for k in ['w_dE', 'w_ssim', 'w_dL', 'h_dE', 'dE', 'ssim']}
    return o
A, B, K = summ(T), summ('base_mw1'), summ('base_bk7')
tm = dict(re.findall(r'(show|trio) godot (\d+) s', open(f'{R}/render_{T}.log').read()))
v = {'show_w_dE': f"{A['show']['w_dE']:.2f}", 'trio_w_dE': f"{A['trio']['w_dE']:.2f}", 'show_w_ssim': f"{A['show']['w_ssim']:.3f}", 'trio_w_ssim': f"{A['trio']['w_ssim']:.3f}",
     'show_w_dL': f"{A['show']['w_dL']:+.2f}", 'trio_w_dL': f"{A['trio']['w_dL']:+.2f}", 'base_show': f"{B['show']['w_dE']:.2f}", 'base_trio': f"{B['trio']['w_dE']:.2f}",
     'bk_show': f"{K['show']['w_dE']:.1f}", 'bk_trio': f"{K['trio']['w_dE']:.1f}", 'show_h_dE': f"{A['show']['h_dE']:.1f}", 'trio_h_dE': f"{A['trio']['h_dE']:.1f}",
     't_show': tm.get('show', '?'), 't_trio': tm.get('trio', '?')}
s = open(f'{R}/../tools/findings_tmpl.html').read()
for k, x in v.items(): s = s.replace('{' + k + '}', x)
open(f'{R}/{T}/findings.html', 'w').write(s); print(v)
