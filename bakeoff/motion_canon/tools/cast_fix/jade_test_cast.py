# Test cast for Jade without touching CAST files: act3_cast/cast/{jade,max,charlie}.json with absolute paths -> out/cf_mc2/cast_test/,
# Jade's model swapped and her hand_prop layer replaced from a fragment-like json.  jade_test_cast.py <model.glb> [grip.json]
import json, os, sys
R = '/home/jade/Documents/vibesong/bakeoff'; SRC = f'{R}/act3_cast/cast'; OUT = f'{R}/motion_canon/out/cf_mc2/cast_test'
def absol(x, base):
    if isinstance(x, dict): return {k: absol(v, base) for k, v in x.items()}
    if isinstance(x, list): return [absol(v, base) for v in x]
    if isinstance(x, str) and x.endswith(('.glb', '.json', '.gltf', '.png')) and not os.path.isabs(x) and not x.startswith('res://'):
        return os.path.normpath(os.path.join(base, x))
    return x
os.makedirs(OUT, exist_ok=True)
for h in ('jade', 'max', 'charlie'):
    d = absol(json.load(open(f'{SRC}/{h}.json')), SRC)
    if h == 'jade':
        d['model'] = os.path.abspath(sys.argv[1])
        if len(sys.argv) > 2:
            g = absol(json.load(open(sys.argv[2])), os.path.dirname(os.path.abspath(sys.argv[2])))
            d['layers'] = [l for l in d['layers'] if l.get('type') != 'hand_prop'] + [g]
    json.dump(d, open(f'{OUT}/{h}.json', 'w'), indent=1)
print('cast_test ->', OUT)
