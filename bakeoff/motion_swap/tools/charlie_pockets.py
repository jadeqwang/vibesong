# motion swap (Charlie fork): Charlie's REAL hands-in-pockets over the act-3 smooth cast = two playthru reach layers in target space
# "skin" (the cast-fix recipe: bakeoff/motion_canon/tools/cast_fix/charlie_cfg.py, engine/checkpoints/cast_fix_mc2_charlie.md), with
# song-time windows where his hands are free (idle / pockets walk); out (blended) for the runs, the throw / glide, the cap tricks and the
# point. Written to bakeoff/act3_cast/cast/charlie_extra.json (make_cast.py merges <hero>_extra.json layers last).
#   .venv/bin/python bakeoff/motion_swap/tools/charlie_pockets.py [--off]
import sys, os, json
sys.path.insert(0, os.path.expanduser('/home/jade/Documents/vibesong/bakeoff/motion_canon/tools/cast_fix'))
import charlie_cfg as cc
OUT = '/home/jade/Documents/vibesong/bakeoff/act3_cast/cast/charlie_extra.json'
# [t0, t1, enters] per hand; enters = the hand slides IN at t0 (blend + press); False = already in at a cut / clip start
WIN = {'Left': [(84.8, 87.72, False), (89.35, 94.85, True), (96.0, 100.3, True), (100.99, 106.1, False)],
       'Right': [(84.8, 87.72, False), (89.35, 94.5, True), (96.3, 100.3, True), (100.99, 102.6, False), (103.2, 104.8, True)]}
BL_IN, BL_OUT, INSET = 0.35, 0.25, 0.025
if '--off' in sys.argv:
    if os.path.exists(OUT): os.remove(OUT)
    sys.exit(0)
V, J, W, jn = cc.skin_data(cc.GLB); layers = []
for S, sg in (('Left', 1), ('Right', -1)):
    p = cc.pocket(V, J, W, jn, sg, INSET); wins = []
    for a, b, enter in WIN[S]:
        w = {'window': [a, b], 'blend_in_s': BL_IN if enter else 0.001, 'blend_out_s': BL_OUT,
             'target': {'space': 'skin', 'weights': p['weights'], 'point': p['palm'], 'd': p['d'], 'n': p['n']},
             'pole': [sg * 0.35, -0.25, -0.18], 'pole_space': 'torso', 'curl': 35, 'thumb': [25, 15], 'max_wrist_deg': 45}
        if enter: w['press'] = {'t': round(a + BL_IN, 3), 'dir': p['d'], 'depth_m': 0.05, 'dur_s': 0.3}
        wins.append(w)
    layers.append({'type': 'reach', 'hand': S, '_pocket': True, '_doc': 'motion swap: hand in the front jeans pocket (cast-fix charlie_cfg.pocket, '
                   'skin-space target %s, inset %.3f m); windows = idle / pockets walk' % (p['surface'], INSET), 'windows': wins})
json.dump({'_doc': 'Charlie extras (motion-swap Charlie fork, tools/charlie_pockets.py): real hands in pockets', 'layers': layers}, open(OUT, 'w'), indent=1)
print('pockets ->', OUT, {L['hand']: [w['window'] for w in L['windows']] for L in layers})
