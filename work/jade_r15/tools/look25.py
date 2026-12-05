# look25.py TAG : r23 skin2: merge env S25_LOOK (python dict of paint_skin look overrides, e.g. "{'pore_amount': 0.06}") into build/TAG_look.json 'paint'. Run after every step that rewrites look.json.
import sys, os, json, ast
t = sys.argv[1]; p = f'/home/jade/Documents/vibesong/work/jade_r15/build/{t}_look.json'; d = json.load(open(p)); o = ast.literal_eval(os.environ.get('S25_LOOK', '{}')); d['paint'].update(o); json.dump(d, open(p, 'w')); print('LOOK25', t, o)
