# Post-process a bench cast (cast/<cand>.json from make_cfg.py) into Jade's act-3 look: hair-DOWN model + the unit-JADE fragment
# (springs, colliders, surface_exclude) + a hand_prop grip layer (pencils in hand, windows widened to the whole bench clip).
#   jade_cfg.py <cand> <model.glb> <grip_layer.json>
import json, os, sys, subprocess
R = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
c, model, grip = sys.argv[1], os.path.abspath(sys.argv[2]), os.path.abspath(sys.argv[3])
frag = json.load(open(f'{R}/../act3_jade/jade_cast_fragment.json'))
frag['model'] = model
g = json.load(open(grip))
for p in g['props']:
    for w in p['windows']: w['t'] = [-1e9, 1e9]
    p.pop('lead', None)            # the drop's slash strokes are not in the bench
frag['layers_add'] = [g]
tmp = f'{R}/out/cf_mc2/_frag_{c}.json'; json.dump(frag, open(tmp, 'w'), indent=1)
cp = f'{R}/cast/{c}.json'
subprocess.run([sys.executable, f'{R}/../act3_jade/tools/merge_fragment.py', cp, tmp, cp, '--abs'], check=True)
d = json.load(open(cp)); d['hidden_meshes'] = []; json.dump(d, open(cp, 'w'), indent=1)
print('jade look ->', cp)
