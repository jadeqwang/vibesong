# act3 smooth cast, verse 2: the graphite pencil's tip in Jade's RIGHT palm frame (d, n, a) at the poke, measured from a cast dump
# (godot_native/tools/act3_cast_dump.gd --props_out). The hand_prop grip is rigid in the hand inside one grip window, so this offset lets
# tools/v2_cast.py aim the PALM such that the TIP lands on the gear housing's cog (hand drives the tool onto the object).
#   .venv/bin/python tools/v2_tip.py ../godot_native/out/act3_cast/<tag>.props.json [t=96.2]  -> cast/v2_poke_tip.json
import json, sys, os, numpy as np
D = json.load(open(sys.argv[1])); t = float(sys.argv[2]) if len(sys.argv) > 2 else 96.2
T = np.array(D['t']); k = int(np.argmin(np.abs(T - t))); J = D['c']['jade']
pen = next(n for n in J if n.startswith('hand_prop_') and n.endswith('_R'))
tp = np.array(J[pen][k][:3]); P = np.array(J['palm_Right'][k]); pc = P[:3]; F = P[3:12].reshape(3, 3).T   # columns d, n, a
loc = F.T @ (tp - pc)
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
json.dump({'_doc': f'tip of {pen} in the right palm frame (d, n, a), m, at t {T[k]:.3f} from {sys.argv[1]} (tools/v2_tip.py)', 'tip_in_palm': list(np.round(loc, 4))},
          open(f'{R}/cast/v2_poke_tip.json', 'w'), indent=1)
print('tip_in_palm', np.round(loc, 4), 'dist', round(float(np.linalg.norm(loc)), 4))
