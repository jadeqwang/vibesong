# look27.py TAG : r24 temple fork: look entry for the temple strand card material (shader temple_strand); W27_STRAND_LOOK = extra uniforms as a python dict literal
import sys, json, os, ast
p = f'/home/jade/Documents/vibesong/work/jade_r15/build/{sys.argv[1]}_look.json'; l = json.load(open(p)); d = {'shader': 'temple_strand'}; d.update(ast.literal_eval(os.environ.get('W27_STRAND_LOOK', '{}')))
l['JadeTempleStrand'] = d; json.dump(l, open(p, 'w'), indent=1); print('LOOK27', sys.argv[1], d)
