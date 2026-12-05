# look24.py TAG : r23 open mouths. Deep-merges the dict literal in env O24_LOOK into build/TAG_look.json (teeth / tongue look, paint.o24_lip_*, "_o24".lipopen_keys). Unset = nothing.
import json, os, ast, sys
p = f'/home/jade/Documents/vibesong/work/jade_r15/build/{sys.argv[1]}_look.json'; L = json.load(open(p)); D = ast.literal_eval(os.environ.get('O24_LOOK') or '{}')
for k, v in D.items(): L.setdefault(k, {}).update(v)
json.dump(L, open(p, 'w'), indent=1); print('LOOK24', sys.argv[1], 'keys merged', {k: sorted(v) for k, v in D.items()})
