# free_mocap round 2: build a REVIEW cast motion_sources file = a base (frozen copy of cast/motion_sources.json) + free-mocap segments
# per hero from a plan, never touching cast/.   .venv/bin/python bakeoff/free_mocap/tools/fm2_cast.py <cast dir name> PLAN.json
# PLAN: {"jade": [{"id", "clip": fm2 clip id (anim/<id>.glb + takes/<id>.final.json), "from", "blend_s"} | {"id", "drop": true}], ...}
import json, os, sys
H = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); A = os.path.normpath(f'{H}/../act3_cast'); CD = f'{A}/{sys.argv[1]}'
src = json.load(open(f'{CD}/motion_sources.base.json')); plan = json.load(open(sys.argv[2]))
for h, segs in plan.items():
    cur = src.setdefault(h, {})
    for e in segs:
        if e.get('drop'): cur.pop(e['id'], None); continue
        if 'clip' not in e: cur[e['id']].update({k: e[k] for k in ('from', 'blend_s') if k in e}); continue   # move an existing segment
        T = json.load(open(f'{H}/takes/{e["clip"]}.final.json'))
        cur[e['id']] = {'_fm2': 1, 'song': os.path.relpath(f'{H}/anim/{e["clip"]}.glb', f'{A}/cast'), 'song_t0': T['t0'], 'from': e['from'], 'blend_s': e['blend_s'],
                        'take': os.path.relpath(f'{H}/takes/{e["clip"]}.final.json', f'{A}/cast')}
json.dump(src, open(f'{CD}/motion_sources.json', 'w'), indent=1)
print({h: sorted((v['from'], k) for k, v in src.get(h, {}).items()) for h in plan})
