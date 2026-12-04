# fm3: run the playthru foot-orientation QA (qa/tools/foot_orient.py: splay / swing / flutter / knee-foot twist) over a list of picks,
# source + retargeted onto the cast glb, with the CURRENT retarget and (for comparison) the legacy flat-foot blend.
#   .venv/bin/python bakeoff/free_mocap/tools/fm3_foot_qa.py specs/fm3/foot_qa.json out/fm3/foot_qa   -> .json + .md
import json, os, sys
H = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, os.path.expanduser('~/Documents/playthru/qa/tools'))
import foot_orient as F
S = json.load(open(sys.argv[1] if os.path.isabs(sys.argv[1]) else f'{H}/{sys.argv[1]}')); out = sys.argv[2] if os.path.isabs(sys.argv[2]) else f'{H}/{sys.argv[2]}'
res = []; L = ['| pick | window (take s) | source | retarget (fixed) | retarget (old blend) | why |', '|---|---|---|---|---|---|']
for it in S['items']:
    spec = f"{H}/{it['take']}" + (f":{it['t'][0]}:{it['t'][1]}" if 't' in it else ''); ch = os.path.normpath(f"{H}/{S['char_dir']}/{it['char']}.glb")
    r = F.run(spec, ch, None, None, it['profile']); r0 = F.run(spec, ch, {'flat_legacy': True}, None, it['profile'])
    why = []
    for lab, rr in (('src', r['source']), ('ret', r['retarget'])):
        for s, f in rr['feet'].items():
            for k, v in f['verdict'].items():
                if v in ('WARN', 'FAIL'):
                    val = {'flutter': f['flutter_deg'], 'swing': f['swing_deg'], 'splay': f['splay_max_deg'], 'twist': f['twist_deg']}[k]
                    tt = {'flutter': f['flutter_t'], 'swing': f['swing_t'], 'splay': f['splay_max_t'], 'twist': f['twist_t']}[k]
                    why.append(f"{lab} {s} {k} {val:.0f} @{tt:.2f} {v}")
    res.append({'id': it['id'], 'label': it['label'], 'profile': it['profile'], 'window': r['window'], 'source': r['source']['verdict'],
                'retarget': r['retarget']['verdict'], 'retarget_legacy': r0['retarget']['verdict'], 'verdict': r['verdict'], 'why': why,
                'metrics': {'source': r['source']['feet'], 'retarget': r['retarget']['feet']}})
    L.append(f"| {it['label']} ({it['profile']}) | {r['window'][0]:.2f}-{r['window'][1]:.2f} | {r['source']['verdict']} | {r['retarget']['verdict']} | {r0['retarget']['verdict']} | {'; '.join(why[:4])} |")
os.makedirs(os.path.dirname(out), exist_ok=True); json.dump(res, open(out + '.json', 'w'), indent=1); open(out + '.md', 'w').write('\n'.join(L) + '\n'); print('\n'.join(L))
