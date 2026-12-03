# (v2) the r5 column-cull lists of verse 2 (r5cols.js: every registered column except the shot's columns.keep), read back once from the
# verse-2 exports' per-frame globals (glob.r5 {n, a, h} + glob.k8.r5.columns.keep) -> data/v2/r5cull.json {"<keep ids joined by ,>": {n, a, h}}.
# v2_bhv passes the list of the frame's effective keep set to look_k8 (ctx r5). World data, like the drop's r5 list.
#   python3 tools/v2_r5cull.py ../drop_oracle/world_v2a ../drop_oracle/world_v2b
import json, sys
out = {}
for W in sys.argv[1:]:
    for g in json.load(open(W + '/tracks.json'))['glob']:
        if not g or not g.get('k8'): continue
        keep = ','.join(g['k8']['r5'].get('columns', {}).get('keep', []))
        if keep in out and out[keep] != g['r5']: print('WARN two lists for keep', keep)
        out[keep] = g['r5']
json.dump(out, open('data/v2/r5cull.json', 'w')); print({k: v['n'] for k, v in out.items()})
