# act3 smooth cast: engine skeleton dump (tools/dump_skel.mjs) -> playthru-skel-v1 (one character per hero) for playthru motion/skel2take.py.
#   .venv/bin/python tools/r10_skel.py skel/drop_a1.json skel/drop_a1.skel.json
# Rest = the r10 rig's rest pivots (F.rig.piv, figure-root frame, design units = engine world units at figscale 1.3), soles = heel / ball /
# toe (F.rig.foot, ankle space). A hero whose visible variant changes mid-range (charlie <-> charlie_nohat) keeps the first variant's rest
# (same skeleton). Also writes the guitar holder world matrix per frame (props.<hero>.guitar) for the instrument carry data.
# (cast a2) per-foot ground: the engine's own deck under each ankle (talos_plan.js deckYA5: causeway 0, the plank slope z 64..242, mesa
# LY = 10 u), written as characters.<hero>.ground {L, R} (source units per frame, playthru-skel-v1 optional field) for skel2take.
import sys, json
def deckA5(x, z):
    if z <= 64: return 0.0
    if z >= 242: return 10.0
    return 10.0 * (z - 64) / 178.0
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
        for sd in 'LR': m = e['J']['ankle' + sd]; gnd[sd].append(round(deckA5(m[12], m[14]), 4))
    out['characters'][hero] = {'joints': joints, 'rest': rest, 'soles': soles, 'frames': frames, 'visible': vis, 'ground': gnd, 'variants': sorted({s['h'][hero]['vn'] for s in D['samples'] if hero in s['h']})}
    if any(g is not None for g in gtr): out['props'][hero] = {'guitar': gtr}
json.dump(out, open(sys.argv[2], 'w')); print('r10_skel', {h: (len(c['joints']), len(c['frames']), c['variants']) for h, c in out['characters'].items()})
