# cast_fix mc2 (Max): post-process a bench candidate's cast json after tools/make_cfg.py (make_cfg is shared: not edited).
#   .venv/bin/python tools/cast_fix/max_cfg.py <cand> [--strap taut|ribbon|surface] [--no-hinge]
# - instrument.elbow_hinge: the strumming arm's upper-arm roll comes from a fixed elbow hinge axis (upper-arm bone frame) instead of the
#   clip's bend plane, which is ill-conditioned when the clip arm is near straight (Proud's right arm: roll swung 17..157 deg).
#   Default axis = Max's rig hinge as solved by elbow_hinge "auto" on the well-bent Heavyset clip (0.7787, 0, 0.6274); blend 179,180 =
#   always the hinge (a 12..30 blend toggled between the Proud clip's plane and the hinge: 38 deg roll steps)
# - instrument.strap.mode "taut": strap on body-bound anchors, straight free spans with slight sag (playthru strap_taut.gd)
import sys, json, os, argparse
R = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
ap = argparse.ArgumentParser(); ap.add_argument('cand'); ap.add_argument('--strap', default='taut'); ap.add_argument('--no-hinge', action='store_true')
ap.add_argument('--hinge-blend', default='179,180', help='clip elbow flex (deg) range over which the clip bend plane takes over from the hinge; 179,180 = hinge always')
ap.add_argument('--hinge-right', default='0.778728,0,0.627361', help='x,y,z fixed right elbow hinge (upper-arm bone frame), e.g. measured on a well-bent clip')
a = ap.parse_args()
p = f'{R}/cast/{a.cand}.json'; c = json.load(open(p)); ins = c['instrument']
ins['strap'] = {'mode': a.strap, 'width_m': 0.05}
if not a.no_hinge:
    ins['elbow_hinge'] = {'mode': 'auto', 'blend_deg': [float(v) for v in a.hinge_blend.split(',')]}
    if a.hinge_right: ins['elbow_hinge']['axis'] = {'Right': [float(v) for v in a.hinge_right.split(',')]}
c['_doc'] += ' + tools/cast_fix/max_cfg.py'
json.dump(c, open(p, 'w'), indent=1); print('max_cfg', a.cand, 'strap', a.strap, 'hinge', not a.no_hinge)
