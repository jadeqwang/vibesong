#!/usr/bin/env python3
"""head close-ups (front, 3/4) via render_r9d.  heads.py <npz> <outdir> <id>"""
import sys, json
sys.path.insert(0, '/home/jade/Documents/vibesong/tools/sprites')
import render_r9d as D, rawvox_r9 as R
R.HEADV = [('head_front', 0, 0), ('head_q34', 315, 0)]
print(json.dumps(D.render_npz(sys.argv[1], sys.argv[2], sys.argv[3], views=['head_front', 'head_q34'])))
