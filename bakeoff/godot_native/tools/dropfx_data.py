"""(dropfx) Canonical data for the act-3 drop FX (engine/checkpoints/native_drop_a2_fx.md) from the engine dump
bakeoff/drop_oracle/fx_a2/fx.json (bakeoff/drop_oracle/tools/dump_fx.mjs):
  data/dropfx/glow.png            prebattle_props.js glowTex() canvas (128x128 RGBA), byte-exact: THE one glow texture
  data/dropfx/cap_geo.json        voxfig capGeo(0.52) (PB.cap / Q.canopy geometry: position, normal (int8 norm), color (linear), index)
  data/dropfx/firefly_rig.json    PB.bugs.firefly rig (creatures/vox.js buildRig): parts {name, parent, rest p/q/s, mesh geo + material}
  data/dropfx/anchors_engine.json engine hero anchors at 120 Hz (FALLBACK when the Godot smooth cast is absent): per sample
                                  max {hR, hL, head, strum, root}, charlie {hR, hL, head, root, nh (hatless variant visible)}, jade {..};
                                  + cam q, crysC, recvC (Room A crystal centres)
usage: .venv/bin/python tools/dropfx_data.py [../drop_oracle/fx_a2/fx.json]
"""
import json, sys, os, struct, zlib
HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(HERE, '..', 'data', 'dropfx')
src = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, '..', '..', 'drop_oracle', 'fx_a2', 'fx.json')
d = json.load(open(src)); S = d['static']; os.makedirs(OUT, exist_ok=True)

def png(path, w, h, rgba):
    raw = b''.join(b'\x00' + bytes(rgba[y * w * 4:(y + 1) * w * 4]) for y in range(h))
    ch = lambda t, b: struct.pack('>I', len(b)) + t + b + struct.pack('>I', zlib.crc32(t + b) & 0xffffffff)
    open(path, 'wb').write(b'\x89PNG\r\n\x1a\n' + ch(b'IHDR', struct.pack('>IIBBBBB', w, h, 8, 6, 0, 0, 0)) + ch(b'IDAT', zlib.compress(raw, 9)) + ch(b'IEND', b''))
g = S['glowTex']; png(os.path.join(OUT, 'glow.png'), g['w'], g['h'], g['rgba'])
r6 = lambda a: [round(float(x), 6) for x in a]
def geo(G):
    o = {k: {'n': v['n'], 'norm': v['norm'], 'data': (v['data'] if v['norm'] else r6(v['data']))} for k, v in G.items() if k != 'index'}
    o['index'] = G['index']; return o
json.dump({'_doc': 'voxfig capGeo(0.52) = PB.cap / Q.canopy geometry (engine dump)', 'geo': geo(S['cap']['geo']), 'mat': S['cap']['mat']}, open(os.path.join(OUT, 'cap_geo.json'), 'w'))
ff = S['firefly']; parts = []
for p in ff['parts']:
    q = dict(p); q['mesh'] = None if p['mesh'] is None else {'geo': geo(p['mesh']['geo']), 'mat': p['mesh']['mat'], 'matKey': p['mesh']['matKey']}; parts.append(q)
json.dump({'_doc': 'PB.bugs.firefly rig (engine dump): world = group * inner * rig.root * chain(rest TRS + anim)', 's': ff['s'], 'seed': ff['seed'], 'stance': ff['stance'], 'parts': parts},
          open(os.path.join(OUT, 'firefly_rig.json'), 'w'))
smp = []
for s in d['samples']:
    H = s['H']; e = {'t': round(s['t'], 6)}
    if 'max' in H: e['max'] = {k: r6(H['max'][k]) for k in ('hR', 'hL', 'head', 'strum', 'root') if k in H['max']}
    for cn in ('charlie', 'charlieNH'):
        if cn in H: e['charlie'] = {k: r6(H[cn][k]) for k in ('hR', 'hL', 'head', 'root')}; e['charlie']['nh'] = 1 if cn == 'charlieNH' else 0
    if 'jade' in H: e['jade'] = {k: r6(H['jade'][k]) for k in ('hR', 'hL', 'head', 'root')}
    e['camq'] = r6(s['cam']['q']); e['crysC'] = r6(s['crysC']); e['recvC'] = r6(s['recvC']); smp.append(e)
json.dump({'_doc': 'engine hero anchors (drop_r5 r10 figures, 120 Hz) = fallback for drop_fx_bhv when the smooth cast is absent', 'rate': d['rate'],
           't0': smp[0]['t'], 'samples': smp, 'lens': r6(d['samples'][0]['lens']), 'jack': r6(d['samples'][0]['jack'])}, open(os.path.join(OUT, 'anchors_engine.json'), 'w'))
print('wrote', sorted(os.listdir(OUT)), {f: os.path.getsize(os.path.join(OUT, f)) for f in os.listdir(OUT)})
