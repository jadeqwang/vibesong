"""merge_fragment.py BASE.json FRAGMENT.json OUT.json [--abs]: apply the unit-JADE fragment to a cast jade.json.
model replaced; springs.overrides += springs_overrides_add; surface_exclude += ...; layers += layers_add (replacing a layer with the same
type+id). --abs rewrites relative paths (resolved against BASE's directory) to absolute so OUT can live anywhere."""
import json, os, sys
base_p, frag_p, out_p = sys.argv[1:4]; ab = '--abs' in sys.argv
B = json.load(open(base_p)); F = json.load(open(frag_p)); bd = os.path.dirname(os.path.abspath(base_p))
B['model'] = F['model']
sp = B.setdefault('springs', {}); ov = sp.setdefault('overrides', [])
for o in F.get('springs_overrides_add', []):
    ov[:] = [x for x in ov if x.get('contains') != o['contains']] + [o]
if 'springs_colliders' in F: sp['colliders'] = F['springs_colliders']; sp['collide_chains'] = F.get('springs_collide_chains', [])
se = B.setdefault('surface_exclude', [])
for s in F.get('surface_exclude_add', []):
    if s not in se: se.append(s)
L = B.setdefault('layers', [])
for l in F.get('layers_add', []):
    L[:] = [x for x in L if not (x.get('type') == l['type'] and x.get('id') == l.get('id'))] + [l]
B['_jade_fragment'] = os.path.relpath(os.path.abspath(frag_p), bd)
def fix(o):
    if isinstance(o, dict): return {k: (os.path.normpath(os.path.join(bd, v)) if isinstance(v, str) and k in ('model', 'song', 'take', 'timemap', 'config') and not os.path.isabs(v) else fix(v)) for k, v in o.items()}
    if isinstance(o, list): return [fix(x) for x in o]
    return o
if ab: B = fix(B)
json.dump(B, open(out_p, 'w'), indent=1)
print('wrote', out_p)
