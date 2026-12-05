# mklook8.py BASE [hairlook.json] [k=v;k=v] : out/look8_BASE.json = build/BASE_look.json with the hair block of hair3/look.json (+ overrides)
import json, sys
H3 = '/home/jade/Documents/vibesong/work/jade_r15/hair3'; B = sys.argv[1]
L = json.load(open(f'{H3}/../build/{B}_look.json')); L['hair'] = json.load(open(sys.argv[2] if len(sys.argv) > 2 and sys.argv[2] else f'{H3}/look.json'))['hair']
out = f'{H3}/out/look8_{B}.json'
if len(sys.argv) > 3:
    for kv in sys.argv[3].split(';'):
        k, v = kv.split('='); L['hair'][k] = json.loads(v)
    out = sys.argv[4]
json.dump(L, open(out, 'w'), indent=1); print('LOOK8', out)
