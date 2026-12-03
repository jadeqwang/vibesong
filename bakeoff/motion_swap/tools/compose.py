# motion swap: write the swap's segments into bakeoff/act3_cast/cast/motion_sources.json (keeps every entry this unit does not own,
# e.g. the stage unit's st_*). Plans: specs/plan_<hero>.json = {"segments": [{"id", "kind": "swap"|"dump", ...}]}
#   swap: {"id": <segment id or an act3 seg it overrides>, "kind": "swap", "spec": "<spec id>", "from", "blend_s"}
#   dump: {"id", "kind": "dump", "seg": "<dump seg id>", "from", "blend_s"}  (re-enter the engine dump for a special)
#   .venv/bin/python bakeoff/motion_swap/tools/compose.py [hero ...]   (MS_OFF=1: remove this unit's entries = back to the dump)
import json, os, sys
H = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); A = os.path.normpath(f'{H}/../act3_cast'); MSP = f'{A}/cast/motion_sources.json'
src = json.load(open(MSP)) if os.path.exists(MSP) else {}
heroes = [a for a in sys.argv[1:]] or ['jade', 'max', 'charlie']
for h in heroes:
    cur = src.get(h, {}); cur = {k: v for k, v in cur.items() if not v.get('_ms')}   # drop this unit's previous entries
    pp = f'{H}/specs/plan_{h}.json'
    if os.environ.get('MS_OFF') != '1' and os.path.exists(pp):
        for e in json.load(open(pp))['segments']:
            if e.get('off'): continue
            if e['kind'] == 'swap':
                T = json.load(open(f'{H}/takes/{e["spec"]}.final.json'))
                cur[e['id']] = {'_ms': 1, 'song': os.path.relpath(f'{H}/anim/{e["spec"]}.glb', f'{A}/cast'), 'song_t0': T['t0'], 'from': e['from'],
                                'blend_s': e['blend_s'], 'take': os.path.relpath(f'{H}/takes/{e["spec"]}.final.json', f'{A}/cast')}
            else:
                T = json.load(open(f'{A}/takes/{e["seg"]}_{h}.json'))
                cur[e['id']] = {'_ms': 1, 'song': f'../anim/{e["seg"]}_{h}.glb', 'song_t0': T['t0'], 'from': e['from'], 'blend_s': e['blend_s'],
                                'take': f'../takes/{e["seg"]}_{h}.json'}
    src[h] = cur
json.dump(src, open(MSP, 'w'), indent=1)
print({h: sorted((v['from'], k) for k, v in src.get(h, {}).items()) for h in heroes})
