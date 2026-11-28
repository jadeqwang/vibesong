"""raw engine dump (dump_engine.mjs) -> bakeoff-pose-v1 (+ optional bakeoff/common/scene_82_86.json camera/scene hints).
usage: convert_engine.py raw_current.json.gz out/current.pose.json [--config current] [--scene ../../common/scene_82_86.json]
Engine world units -> metres at UPM = 71/1.6 = 44.375 u/m (r14 eng_ana: Jade crown ~71 u = 1.60 m); axes unchanged (+Y up, right-handed),
no origin shift. Joint names mapped to Mixamo; Spine1/Spine2/Shoulder/Head/HeadTop_End/Toe_End are synthesised as fixed points in
the rigid r10 parts' joint frames (the r10 chest / head / toe are single rigid parts).
"""
import gzip, json, sys, argparse, os, warnings
warnings.filterwarnings("ignore", category=RuntimeWarning)
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import posefmt as PF

UPM = 71.0 / 1.6
HEROES = ('jade', 'max', 'charlie')
SIDE = {'L': 'Left', 'R': 'Right'}
ENG2MIX = {'legs': 'Hips', 'chest': 'Spine', 'head': 'Neck', 'bun': 'Spring_Bun1', 'cap': 'Spring_Cap1', 'hairBack': 'Spring_HairBack1', 'hairTop': 'Spring_HairTop1'}
for e, s in SIDE.items():
    ENG2MIX.update({f'shoulder{e}': f'{s}Arm', f'elbow{e}': f'{s}ForeArm', f'wrist{e}': f'{s}Hand', f'hand{e}': f'{s}HandMiddle1', f'hip{e}': f'{s}UpLeg',
                    f'knee{e}': f'{s}Leg', f'ankle{e}': f'{s}Foot', f'toe{e}': f'{s}ToeBase', f'hem{e}': f'Spring_Hem{e}1'})
# owning bone label of each rigid part (by its joint); chest / head parts are split by nearest segment below
OWN = {'body': 'Hips', 'legs': 'Hips', 'chest': '*spine', 'head': '*head', 'bun': 'Spring_Bun1', 'cap': 'Spring_Cap1', 'hairBack': 'Spring_HairBack1', 'hairTop': 'Spring_HairTop1'}
for e, s in SIDE.items():
    OWN.update({f'shoulder{e}': f'{s}Arm', f'elbow{e}': f'{s}ForeArm', f'wrist{e}': f'{s}Hand', f'hip{e}': f'{s}UpLeg', f'knee{e}': f'{s}Leg',
                f'ankle{e}': f'{s}Foot', f'toe{e}': f'{s}ToeBase', f'hem{e}': f'Spring_Hem{e}1'})
ORDER = ['Hips', 'Spine', 'Spine1', 'Spine2', 'Neck', 'Head', 'HeadTop_End']
for s in ('Left', 'Right'):
    ORDER += [f'{s}Shoulder', f'{s}Arm', f'{s}ForeArm', f'{s}Hand', f'{s}HandMiddle1']
for s in ('Left', 'Right'):
    ORDER += [f'{s}UpLeg', f'{s}Leg', f'{s}Foot', f'{s}ToeBase', f'{s}Toe_End']
PARENT = {'Hips': None, 'Spine': 'Hips', 'Spine1': 'Spine', 'Spine2': 'Spine1', 'Neck': 'Spine2', 'Head': 'Neck', 'HeadTop_End': 'Head',
          'Spring_Bun1': 'Head', 'Spring_Cap1': 'Head', 'Spring_HairBack1': 'Head', 'Spring_HairTop1': 'Head'}
for s in ('Left', 'Right'):
    PARENT.update({f'{s}Shoulder': 'Spine2', f'{s}Arm': f'{s}Shoulder', f'{s}ForeArm': f'{s}Arm', f'{s}Hand': f'{s}ForeArm', f'{s}HandMiddle1': f'{s}Hand',
                   f'{s}UpLeg': 'Hips', f'{s}Leg': f'{s}UpLeg', f'{s}Foot': f'{s}Leg', f'{s}ToeBase': f'{s}Foot', f'{s}Toe_End': f'{s}ToeBase',
                   f'Spring_Hem{s[0]}1': f'{s}Leg'})


def M4(e):
    return np.array(e, dtype=np.float64).reshape(4, 4).T   # three.js column-major -> row-major


def lin2srgb8(c):
    """engine vertex colours are linear (x AO) in 0..255 -> sRGB 8-bit"""
    x = np.clip(np.asarray(c, np.float64) / 255, 0, 1); y = np.where(x <= 0.0031308, 12.92 * x, 1.055 * x ** (1 / 2.4) - 0.055)
    return np.round(y * 255).astype(np.uint8)


def tf(M, p):
    return (M[..., :3, :3] @ np.asarray(p)[..., None])[..., 0] + M[..., :3, 3]


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('raw'); ap.add_argument('out'); ap.add_argument('--config', default='')
    ap.add_argument('--scene', default=None); ap.add_argument('--scene-also', nargs='*', default=[], help='other pose files whose cameras go to cameras_by_config')
    a = ap.parse_args()
    with gzip.open(a.raw, 'rt') if a.raw.endswith('.gz') else open(a.raw) as f:
        R = json.load(f)
    S, FR, ST = R['samples'], R['frames'], R['static']
    t = np.array([s['t'] for s in S]); tf_ = np.array([f['t'] for f in FR])
    s_of_f = np.array([int(np.argmin(np.abs(t - x))) for x in tf_])   # sample index of each frame (same eval time)
    arrays, doc = {}, {'format': PF.FORMAT, 'source': 'engine (vibesong custom three.js voxel engine), cast r10, fig native figres 2.5, bakeoff/qa/tools/dump_engine.mjs',
                       'config': a.config, 'query': R['q'], 'units': 'm', 'up': '+Y', 'handedness': 'right', 'time': 'song seconds',
                       'engine_units_per_m': UPM, 'characters': {}, 'props': {}, 'cameras': {}}
    sole_all = []
    for hero in HEROES:
        pres = [hero in s['h'] for s in S]
        jn = None
        for s in S:
            if hero in s['h']: jn = list(s['h'][hero]['J'].keys()); break
        if jn is None: continue
        T = len(S); JM = {n: np.full((T, 4, 4), np.nan) for n in jn}
        for i, s in enumerate(S):
            e = s['h'].get(hero)
            if not e: continue
            for n in jn:
                if n in e['J']: JM[n][i] = M4(e['J'][n])
        ok = np.array(pres)
        P = {ENG2MIX[n]: JM[n][:, :3, 3] for n in jn if n in ENG2MIX}
        # body vs legs (both at the hip pivot; should coincide)
        bl = np.linalg.norm(JM['body'][:, :3, 3] - JM['legs'][:, :3, 3], axis=1)[ok]
        # synthesised points: constants in joint-local frames (median over frames)
        i0 = np.where(ok)[0]
        inv = lambda M: np.linalg.inv(M)
        hl = np.median([tf(inv(JM['chest'][i]), JM['head'][i, :3, 3]) for i in i0[::10]], axis=0)
        C = JM['chest']
        P['Spine1'] = tf(C, hl / 3); P['Spine2'] = tf(C, hl * 2 / 3)
        for e_, s_ in SIDE.items():
            sl = np.median([tf(inv(C[i]), JM['shoulder' + e_][i, :3, 3]) for i in i0[::10]], axis=0)
            P[f'{s_}Shoulder'] = tf(C, np.array([0.5 * (hl[0] + sl[0]), sl[1], hl[2] + 0.25 * (sl[2] - hl[2])]))
        # surface static (per figure variant): rigid parts local -> per-frame world via mesh matrixWorld; skinned: world given
        vns = sorted({f['h'][hero]['vn'] for f in FR if hero in f['h']})
        pts_meta, groups = [], []   # (vn, key, k)
        for vn in vns:
            for key, p in ST[vn]['parts'].items():
                if p['owner'] == 'guitar': continue
                n = len(p['faces']); groups.append((vn, key, len(pts_meta), n)); pts_meta += [(vn, key, k) for k in range(n)]
        NP = len(pts_meta); TF = len(FR); SP = np.full((TF, NP, 3), np.nan, np.float32); cols = np.zeros((NP, 3), np.uint8); own = [''] * NP; grp = [''] * NP
        for vn, key, o, n in groups:
            p = ST[vn]['parts'][key]; cols[o:o + n] = lin2srgb8(np.array(p['col']).reshape(-1, 3))
            for k in range(n):
                own[o + k] = OWN.get(p['owners'][k], p['owners'][k]) if p['skinned'] else OWN.get(p['owner'], p['owner'])
                grp[o + k] = f'{vn}:{key.split("#")[0][4:]}'
            loc = np.array(p['loc']).reshape(-1, 3)
            for fi, f in enumerate(FR):
                e = f['h'].get(hero)
                if not e or e['vn'] != vn: continue
                r = e['M'].get(key)
                if not r or not r['vis']: continue
                SP[fi, o:o + n] = np.array(r['world']).reshape(-1, 3) if p['skinned'] else tf(M4(r['mw']), loc)
        # head top / toe end from the head / toe part points in their joint frames
        def local_pts(part, joint):
            out = []
            for vn, key, o, n in groups:
                if not key.startswith('r10_' + part + '#'): continue
                for fi in range(0, TF, 8):
                    i = s_of_f[fi]
                    if not ok[i] or not np.isfinite(SP[fi, o]).all(): continue
                    out.append(tf(inv(JM[joint][i]), SP[fi, o:o + n].astype(np.float64)))
                break
            return np.concatenate(out) if out else None
        hp = local_pts('head', 'head')
        top = hp[hp[:, 1] > np.percentile(hp[:, 1], 97)]; crown = np.array([top[:, 0].mean(), hp[:, 1].max(), top[:, 2].mean()])
        P['HeadTop_End'] = tf(JM['head'], crown); P['Head'] = tf(JM['head'], crown * 0.3)
        for e_, s_ in SIDE.items():
            tp = local_pts('toe' + e_, 'toe' + e_)
            fw = tp[tp[:, 0] > np.percentile(tp[:, 0], 90)]
            P[f'{s_}Toe_End'] = tf(JM['toe' + e_], np.array([tp[:, 0].max(), np.median(fw[:, 1]), np.median(fw[:, 2])]))
        names = ORDER + [n for n in P if n.startswith('Spring_')]
        pos = np.stack([P[n] for n in names], 1) / UPM; pos[~ok] = np.nan
        SP /= UPM
        # chest / head point labels: nearest spine / neck segment (fixed per point, from the first frames it is visible)
        idx = {n: i for i, n in enumerate(names)}
        own = np.array(own, dtype=object)
        for tag, cands in (('*spine', ['Spine', 'Spine1', 'Spine2', 'LeftShoulder', 'RightShoulder']), ('*head', ['Neck', 'Head'])):
            m = np.where(own == tag)[0]
            if not len(m): continue
            best = np.full(len(m), np.inf); lab = np.array([cands[0]] * len(m), dtype=object); seen = np.zeros(len(m), bool)
            for fi in range(0, TF, 4):
                X = SP[fi, m]; v = np.isfinite(X).all(1) & ~seen
                if not v.any(): continue
                Pj = pos[s_of_f[fi]]
                for c in cands:
                    d = PF.seg_dist(X[v], Pj[idx[c]], Pj[idx[PF.PRIMARY_CHILD[c]]])
                    w = np.where(v)[0]; better = d < best[w]; best[w[better]] = d[better]; lab[w[better]] = c
                seen |= v
            own[m] = lab
        key = f'char_{hero}'
        arrays[key + '_pos'] = pos.astype(np.float32); arrays[key + '_t'] = t
        arrays[key + '_surf'] = SP; arrays[key + '_surf_t'] = tf_; arrays[key + '_surf_col'] = cols
        ch = {'joints': names, 'parents': [PARENT.get(n) for n in names], 't': {'$npz': key + '_t'}, 'pos': {'$npz': key + '_pos'},
              'surface': {'labels': list(own), 'groups': grp, 'colors': {'$npz': key + '_surf_col'}, 't': {'$npz': key + '_surf_t'}, 'pos': {'$npz': key + '_surf'}},
              'extra': {'engine_variants': vns, 'engine_joint_map': {k: v for k, v in ENG2MIX.items() if k in jn}, 'body_vs_legs_max_m': float(np.nanmax(bl) / UPM) if len(bl) else None,
                        'synthesised': ['Spine1', 'Spine2', 'LeftShoulder', 'RightShoulder', 'Head', 'HeadTop_End', 'LeftToe_End', 'RightToe_End'],
                        'HandMiddle1_note': 'engine hand grip point (palm centre), not the knuckle'}}
        # height: standing crown (all head + head-spring points) above ground, measured later after ground estimate
        hm = np.isin(own, ['Neck', 'Head', 'Spring_Bun1', 'Spring_Cap1', 'Spring_HairBack1', 'Spring_HairTop1'])
        fm = np.isin(own, ['LeftFoot', 'RightFoot', 'LeftToeBase', 'RightToeBase'])
        with np.errstate(all='ignore'):
            crown_y = np.nanmax(SP[:, hm, 1], axis=1); sole_y = np.nanmin(SP[:, fm, 1], axis=1)
        ch['_crown'] = crown_y; ch['_sole'] = sole_y; sole_all.append(sole_y)
        doc['characters'][hero] = ch
        # guitar prop
        G = [s['h'][hero].get('gtr') if hero in s['h'] else None for s in S]
        if any(G):
            g0 = next(g for g in G if g); u = g0['u']; g47 = g0['g47']
            FM = np.full((T, 4, 4), np.nan); vis = np.zeros(T, bool)
            for i, g in enumerate(G):
                if g: FM[i] = M4(g['frame']); vis[i] = g['vis']
            # guitar surface points (world) at frames + their frame-local coordinates
            gg = [(vn, k, p) for vn in vns for k, p in ST[vn]['parts'].items() if p['owner'] == 'guitar']
            GP = []; gcol = []
            for vn, k, p in gg:
                loc = np.array(p['loc']).reshape(-1, 3); W = np.full((TF, len(loc), 3), np.nan, np.float32)
                for fi, f in enumerate(FR):
                    e = f['h'].get(hero)
                    if not e or e['vn'] != vn: continue
                    r = e['M'].get(k)
                    if r and r['vis']: W[fi] = tf(M4(r['mw']), loc)
                GP.append(W); gcol.append(np.array(p['col']).reshape(-1, 3))
            GP = np.concatenate(GP, 1); gcol = lin2srgb8(np.concatenate(gcol))
            nfin = np.array([np.isfinite(GP[fi]).all(1).sum() if np.isfinite(FM[s_of_f[fi]]).all() else 0 for fi in range(TF)]); fi0 = int(np.argmax(nfin))
            X0 = GP[fi0][np.isfinite(GP[fi0]).all(1)].astype(np.float64)
            Lc = tf(np.linalg.inv(FM[s_of_f[fi0]]), X0)   # frame-local (canonical guitar frame, x along the neck)
            xs = np.linspace(Lc[:, 0].min(), Lc[:, 0].max(), 41); wid = []
            for x0, x1 in zip(xs[:-1], xs[1:]):
                mm = (Lc[:, 0] >= x0) & (Lc[:, 0] < x1); wid.append(np.ptp(Lc[mm, 1]) if mm.sum() > 2 else 0)
            wid = np.array(wid); body_bins = np.where(wid > 0.4 * wid.max())[0]
            xb1 = xs[body_bins.max() + 1]; xc = 0.5 * (xs[:-1] + xs[1:])
            neck = Lc[(Lc[:, 0] > xb1) & (Lc[:, 0] < xs[-1] - 0.15 * (xs[-1] - xb1))]
            nc = np.median(neck[:, 1:], axis=0); rn = float(np.median(np.linalg.norm(neck[:, 1:] - nc, axis=1)))
            body = Lc[Lc[:, 0] <= xb1]; bc = np.median(body[:, 1:], axis=0)
            pts = {'grip_neck': [g47['fret'] * u, g47['wrap'][1] * u, (g47['neckZ'] + g47['wrap'][0]) * u],
                   'strum': [g47['pick'][0] * u, g47['pick'][1] * u, (g47['face'] + g47['over']) * u],
                   'grip_body': [g47['pick'][0] * u, g47['pick'][1] * u, g47['face'] * u],
                   'body_bottom': [Lc[:, 0].min(), bc[0], bc[1]], 'body_top': [xb1, nc[0], nc[1]], 'headstock_end': [Lc[:, 0].max(), nc[0], nc[1]]}
            pts['strap_bottom'] = pts['body_bottom']; pts['strap_top'] = pts['body_top']
            pn = list(pts); PW = np.stack([tf(FM, np.array(pts[n])) for n in pn], 1) / UPM
            pk = f'prop_guitar_{hero}'
            arrays[pk + '_t'] = t; arrays[pk + '_pts'] = PW.astype(np.float32); arrays[pk + '_surf'] = GP / UPM; arrays[pk + '_surf_col'] = gcol
            half_th = float(np.median(np.abs(body[:, 2] - bc[1]))) / UPM
            doc['props'][f'guitar_{hero}'] = {'kind': 'guitar', 'owner': hero, 't': {'$npz': pk + '_t'}, 'visible': vis.tolist(),
                'points': {'names': pn, 'pos': {'$npz': pk + '_pts'}},
                'capsules': [{'name': 'neck', 'a': 'body_top', 'b': 'headstock_end', 'radius': rn / UPM},
                             {'name': 'body_core', 'a': 'body_bottom', 'b': 'body_top', 'radius': half_th}],
                'grips': {'LeftHand': ['grip_neck'], 'RightHand': ['strum', 'grip_body']},
                'surface': {'labels': ['guitar'] * len(gcol), 'colors': {'$npz': pk + '_surf_col'}, 't': {'$npz': pk + '_surf_t'}, 'pos': {'$npz': pk + '_surf'}},
                'extra': {'width_profile_u': [round(float(w), 2) for w in wid], 'body_neck_split_x_u': float(xb1)}}
            arrays[pk + '_surf_t'] = tf_
    # ground: 3rd percentile of all characters' soles (82.4-86.4), metres
    allsole = np.concatenate([s[(tf_ > 82.4) & (tf_ < 86.4)] for s in sole_all]); gnd = float(np.nanpercentile(allsole, 3))
    doc['ground_y'] = gnd
    for hero, ch in doc['characters'].items():
        cr = ch.pop('_crown'); so = ch.pop('_sole')
        ch['height_m'] = float(np.nanpercentile(cr - gnd, 90))   # standing crown (p90 over the clip: the walk-dance crouches)
        ch['extra']['crown_above_ground_median_m'] = float(np.nanmedian(cr) - gnd)
    # cameras
    for cn in ('show', 'trio'):
        C = [f['cam'].get(cn) for f in FR]
        if not all(C): continue
        k = f'cam_{cn}'
        arrays[k + '_t'] = tf_; arrays[k + '_pos'] = np.array([c['pos'] for c in C]) / UPM; arrays[k + '_quat'] = np.array([c['quat'] for c in C])
        arrays[k + '_fov'] = np.array([c['fov'] for c in C]); arrays[k + '_aspect'] = np.array([c['aspect'] for c in C])
        doc['cameras'][cn] = {'t': {'$npz': k + '_t'}, 'pos': {'$npz': k + '_pos'}, 'quat': {'$npz': k + '_quat'}, 'fov_y_deg': {'$npz': k + '_fov'},
                              'aspect': {'$npz': k + '_aspect'}, 'near': float(np.median([c['near'] for c in C])) / UPM, 'far': float(np.median([c['far'] for c in C])) / UPM}
    # radii (median surface distance per bone); stored so the Godot side can compare against its own
    for hero, ch in doc['characters'].items():
        tmp = dict(ch); tmp['t'] = arrays[f'char_{hero}_t']; tmp['pos'] = arrays[f'char_{hero}_pos'].astype(np.float64)
        tmp['surface'] = dict(ch['surface']); tmp['surface']['t'] = tf_; tmp['surface']['pos'] = arrays[f'char_{hero}_surf']
        ch['radii'] = {k: round(v, 4) for k, v in PF.estimate_radii(tmp).items()}
    os.makedirs(os.path.dirname(os.path.abspath(a.out)), exist_ok=True)
    PF.save(a.out, doc, arrays)
    print('wrote', a.out, {h: (len(c['joints']), c['height_m']) for h, c in doc['characters'].items()}, 'ground', gnd)
    if a.scene:
        write_scene(a.scene, doc, arrays, R, a.config, a.scene_also)


def write_scene(path, doc, arrays, R, config='', also=()):
    """bakeoff-scene-v1: camera tracks + set hints for the Godot recreation (metres, same world frame as the pose files)"""
    def cam(cn):
        k = f'cam_{cn}'
        return {'t': arrays[k + '_t'].round(5).tolist(), 'pos': arrays[k + '_pos'].round(5).tolist(), 'quat_xyzw': arrays[k + '_quat'].round(7).tolist(),
                'fov_y_deg': arrays[k + '_fov'].round(4).tolist(), 'aspect': float(np.median(arrays[k + '_aspect'])), 'near': doc['cameras'][cn]['near'], 'far': doc['cameras'][cn]['far']}
    heroes = {}
    for h, ch in doc['characters'].items():
        p = arrays[f'char_{h}_pos']; hips = p[:, 0]; t = arrays[f'char_{h}_t']; ok = np.isfinite(hips).all(1)
        k30 = np.arange(0, len(t), int(round(R['rate'] / R['fps'])))
        heroes[h] = {'height_m': round(ch['height_m'], 4), 'present_from_s': float(t[ok][0]), 'hips_xz_30fps': [[round(float(t[i]), 4)] + ([round(float(hips[i, 0]), 4), round(float(hips[i, 2]), 4)] if ok[i] else [None, None]) for i in k30],
                     'hips_y_median_m': float(np.nanmedian(hips[:, 1])), 'engine_variants': ch['extra']['engine_variants']}
    sc = {'format': 'bakeoff-scene-v1', 'scene': '82_86 trio walk-dance (act3 turn, show main)', 'units': 'm', 'up': '+Y', 'handedness': 'right',
          'time': 'song seconds', 'engine_units_per_m': UPM, 'world_frame': 'engine world coordinates / engine_units_per_m, no offset, no rotation',
          'range_s': [R['from'], R['to']], 'camera_fps': R['fps'], 'ground_y_m': doc['ground_y'],
          'causeway': {'note': 'drawn strip road (src/scenes/act3/turn_props.js SEGS); walkable half-width +-24 u across the road (heroes keep |offset| <= ~21 u)',
                       'half_width_m': 24 / UPM, 'lane_limit_m': 21 / UPM, 'axis': 'road runs along world +X at z = 0, top surface y = 0 (= ground_y_m)',
                       'segments': [{'x0_m': x0 / UPM, 'x1_m': x1 / UPM, 'raised_at_s': te} for x0, x1, te in
                                    [[-408, 240, None], [240, 352, 82.265], [352, 552, 83.09], [552, 664, 85.56], [664, 1400, 86.385]]],
                       'segments_note': 'turn_props.js SEGS [x0, x1, raise time] in engine u (turn root assumed at the world origin: hero x/z tracks and '
                                        'ground y 0 agree); a chunk is sunken into the plaster until its raise time (null = always up). The 86.385 click is a '
                                        'cut to act3.drop: the trio teleports there (pose data after 86.385 is another shot).'},
          'heroes': heroes,
          'cameras': {'show': dict(cam('show'), note='the show camera (act3 turn v44 orbit) = what the main render shows'),
                      'trio': dict(cam('trio'), note='engine/out/dev/motion_r15/trio.mjs close-up: fixed direction (0.42,0.08,0.9) at 210 u from the low-passed hero '
                                   'centroid (y 34 u), fov 30; smoothing replayed with the --mblur 8 --shutter 0.33 call sequence of the trio_*.mp4 clips; '
                                   'before all three heroes are visible it equals the show camera')},
          'source_query': R['q'],
          'camera_convention': 'pos = camera centre; quat (x,y,z,w) = camera world rotation; camera looks down its local -Z with +Y up (three.js / glTF / Godot Camera3D); fov_y_deg vertical'}
    sc['config'] = config
    sc['cameras_by_config'] = {}
    for pp in also:   # the show camera differs per config (r15 widens the orbit 83.0-83.85), so other configs' tracks are kept too
        d2 = PF.load(pp)
        sc['cameras_by_config'][d2.get('config') or os.path.basename(pp)] = {cn: {'t': np.round(c['t'], 5).tolist(), 'pos': np.round(c['pos'], 5).tolist(), 'quat_xyzw': np.round(c['quat'], 7).tolist(),
                                                                                  'fov_y_deg': np.round(c['fov_y_deg'], 4).tolist(), 'aspect': float(np.median(c['aspect'])), 'near': c['near'], 'far': c['far']}
                                                                             for cn, c in d2['cameras'].items()}
    os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
    json.dump(sc, open(path, 'w'), indent=None, separators=(',', ':'))
    print('wrote', path)


if __name__ == '__main__':
    main()
