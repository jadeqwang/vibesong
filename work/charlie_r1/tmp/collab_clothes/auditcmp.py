"""Compare a dressed build's head metric with the pin (xcc C8 audit). usage: auditcmp.py TAG PIN
- every numeric field of metric/out/TAG/scores*.json vs metric/out/PIN/scores*.json (identical = abs diff 0)
- pixel maxdiff: TAG renders vs the pin re-rendered with the same godot copy (metric/out/TAG_pinref), whole image and inside each
  view's metric crop
Writes metric/out/TAG/c8_audit.json and prints a summary."""
import sys, json, glob, os, numpy as np, cv2
tag, pin = sys.argv[1], sys.argv[2]
W = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
o = f'{W}/metric/out'


def flat(d, p=''):
    for k, v in d.items():
        if isinstance(v, dict):
            yield from flat(v, p+k+'.')
        elif isinstance(v, (int, float)) and not isinstance(v, bool):
            yield p+k, float(v)


rep = dict(rows={}, pixels={})
cells_changed = 0
for fn in ('scores.json', 'scores_expr.json'):
    a = json.load(open(f'{o}/{tag}/{fn}')); b = json.load(open(f'{o}/{pin}/{fn}'))
    for view in b:
        if view not in a: rep['rows'][view] = 'MISSING'; continue
        fa = dict(flat(a[view])); fb = dict(flat(b[view]))
        diff = {k: fa[k]-fb[k] for k in fb if k in fa and not k.startswith('cam.') and fa[k] != fb[k]}
        rep['rows'][view] = dict(identical=not diff, lpips=fa.get('lpips'), lpips_pin=fb.get('lpips'),
                                 changed={k: round(v, 6) for k, v in list(diff.items())[:12]})
        cells_changed += bool(diff)
for f in sorted(glob.glob(f'{o}/{tag}/head_*.png')):
    v = os.path.basename(f)[:-4]; g = f'{o}/{tag}_pinref/{v}.png'
    if not os.path.exists(g): continue
    A = cv2.imread(f).astype(int); B = cv2.imread(g).astype(int); d = np.abs(A-B).max(2)
    crop = None
    for fn in ('scores.json', 'scores_expr.json'):
        s = json.load(open(f'{o}/{tag}/{fn}'))
        if v in s and 'crop' in s[v]: crop = s[v]['crop']
    dc = d[crop[1]:crop[3], crop[0]:crop[2]] if crop else d
    ys, xs = np.nonzero(d > 0)
    rep['pixels'][v] = dict(maxdiff=int(d.max()), maxdiff_in_crop=int(dc.max()), px_changed=int((d > 0).sum()),
                            px_changed_in_crop=int((dc > 0).sum()), top_changed_row=int(ys.min()) if len(ys) else None)
rep['summary'] = dict(rows=len(rep['rows']), rows_identical=sum(1 for r in rep['rows'].values() if isinstance(r, dict) and r['identical']),
                      views_with_crop_pixels_changed=sum(1 for p in rep['pixels'].values() if p['px_changed_in_crop']))
json.dump(rep, open(f'{o}/{tag}/c8_audit.json', 'w'), indent=1)
print(json.dumps(rep['summary'])); print(json.dumps(rep['pixels']))
