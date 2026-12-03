# Feet planting stats from render_check.py dance feet.json (Blender coords: z up).
#   .venv/bin/python feet_stats.py STRIPDIR [ground_ankle_y]
# planted = ankle below (min + 2 cm) for >= 4 frames; reports slide (max horizontal drift within planted runs) and lowest sole sample.
import json, math, os, sys
d = json.load(open(os.path.join(sys.argv[1], 'feet.json'))); fps = d['fps']; res = {}
for s, tr in d['trace'].items():
    zs = [r[3] for r in tr]; zmin = min(zs); runs = []; cur = []
    for r in tr:
        if r[3] < zmin + 0.02: cur.append(r)
        else:
            if len(cur) >= 4: runs.append(cur)
            cur = []
    if len(cur) >= 4: runs.append(cur)
    slides = [max(math.hypot(r[1] - run[0][1], r[2] - run[0][2]) for r in run) for run in runs]
    res[s] = dict(ankle_min=round(zmin, 4), ankle_max=round(max(zs), 4), toe_min=round(min(r[4] for r in tr), 4), planted_runs=len(runs),
                  planted_frames=sum(len(r) for r in runs), frames=len(tr), max_slide_cm=round(100 * max(slides or [0]), 2),
                  median_slide_cm=round(100 * sorted(slides)[len(slides) // 2], 2) if slides else None)
summ = 'feet: ' + ', '.join('%s planted %d/%d fr, max slide %.1f cm, ankle min %.3f' % (s, v['planted_frames'], v['frames'], v['max_slide_cm'], v['ankle_min'])
                            for s, v in res.items())
res['summary'] = summ; json.dump(res, open(os.path.join(sys.argv[1], 'feet_stats.json'), 'w'), indent=1); print(json.dumps(res, indent=1))
