"""(stfx) Map the stage FX native objects onto a battle-window oracle export (bakeoff/drop_oracle/world_st), so native_main replaces the
export's own copies (--native_map <W's map>,<this map>): stfx_cone<i> / stfx_pool<i> <- the export's cs:stage_cone_<i> / cs:stage_pool_<i>
(battle.js names P.spots[i].cone / pool so). The bugs and the checker floor are not in the export (battle_cast / battle_fx roots are
hidden outside render()): native-only, nothing to map.
usage: .venv/bin/python tools/stfx_map.py ../drop_oracle/world_st out/native_map_world_st_fx.json"""
import json, sys
W, OUT = sys.argv[1:3]
man = json.load(open(W + '/manifest.json')); res = {}
for j, o in enumerate(man['objs']):
    for kind in ('cone', 'pool'):
        for i in range(3):
            if o['path'] == f'cs:stage_{kind}_{i}': res[f'stfx_{kind}{i}'] = [j, o['uuid']]
for j, o in enumerate(man['objs']):
    if '/cast_' in o['path'] or o['path'].startswith('battle'): print('NOTE battle object in export (unmapped):', j, o['path'])
json.dump(res, open(OUT, 'w'), indent=0)
print('mapped', len(res), 'of 6:', {k: v[0] for k, v in res.items()})
