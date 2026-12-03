"""qa_sum.py QA.json [--slash 86.63 87.13]: summary of the hand_prop QA dump"""
import json, sys, numpy as np
D = json.load(open(sys.argv[1])); sl = (86.63, 87.13)
if '--slash' in sys.argv: i = sys.argv.index('--slash'); sl = (float(sys.argv[i + 1]), float(sys.argv[i + 2]))
ids = sorted({k for r in D['frames'] for k in r['p']})
for pid in ids:
    R = [(r['t'], r['p'][pid]) for r in D['frames'] if pid in r['p']]
    g = lambda k: np.array([p[k] for t, p in R], float)
    T = np.array([t for t, p in R])
    pen, fp, pp, cn, wr, fl, dv = g('pen_mm'), g('finger_pen_mm'), g('palm_pen_mm'), g('contact_pts'), g('wrap_deg'), g('wrist_flex'), g('wrist_dev')
    lead = np.array([np.nan if p['tip_lead'] is None else p['tip_lead'] for t, p in R]); spd = g('speed')
    ins = (T >= sl[0]) & (T <= sl[1]) & ~np.isnan(lead)
    print(f"{pid}: frames {len(R)} | pen max {pen.max():.1f} mm (finger {fp.max():.1f}, palm {pp.max():.1f}) | contact pts min {cn.min():.0f} med {np.median(cn):.0f} | wrap min {wr.min():.0f} med {np.median(wr):.0f} deg")
    print(f"   wrist flex [{fl.min():.0f}, {fl.max():.0f}] dev [{dv.min():.0f}, {dv.max():.0f}] deg | speed max {spd.max():.1f} m/s")
    if ins.any():
        w = spd[ins]; print(f"   slash {sl}: tip-lead mean {np.average(lead[ins], weights=w):+.2f} (speed-weighted), frac leading {np.mean(lead[ins] > 0):.2f}, n {ins.sum()}")
        bad = T[ins][lead[ins] < 0]; print('   trailing at t =', np.round(bad, 3)[:20])
