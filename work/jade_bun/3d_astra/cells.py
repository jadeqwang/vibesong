# Count the bar's primary cells (page/publish_r38.py BAR/thr/passes) for a scores.json
import sys, json, importlib.util
spec = importlib.util.spec_from_file_location('pub', '/home/jade/Documents/vibesong/work/jade_r15/page/publish_r38.py'); pub = importlib.util.module_from_spec(spec); spec.loader.exec_module(pub)
S = json.load(open(sys.argv[1])); n = ok = 0; fails = []
for v, _, primary in pub.VIEWS:
    if not primary or v not in S: continue
    for k in pub.BAR:
        t = pub.thr(k, v, primary)
        if t is None: continue
        val = pub.get(S[v], k); p = pub.passes(k, val, t); n += 1; ok += bool(p)
        if not p: fails.append((v, k, val, t))
print(f'CELLS {ok}/{n}', fails)
