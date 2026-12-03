# act3 smooth cast: engine skeleton dump (tools/dump_skel.mjs) -> playthru-skel-v1 (one character per hero) for playthru motion/skel2take.py.
#   .venv/bin/python tools/r10_skel.py skel/drop_a1.json skel/drop_a1.skel.json
# Rest = the r10 rig's rest pivots (F.rig.piv, figure-root frame, design units = engine world units at figscale 1.3), soles = heel / ball /
# toe (F.rig.foot, ankle space). A hero whose visible variant changes mid-range (charlie <-> charlie_nohat) keeps the first variant's rest
# (same skeleton). Also writes the guitar holder world matrix per frame (props.<hero>.guitar) for the instrument carry data.
# (cast a2) per-foot ground: the engine's own deck under each ankle (talos_plan.js deckYA5: causeway 0, the plank slope z 64..242, mesa
# LY = 10 u), written as characters.<hero>.ground {L, R} (source units per frame, playthru-skel-v1 optional field) for skel2take.
import sys, json, math
def deckA5(x, z):
    if z <= 64: return 0.0
    if z >= 242: return 10.0
    return 10.0 * (z - 64) / 178.0
# (v2cast) verse 2 (verse2_r5.js): Room 2 94.204-101.0 = talos_plan.js groundR2 (terrace y 44 over the mesa TOP 10; Max's lift pad rises
# with liftY(t): liftRise5 three jerks / stall / free after the poke, down after RK.off), Room B 101.0- = groundB (the 一 stroke bridge
# lane at TOP + 1.5). Chosen by sample time; samples before 94.2 keep deckA5 (drop output unchanged).
def _cl(x): return max(0.0, min(1.0, x))
def _sm(x): x = _cl(x); return x * x * (3 - 2 * x)
def liftRise5(t):
    t0, stall, free, top = 95.9, 96.18, 96.26, 96.36
    if t < t0: return 0.0
    if t < stall:
        u = (t - t0) / (stall - t0); k = min(2, int(u * 3)); f = _cl((u * 3 - k) / 0.55); return 0.4 * (k / 3 + f * f * (3 - 2 * f) / 3)
    if t < free: return 0.4 + 0.012 * math.sin((t - stall) * 90) * (1 - 0.5 * _cl((t - stall) / 0.2))
    return 0.4 + 0.6 * _sm((t - free) / (top - free))
def liftY(t): return (56 - 10) * liftRise5(t) * (1 - _sm((t - 96.613 - 0.05) / 0.5))
def groundR2(x, z, t):
    if abs(x - 624) < 16 and abs(z - 314) < 16: return 10 + 1.6 + liftY(t)
    return 44.0 if (652 <= x <= 905 and 300 <= z <= 422) else 10.0
def groundB(x, z, t): return 11.5 if (976 < x < 1114 and abs(z - 500) < 12 and 996 < x < 1094) else 10.0
def floorST(x, z): return 16.0 if math.hypot(x - 1360, z - 450) < 46 else 10.0   # (st) battle.js floorY: the stage disc (DISC = top + 6) / mesa B top
def ground_at(x, z, t):
    if t >= 109.0: return floorST(x, z)   # (st) the stage + battle line (the card 05 video hides 107.233-109.6)
    if t < 94.2: return deckA5(x, z)
    return groundR2(x, z, t) if t < 101.0 else groundB(x, z, t)
D = json.load(open(sys.argv[1])); out = {'format': 'playthru-skel-v1', 'fps': D['rate'], 't0': D['samples'][0]['t'], 'units_per_m': 44.375,
                                          'source': {'kind': 'engine r10 dump', 'file': sys.argv[1], 'q': D['q']}, 'characters': {}, 'props': {}}
PIV = {'body': 'hip', 'legs': 'hip', 'chest': 'waist', 'head': 'neck'}
for hero in ('jade', 'charlie', 'max'):
    first = next((s['h'][hero] for s in D['samples'] if hero in s['h']), None)
    if first is None: continue
    st = D['static'][first['vn']]; piv = st['piv']; loc = st['loc']
    common = set.intersection(*[set(s['h'][hero]['J']) for s in D['samples'] if hero in s['h']])   # variants differ (charlie_nohat: no cap joint)
    joints = [j for j in first['J'] if j in loc and j in common]
    rest = {}
    def rp(j):
        if j in rest: return rest[j]
        k = PIV.get(j, j)
        if k in piv: rest[j] = piv[k]
        else:
            p = rp(loc[j]['parent']) if loc[j]['parent'] else [0, 0, 0]; rest[j] = [p[i] + loc[j]['pos'][i] for i in range(3)]
        return rest[j]
    for j in joints: rp(j)
    soles = {s: {'joint': 'ankle' + s, 'points': [st['foot'][s]['heel'], st['foot'][s]['toe']] + ([st['foot'][s]['ball']] if st['foot'][s].get('ball') else [])} for s in ('L', 'R')}
    frames, vis, gtr, gnd = [], [], [], {'L': [], 'R': []}
    last = first
    for s in D['samples']:
        e = s['h'].get(hero); vis.append(e is not None); e = e or last; last = e
        frames.append([v for j in joints for v in e['J'][j]]); gtr.append(e.get('gtr', {}).get('m'))
        for sd in 'LR': m = e['J']['ankle' + sd]; gnd[sd].append(round(ground_at(m[12], m[14], s['t']), 4))
    out['characters'][hero] = {'joints': joints, 'rest': rest, 'soles': soles, 'frames': frames, 'visible': vis, 'ground': gnd, 'variants': sorted({s['h'][hero]['vn'] for s in D['samples'] if hero in s['h']})}
    if any(g is not None for g in gtr): out['props'][hero] = {'guitar': gtr}
if any('props' in s for s in D['samples']): out['room_props'] = [s.get('props', {}) for s in D['samples']]   # (v2cast) tripod / amp / housing per sample (dump_skel.mjs)
json.dump(out, open(sys.argv[2], 'w')); print('r10_skel', {h: (len(c['joints']), len(c['frames']), c['variants']) for h, c in out['characters'].items()})
