# act3 smooth cast: per-hero playthru-character-v1 configs + contact timemaps for one retargeted segment (engine/checkpoints/smooth_cast_act3.md).
#   .venv/bin/python tools/make_cast.py drop_a1
# Clip anim/<seg>_<hero>.glb (retarget.py --place world: already in the Godot world, metres), t=0 <-> take t0. Contacts = the take's flags in
# song time. Instruments from bakeoff/godot2/instruments (Max strat in front, hands free = the engine's arms; Charlie acoustic in front
# slung on his back from the drop on, like the master v4.8b shows; the current engine has it in front until 86.708).
import sys, json, os
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); seg = sys.argv[1]
CUT_A1 = 86.819
HEIGHT = {'jade': 1.6088, 'max': 1.5891, 'charlie': 1.582}
def runs(fl, t0, fps):
    out = []; i = 0
    while i < len(fl):
        if fl[i]:
            j = i
            while j + 1 < len(fl) and fl[j + 1]: j += 1
            out.append([round(t0 + i / fps, 5), round(t0 + j / fps, 5)]); i = j
        i += 1
    return out
for h in ('jade', 'max', 'charlie'):
    T = json.load(open(f'{R}/takes/{seg}_{h}.json')); t0 = T['t0']; fps = T['fps']; n = len(T['P'])
    tm = {'format': 'playthru-timemap-v1', '_doc': f'contacts of takes/{seg}_{h}.json (skel2take sole flags), song time', 'tA': t0,
          'song_range': [t0, t0 + (n - 1) / fps], 'contacts': {'left': runs(T['contact']['L']['flag'], t0, fps), 'right': runs(T['contact']['R']['flag'], t0, fps)}}
    json.dump(tm, open(f'{R}/cast/tm_{seg}_{h}.json', 'w'), indent=1)
    c = {'format': 'playthru-character-v1', '_doc': f'{h}, act 3 smooth cast segment {seg} (tools/make_cast.py). Paths relative to this file.',
         'id': h, 'model': f'../../common/characters/{h}.glb', 'height_m': HEIGHT[h], 'timemap': f'tm_{seg}_{h}.json', 'ground_y': 0.0,
         'clips': {'song': f'../anim/{seg}_{h}.glb', 'song_t0': t0}, 'start_t': t0, 'present_from': -1e9, 'active_range': [t0, t0 + (n - 1) / fps],
         'placement': {'mode': 'none'}, 'feet_ik': {'enabled': True, 'blend': True}, 'springs': {'overrides': [{'contains': 'Hem', 'stiffness': 2.0}]},
         'surface_exclude': ['hair_hatless'], 'hidden_meshes': ['hair_hatless'] if h == 'charlie' else []}
    if h in ('max', 'charlie'):
        g = json.load(open(f'{R}/../godot2/cast/{h}.json'))['instrument']
        ins = {'config': '../../godot2/instruments/' + os.path.basename(g['config']), 'placement': g['placement'], 'strap': {'mode': 'ribbon'},
               'solve_range': [t0, t0 + (n - 1) / fps], 'free_hands': [{'hand': 'Left', 'window': [t0 - 1, 999], 'blend_s': 0.001}, {'hand': 'Right', 'window': [t0 - 1, 999], 'blend_s': 0.001}]}
        if h == 'charlie': ins['carry'] = [{'mode': 'slung', 'window': [t0 - 1, 999], 'blend_s': 0.001, 'x_dir': [0.55, 0.83, 0.0], 'z_dir': [0.0, 0.0, -1.0], 'pos': [-0.05, 0.16], 'clearance_m': 0.03}]
        c['instrument'] = ins
    json.dump(c, open(f'{R}/cast/{h}.json', 'w'), indent=1)
    print(h, 't0', round(t0, 4), 'contacts', {k: len(v) for k, v in tm['contacts'].items()})
