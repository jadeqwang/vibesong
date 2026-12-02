# QA of the native clip's heroes, v7 vs v8 feet (engine/checkpoints/native_world_v8.md).
#   .venv/bin/python tools/qa_v8.py <v7_dump_tag> <v8_dump_tag> <v7_render_tag> <v8_render_tag>   e.g. pd_v7 pd_v8 nat2 nat3
# 1. bakeoff/qa/check.py on out/<tag>/native.pose.json (30 Hz = the clip's own output-frame times) -> bakeoff/qa/out/native_<tag>.{md,json}
# 2. landing timing: hero.gd "physics landing" line in each render log and dump log
# 3. same motion as the 120 Hz bakeoff/godot dumps (godot/out/v7|v8/godot.pose.json, whose QA = godot_v7 / godot_v8 / pt_godot_*):
#    max joint distance at common sample times -> if ~0 the 120 Hz verdicts apply to the native clip too.
# -> out/qa_v8/summary.json (rows for make_page_v3.py) + printed table
import sys, os, re, json, subprocess, numpy as np
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); VS = '/home/jade/Documents/vibesong'; PY = VS + '/.venv/bin/python'
D7, D8, R7, R8 = sys.argv[1:5]
rep = {}
for tag in (D7, D8):
    out = f'{VS}/bakeoff/qa/out/native_{tag}'
    if not os.path.exists(out + '.json'):
        subprocess.run([PY, f'{VS}/bakeoff/qa/check.py', f'{R}/out/{tag}/native.pose.json', '--to', '86.38', '--out', out], check=True, stdout=subprocess.DEVNULL)
    rep[tag] = json.load(open(out + '.json'))
def landing(log):
    m = re.search(r'physics landing at ([\d.]+) \(plan ([\d.]+)', open(log).read()) if os.path.exists(log) else None
    return float(m.group(1)) if m else None
L = {k: landing(f'{R}/out/{k}/{f}') for k, f in [(R7, 'render_show.log'), (R8, 'render_show.log'), (D7, 'dump.log'), (D8, 'dump.log')]}
def equiv(tag, gtag):
    a = json.load(open(f'{R}/out/{tag}/native.pose.json')); b = json.load(open(f'{VS}/bakeoff/godot/out/{gtag}/godot.pose.json')); res = {}
    for cid, ca in a['characters'].items():
        cb = b['characters'][cid]; ta = np.array(ca['t']); tb = np.array(cb['t'])
        ja = ca['joints']; jb = cb['joints']; jj = [j for j in ja if j in jb]
        ia = [ja.index(j) for j in jj]; ib = [jb.index(j) for j in jj]; worst = (0.0, None, None); n = 0
        for i, t in enumerate(ta):
            k = int(np.argmin(np.abs(tb - t)))
            if abs(tb[k] - t) > 1e-3 or ca['pos'][i] is None or cb['pos'][k] is None: continue
            pa = np.array([ca['pos'][i][x] for x in ia], float); pb = np.array([cb['pos'][k][x] for x in ib], float)
            dd = np.linalg.norm(pa - pb, axis=1); n += 1
            if np.nanmax(dd) > worst[0]: worst = (float(np.nanmax(dd)), float(t), jj[int(np.nanargmax(dd))])
        res[cid] = {'n_common': n, 'max_cm': round(100 * worst[0], 2), 't': worst[1], 'joint': worst[2]}
    return res
EQ = {D7: equiv(D7, 'v7'), D8: equiv(D8, 'v8')}
rows = []
for cid in ('jade', 'max', 'charlie'):
    c7, c8 = rep[D7]['characters'][cid], rep[D8]['characters'][cid]
    pf = lambda c: f"{c['d_pops']['status']} {c['d_pops']['n_events']}" + (' (' + ', '.join(f"{e['t']:.3f} {e['joint']} {e['size_cm']}" for e in c['d_pops']['events'][:8]) + ')' if c['d_pops']['events'] else '')
    rows.append([f'{cid}: pops (events, t joint cm)', pf(c7), pf(c8)])
    ff = lambda c: f"{c['c_feet']['status']} worst slide {c['c_feet'].get('worst_slide_cm', '?')} cm, sinks {len(c['c_feet'].get('sink', []))}"
    rows.append([f'{cid}: feet', ff(c7), ff(c8)])
    if cid == 'jade':
        gf = lambda c: f"{c['e_gravity']['status']} {c['e_gravity']['worst_g_com']}@{c['e_gravity']['worst_t']}"
        rows.append(['jade: jump gravity g_com (limit 11.28)', gf(c7), gf(c8)])
rows.append(['jade: physics landing (plan 84.352)', f"{L[R7]} (render), {L[D7]} (dump)", f"{L[R8]} (render), {L[D8]} (dump)"])
for cid in ('jade', 'max', 'charlie'):
    rows.append([f'{cid}: max joint diff vs 120 Hz bakeoff/godot dump', f"{EQ[D7][cid]['max_cm']} cm ({EQ[D7][cid]['n_common']} samples)", f"{EQ[D8][cid]['max_cm']} cm ({EQ[D8][cid]['n_common']} samples)"])
note = ('Sampled at 30 Hz (one sample per video frame, first motion-blur sub-frame), so check.py pop thresholds see 4x larger steps than in the '
        '120 Hz reports; compare the two columns with each other. The last rows check the native clip moves the heroes exactly like the 120 Hz '
        'bakeoff/godot runs, whose full QA is bakeoff/qa/out/godot_v7.md / godot_v8.md (Jade pops FAIL 7 -> PASS 0).')
S = {'rows': rows, 'note': note, 'landing': L, 'equiv': EQ, 'reports': {k: f'bakeoff/qa/out/native_{k}.md' for k in (D7, D8)}}
os.makedirs(f'{R}/out/qa_v8', exist_ok=True); json.dump(S, open(f'{R}/out/qa_v8/summary.json', 'w'), indent=1)
for r in rows: print(' | '.join(map(str, r)))
print(json.dumps(EQ))
