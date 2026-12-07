# Count the bar's primary cells (page/publish.py BAR/thr/passes, as tools/aw1_review.py) for a scores_head.json from xmc_score.py
import sys, json, importlib.util
spec = importlib.util.spec_from_file_location('pub', '/home/jade/Documents/vibesong/work/max_r1/page/publish.py'); pub = importlib.util.module_from_spec(spec); spec.loader.exec_module(pub)
S = json.load(open(sys.argv[1])); n = ok = 0; fails = []
for v, _, primary in pub.VIEWS:
    if not primary or v not in S: continue
    for k in pub.BAR:
        t = pub.thr(k, v, primary)
        if t is None: continue
        val = pub.get(S[v], k); p = pub.passes(k, val, t); n += 1; ok += bool(p)
        if not p: fails.append((v, k, val, t))
print(f'CELLS {ok}/{n}', fails)
