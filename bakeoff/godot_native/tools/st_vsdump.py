#!/usr/bin/env python3
"""(st) st_bhv vs the engine dump: cameras (pos / aim / fov per shot), spot lights (intensity / colour / lamp / aim / angle), books (group
matrix), hero positions. Inputs: out/bhv/st_vsdump.json (tools/st_bhv_smoke.gd), ../drop_oracle/world_st/hero_tracks.json (dump_st.mjs).
  python3 tools/st_vsdump.py"""
import json, math, sys
G = json.load(open('out/bhv/st_vsdump.json'))
D = json.load(open('../drop_oracle/world_st/hero_tracks.json'))

def fwd(q):
    x, y, z, w = q
    return [-(2 * (x * z + w * y)), -(2 * (y * z - w * x)), -(1 - 2 * (x * x + y * y))]
def d3(a, b): return math.dist(a, b)
def ang(a, b):
    c = sum(x * y for x, y in zip(a, b)) / (math.hypot(*a) * math.hypot(*b)); return math.degrees(math.acos(max(-1, min(1, c))))

stats = {}
def add(k, v):
    s = stats.setdefault(k, [0, 0.0, None]); s[0] += 1
    if v > s[1]: s[1] = v
for g, t, cam, H, sp, bk, fig in zip(G, D['t'], D['cam'], D['heroes'], zip(*[D['spots']]), D['books'], D['fig']):
    pass
for k, t in enumerate(D['t']):
    g = G[k]
    if g is None: continue
    sh = g['shot']; c = D['cam'][k]
    add('cam_pos_' + sh, d3(g['p'], c['pos']))
    ef = [c['tgt'][i] - c['pos'][i] for i in range(3)]
    add('cam_dir_deg_' + sh, ang(fwd(g['q']), ef))
    add('cam_fov_' + sh, abs(g['fov'] - c['fov']))
    add('cam_focus_' + sh, d3(g['focus'], c['focus']))
    for n in ('jade', 'charlie', 'max'):
        add('hero_pos', d3(g['hp'][n], D['fig'][k][n]['g']['m'][12:15]))
    for i in range(3):
        L = g['lights'][str(i)]; E = D['spots'][k][i]['light']
        if L is None: continue
        add('spot_i', abs(L['i'] - E['i']))
        if E['i'] > 0:
            add('spot_col', max(abs(a - b) for a, b in zip(L['c'], E['col'])))
            add('spot_lamp', d3(L['m'][12:15], E['pos'])); add('spot_aim', d3(L['tg'], E['tgt'])); add('spot_angle', abs(L['angle'] - E['angle']))
    for i in range(6):
        b = g['books'][i]; e = D['books'][k][i]
        vis = bool(b)
        if vis != bool(e['v']): add('book_vis_mismatch', 1); continue
        if vis: add('book_m', max(abs(a - b2) for a, b2 in zip(b['m'], e['m'])))
for k in sorted(stats): print('%-22s n %4d  max %.3g' % (k, stats[k][0], stats[k][1]))
