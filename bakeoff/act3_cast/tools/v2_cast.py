# act3 smooth cast, VERSE 2 (94.2333-107.15; engine verse2_r5.js, talos_plan.js R2 / R2_5 / RB5): the per-hero layers, windows and anchors
# for the segments v2_room2 (engine dump 94.204-100.996) and v2_roomB (101.0-107.2). Called by tools/make_cast.py when those segments are in
# the build (engine/checkpoints/native_verse2_cast.md). Engine data (amp jack, gear-housing cog, the carried / planted tripod's legs) comes
# from the skel dumps' room props (tools/dump_skel.mjs "(v2cast)"); world metres = engine units / 44.375.
#
# MOTION SOURCES (interim, Jade-approved): every v2 segment = the engine's evaluated voxel skeleton retargeted (dump -> take -> retarget).
# Swappable per segment through cast/motion_sources.json (see make_cast.py). CANONICAL LOCOMOTION REPLACES THE DUMP LATER in these windows
# (Jade's picks: Jade = 100STYLE Elated, Max = Proud, Charlie = TBD (upright fix pending); natural gait, a heel strike every 2 beats
# (walk) / every beat (run); dance-walk only on the stage 107.15-110.41 and the victory; Skip dance-walk only for the bridge paint run
# (drop, not here)). The specials / actions stay engine-dump layers (take_layer.py over the canonical legs):
#   Jade    94.204-94.42 idle, 94.42-94.889 VAULT FLIP (special, keep dump) | 94.889-95.92 WALK to the poke spot [688,352] (recover 0.45 s
#           then walk; canon walk) | 95.92-96.64 poke (layer over idle) | 96.64-98.6 WALK brisk along the terrace (canon walk) |
#           98.6-100.1 WALK to the gate + through (canon walk) | 100.1-101.0 idle at the gate.
#           Room B: 101.0-102.8 idle | 102.8-103.22 nod (layer 'yes') | 103.22-103.58 pickup (special/clip) | 103.58-104.54 CARRY-WALK
#           to the socket (canon walk + two-hand carry layer; FIRST PERSON 103.581-104.803, legs barely seen) | 104.54-105.75 idle, hand on
#           the tripod | 105.75-107.15 RUN across the bridge (canon run, strike every beat).
#   Max     94.204-95.3 JOG to the lift (canon run) | 95.3-95.831 hop onto the lift (special, heavy) | 95.831-96.613 ride + hop off (special)
#           | 96.613-100.12 WALK brisk along the terrace (canon walk; brief: right hand on the strat body, not playing) | 100.2-100.62
#           tests the e with his foot (special, keep dump) | 100.66-101.0 WALK through. Room B: 101.0-101.3 WALK to the amp (canon walk,
#           2 steps) | 101.3-105.8 idle at the amp, plug-in (layer) + playing (strum layer) | 105.8-107.15 JOG -> RUN across (canon run).
#   Charlie 94.204-94.95 JOG to the cap spot (canon run) | 94.95-95.6 throw / step onto the cap / bounce (specials) | 95.6-96.7 land + idle
#           (catch = layer) | 96.7-99.9 WALK to the gate (canon walk) | 100.42-101.3 duck through the gate (fast walk + additive duck layer).
#           Room B: 101.0-103.06 idle + point (layer) | 103.06-103.45 WALK to the plate (canon walk, ~3 steps) | 103.45-106.25 idle on
#           the plate, pickup clip at 105.24 (special), cap pull / place / tip (layers) | 106.25-107.15 WALK -> RUN across (canon).
import json, os
import numpy as np

UPM = 44.375
CUT = 93.6            # drop windows that ran "to the end" (999) stop inside the dance.s1 insert (93.0-94.233: no 3D heroes shown)
R2 = dict(vault=(94.42, 94.889), throw=94.97, hatDown=95.06, on=95.16, boing=95.255, land=95.6, caught=95.8, stomp=95.831, off=96.613,
          poke=(96.02, 96.2, 96.34), test=(100.2, 100.62), duck=(100.72, 101.0))
RB = dict(amp=101.36, plug_t0=101.05, plug=101.28, pick=103.44, plant=104.7, pull=105.2, hatDrop=105.52, tip=105.68, cross=105.75,
          fp=(103.581, 104.803), point=(102.78, 103.06))
TRIPOD_H = 40.0
CARRY_Y = {'Right': 38.0, 'Left': 37.0}   # grip heights on the folded tripod's legs (engine u, top 40): high, so the fists + pencils read in
                                          # the lower third of the first-person frame (the engine's own fists sit at NDC y -0.8..-1.2)
OFF_SNAP = 97.9       # the gate offsets snap in here (C2 cypress cutaway 96.667-98.267: no heroes in frame)
RELEASE = 105.40       # Charlie lets the spare cap go (palm down, ~0.3 m over the plate): FX drops it onto the plate by hatDrop 105.52
LEG_R = 0.0155        # tripod leg radius (engine CylinderGeometry 0.62-0.8 u)
PALM_OFF = 0.042       # palm centre off the leg axis: leg radius + palm soft tissue (~2.5 cm)
# (ms) motion swap (engine/checkpoints/motion_swap_act3_jade.md): the poke over the canonical idle: torso lean cap + a knee dip (m)
MS_POKE = {'lean': 50, 'dip_m': 0.0, 'plant_lean': 30, 'plant_dip_m': 0.0}   # (ms) coordinator: (a deeper press, 8 cm, did not move the tip: the arm is at full reach on the dump body); poke + tripod plant run on the DUMP body again (the swap's upright Elated idle missed the cog by 11 cm, the legs by up to 24 cm); JADE fork values were lean 80 / dip 0.10 / plant lean 45 / plant dip 0.08 (out/v2_cast.py.pre_coord.bak)


def _load(R, seg):
    p = f'{R}/skel/{seg}.json'
    return json.load(open(p)) if os.path.exists(p) else None


def _m(a): return np.array(a, float).reshape(4, 4).T     # three.js column-major -> row-major 4x4


def room_data(R):
    """static points + per-sample tripod leg frames from the v2 skel dumps (engine units -> m)"""
    out = {}
    D2 = _load(R, 'v2_room2')
    if D2:
        for s in D2['samples']:
            hs = s.get('props', {}).get('housing')
            if hs: c = _m(hs[0]['cog']); out['cog_top'] = list(np.round((c[:3, 3] + [0, 1.2, 0]) / UPM, 5)); break
    DB = _load(R, 'v2_roomB')
    if DB:
        for s in DB['samples']:
            am = s.get('props', {}).get('amp')
            if am:
                M = _m(am[0]['m']); x = M[:3, 0] / np.linalg.norm(M[:3, 0])
                out['jack'] = list(np.round(np.array(am[0]['jack']) / UPM, 5)); out['jack_dir'] = list(np.round(x, 4)); break
        ts, legs = [], []
        for s in DB['samples']:
            tp = s.get('props', {}).get('tripod')
            if tp: ts.append(s['t']); legs.append([_m(l) for l in tp[0]['legs']])
        out['tripod'] = (ts, legs)
    return out


def leg_grip(legM, y, toward, up_index=True, side='Right'):
    """palm target on a tripod leg at tripod height y (engine units; the leg mesh spans local y 0 -> -1, scaled to the leg length):
    palm centre PALM_OFF off the leg axis on the side facing `toward` (world dir, horizontal), n = palm normal into the leg, d = fingers
    wrapping round it, index side up the leg (a thumb-up power grip)"""
    p = legM @ np.array([0, -(TRIPOD_H - y) / TRIPOD_H, 0, 1.0]); p = p[:3] / UPM
    ax = -(legM[:3, :3] @ np.array([0, -1.0, 0])); ax /= np.linalg.norm(ax)          # up the leg
    o = np.asarray(toward, float); o = o - ax * o.dot(ax); o /= np.linalg.norm(o)      # palm side, perpendicular to the leg
    n = -o                                                                            # palm faces the leg
    a = ax if up_index else -ax
    d = np.cross(n, a) if side == 'Right' else np.cross(a, n)                       # Right: a = d x n ; Left: a = n x d
    return p + o * PALM_OFF, d, n


def tripod_tracks(rd, t0, t1, hand, y, mode):
    """per-sample palm track (world m) + hand frame on the carried / planted tripod. hand Right = leg 1 (+z side), Left = leg 2"""
    ts, legs = rd['tripod']; k = 1 if hand == 'Right' else 2
    P, Dd, Nn, T = [], [], [], []
    for t, L in zip(ts, legs):
        if t < t0 - 1e-6 or t > t1 + 1e-6: continue
        M = L[k]
        if mode == 'carry':   # palm on the outer side of the folded bundle (away from the other legs' centre)
            c = sum(l[:3, 3] for l in L) / 3.0; out = M[:3, 3] - c
            out[1] = 0.0
            if np.linalg.norm(out) < 1e-6: out = np.array([1.0, 0, 0])
        else:                 # planted: palm on the leg's side facing Jade (the stand spot, engine RB.STAND)
            out = np.array([982.0, 0, 487.0]) - M[:3, 3]; out[1] = 0.0
        p, d, n = leg_grip(M, y, out, side=hand)
        T.append(t); P.append(list(np.round(p, 5))); Dd.append(list(np.round(d, 4))); Nn.append(list(np.round(n, 4)))
    return {'t0': T[0], 'rate': 120.0, 'p': P, 'd': Dd, 'n': Nn}


def split_contacts(tm, times):
    for sd in ('left', 'right'):
        for ts in times:
            r = []
            for c0, c1 in tm['contacts'][sd]:
                if c0 < ts <= c1: r += [[c0, round(ts - 1 / 120, 5)], [round(ts + 1 / 120, 5), c1]]
                else: r.append([c0, c1])
            tm['contacts'][sd] = [q for q in r if q[1] - q[0] > 0.02]


def apply(h, c, tm, R):
    """add the verse-2 layers / windows to hero config c (after the drop's; before the JADE fragment's hand_prop, which stays LAST)"""
    rd = room_data(R)
    v2 = {'_doc': 'verse 2 (tools/v2_cast.py): windows in song time; engine refs talos_plan.js R2 / R2_5 / RB5'}
    if h == 'max':
        ins = c['instrument']
        # right hand: instrument-driven (strum table from the dump) only while he plays at the amp (101.30-105.78); free (clip) + the
        # reach layer's rest-on-the-body everywhere else (brief: right hand rests on the guitar body while walking)
        ins['free_hands'].append({'hand': 'Right', 'window': [105.78, 999], 'blend_s': 0.12})
        reach = next(L for L in c['layers'] if L['type'] == 'reach' and L['hand'] == 'Right')
        rest = {k: v for k, v in reach['windows'][0].items() if k not in ('window', 'blend_in_s', 'blend_out_s')}
        jack = np.array(rd['jack']); pdir = np.array(rd['jack_dir']); grip = 0.09
        plug_t = {'space': 'world', 'point': list(np.round(jack - pdir * grip, 5)), 'd': list(np.round(pdir, 4)), 'n': [0.0, -1.0, 0.0]}
        reach['windows'] += [
            dict(window=[94.0, RB['plug_t0'] + 0.04], blend_in_s=0.001, blend_out_s=0.001, **rest),           # Room 2 + the walk to the amp
            dict(window=[RB['plug_t0'] - 0.05, RB['plug'] + 0.09], blend_in_s=0.12, blend_out_s=0.07, target=plug_t,
                 press={'t': RB['plug'], 'dir': list(np.round(pdir, 4)), 'depth_m': 0.03, 'dur_s': 0.1},
                 curl=[[40, 50, 30], [46, 56, 34], [55, 62, 40], [60, 66, 42]], thumb=[30, 36], max_wrist_deg=55, lean_deg=60),   # (ms) 45 -> 60: the upright Proud body (dump crouched 60 deg)
            dict(window=[RB['cross'] + 0.03, 999], blend_in_s=0.15, blend_out_s=0.001, **rest)]                  # crossing: hand back on the body
        v2['plug'] = {'jack_m': rd['jack'], 'dir': rd['jack_dir'], 'plug_t': RB['plug']}
        if 'lean_deg' in reach['windows'][1]: reach['windows'][1]['lean_deg'] = 30   # (ms) drop plug (make_cast: 22; 50 flipped the arm at the blend-out): the upright Proud idle reaches the low jack by leaning (dump crouched 32 deg)
    if h == 'charlie':
        wp = next(L for L in c['layers'] if L['type'] == 'worn_prop')
        # Room 2: cap in the right hand 94.82-94.97 (the throw), FX flies it 94.97-95.8 (onto the cap spot, trampoline, back up), caught
        # in the right hand 95.8, back on the head at 96.02 (the reach below brings the hand up to the head)
        wp['off'] += [[R2['throw'] - 0.15, 96.02]]
        wp['held'] += [{'window': [R2['throw'] - 0.15, R2['throw']], 'hand': 'Right', 'offset': [0.0, 0.09, 0.03], 'rot_deg': [0, 0, 0]},
                       {'window': [R2['caught'], 96.02], 'hand': 'Right', 'offset': [0.0, 0.09, 0.03], 'rot_deg': [0, 0, 0]}]
        wp['external'] += [[R2['throw'], R2['caught']]]
        wp['lift'] += [{'t': RB['tip'], 'dur_s': 0.34, 'height_m': 0.07, 'tilt_deg': -17}]
        head_top = {'space': 'bone', 'bone': 'Head', 'point': [0.0, 0.215, 0.04], 'd': [0.0, 0.25, 1.0], 'n': [0.0, -1.0, 0.1]}
        brim = {'space': 'bone', 'bone': 'Head', 'point': [0.03, 0.175, 0.13], 'd': [0.0, 1.0, 0.25], 'n': [0.0, 0.1, -1.0]}
        plate = [(936 - 4) / UPM, (10 + 2.5) / UPM + 0.40, (510 + 4) / UPM]       # 40 cm over engine PLATE_PT: he lets the spare cap DROP onto the plate (the engine's hand never got lower either)
        c['layers'].append({'type': 'reach', 'hand': 'Right', 'windows': [
            dict(window=[R2['caught'] + 0.02, 96.16], blend_in_s=0.1, blend_out_s=0.1, target=head_top, curl=[[30, 36, 20]] * 4, thumb=[25, 20], max_wrist_deg=55),
            dict(window=[RB['pull'] - 0.26, RB['pull'] + 0.12], blend_in_s=0.14, blend_out_s=0.06, target=head_top, curl=[[34, 40, 24]] * 4, thumb=[28, 24], max_wrist_deg=55),
            dict(window=[RB['pull'] + 0.02, RB['hatDrop'] + 0.12], blend_in_s=0.16, blend_out_s=0.12, target={'space': 'world', 'point': list(np.round(plate, 4)), 'd': [0.0, 0.0, -1.0], 'n': [0.0, -1.0, 0.0]},
                 press={'t': RELEASE, 'dir': [0.0, -1.0, 0.0], 'depth_m': 0.06, 'dur_s': 0.12}, curl=[[34, 40, 24]] * 4, thumb=[28, 24], max_wrist_deg=60, lean_deg=55),
            dict(window=[RB['tip'] - 0.16, RB['tip'] + 0.26], blend_in_s=0.12, blend_out_s=0.12, target=brim, curl=[[45, 50, 30]] * 4, thumb=[35, 40], max_wrist_deg=55)]})
        v2['cap'] = {'spare_release_from_hand': RELEASE, 'throw': R2['throw'], 'catch': R2['caught'], 'on_head': 96.02, 'pull': RB['pull'] + 0.06, 'spare_down': RB['hatDrop'], 'tip': RB['tip'], 'plate_pt_m': plate}
    if h == 'jade':
        cog = np.array(rd['cog_top'])
        tip = np.array(json.load(open(f'{R}/cast/v2_poke_tip.json'))['tip_in_palm']) if os.path.exists(f'{R}/cast/v2_poke_tip.json') else np.array([0.0, 0.0, -0.16])
        # the poke: the graphite pencil's TIP onto the cog top (hard-shots: the hand drives the tool onto the object). Hand frame d / n =
        # a hammer fist (fingers toward the housing, palm medial); palm = tip target - the tip's offset in the palm frame (measured from
        # the hand_prop grip, cast/v2_poke_tip.json by tools/v2_tip.py)
        fw = np.array([668 - 688, 0.0, 329 - 352]); fw /= np.linalg.norm(fw); rt = np.array([-fw[2], 0.0, fw[0]])
        # hand frame: palm medial (n = -right), and d / a turned in the vertical plane so the pencil (tip offset `tip` in the palm frame,
        # whatever the grip: ice-pick or the cast-fix drummer grip) points 70 deg down, toward the housing
        n = -rt; u = fw * np.cos(np.radians(70)) + np.array([0, -1.0, 0]) * np.sin(np.radians(70)); u /= np.linalg.norm(u)
        phi = np.arctan2(tip[2], tip[0])
        for e2 in (np.cross(n, u), np.cross(u, n)):
            d = np.cos(phi) * u - np.sin(phi) * e2; a = np.sin(phi) * u + np.cos(phi) * e2
            if np.dot(np.cross(d, n), a) > 0.99: break
        F = np.stack([d, n, a], 1)
        tip_t = cog + np.array([0.0, 0.004, 0.0]) + fw * 0.02
        palm = tip_t - F @ tip
        c['layers'].append({'type': 'reach', 'hand': 'Right', 'windows': [
            dict(window=[R2['poke'][0] - 0.27, R2['poke'][2] + 0.3], blend_in_s=0.22, blend_out_s=0.2,
                 target={'space': 'world', 'point': list(np.round(palm, 5)), 'd': list(np.round(d, 4)), 'n': list(np.round(n, 4))},
                 press={'t': R2['poke'][1], 'dir': [0.0, -1.0, 0.0], 'depth_m': MS_POKE.get('press_m', 0.025), 'dur_s': 0.12}, max_wrist_deg=55, lean_deg=MS_POKE['lean']),   # (ms) lean
            dict(window=[RB['pick'] - 0.2, RB['plant'] - 0.04], blend_in_s=0.18, blend_out_s=0.12, target={'space': 'track', 'track': tripod_tracks(rd, RB['pick'] - 0.2, RB['plant'], 'Right', CARRY_Y['Right'], 'carry')}, max_wrist_deg=60, lean_deg=45),
            dict(window=[RB['plant'] - 0.16, 105.7], blend_in_s=0.12, blend_out_s=0.12, target={'space': 'track', 'track': tripod_tracks(rd, RB['plant'] - 0.16, 105.7, 'Right', 34.0, 'plant')}, max_wrist_deg=60, lean_deg=MS_POKE['plant_lean'])]})
        c['layers'].append({'type': 'reach', 'hand': 'Left', 'windows': [
            dict(window=[RB['pick'] - 0.2, RB['plant'] - 0.04], blend_in_s=0.18, blend_out_s=0.12, target={'space': 'track', 'track': tripod_tracks(rd, RB['pick'] - 0.2, RB['plant'], 'Left', CARRY_Y['Left'], 'carry')}, max_wrist_deg=60, lean_deg=45),
            dict(window=[RB['plant'] - 0.16, RB['plant'] + 0.32], blend_in_s=0.12, blend_out_s=0.1, target={'space': 'track', 'track': tripod_tracks(rd, RB['plant'] - 0.16, RB['plant'] + 0.32, 'Left', 28.0, 'plant')}, max_wrist_deg=60, lean_deg=MS_POKE['plant_lean'])]})
        # FIRST PERSON (camera at her eyes, W unit's eye rig): head, neck, torso, collars and hair hidden; arms + hands + pencils + legs drawn
        c['layers'].append({'type': 'hide_bones', 'windows': [list(RB['fp'])], 'bones': ['Head', 'HeadTop_End', 'Neck', 'Spine', 'Spine1', 'Spine2', 'LeftArm', 'RightArm'],   # upper arms too: at the plant dip they fill the lens (an FPS viewmodel = forearms + hands)
                            'prefixes': ['Spring_'], 'meshes': ['hair']})
        # FP: her eyes onto W's eye camera (the engine eye rig floats ~0.27 m over the smooth head): a placement offset for the FP shot only
        # (hard cuts both sides; legs out of frame), measured by tools/v2_fp_offset.py -> cast/v2_fp_offset.json
        FOP = os.environ.get('FP_OFFSET_JSON', f'{R}/cast/v2_fp_offset.json')   # (fm3) a review cast's own per-frame eye track (free_mocap tools/fm3_fp_track.py)
        if os.path.exists(FOP):
            FO = json.load(open(FOP))
            if FO.get('windows') and os.environ.get('MS_OFF') != '1':   # (ms) piecewise eye track (motion_swap/tools/fp_track.py), cross-faded
                for k_, (a_, b_, v_) in enumerate(FO['windows']):
                    c.setdefault('offsets', []).append({'vector': v_, 'window': [a_, b_], 'blend_s': 0.005 if k_ == 0 else FO.get('windows_blend_s', 0.08)})
            else: c.setdefault('offsets', []).append({'vector': FO['offset'], 'window': list(RB['fp']), 'blend_s': 0.005})
            split_contacts(tm, RB['fp'])   # the feet re-lock at both snaps (cuts)
        # the plant in first person (104.58 -> the K cut 104.803): the eye rig dips onto the socket and her forearms swing through the lens
        # (a white sleeve filling the frame); the master shows no hands there either (only the tripod coming down) -> not drawn
        c.setdefault('hidden', []).append([float(os.environ.get('FP_HIDE_FROM', 104.58)), RB['fp'][1]])   # (fm3) FP_HIDE_FROM: earlier for mocap set-downs that dip sooner
        c['anchors']['pencil_tip_r'] = {'palm': 'Right', 'offset': list(np.round(tip, 4))}
        if MS_POKE['dip_m']:   # (ms) motion swap: the canonical (upright Elated) body dips into the poke: a body offset down, the feet IK
            # keeps the soles on the terrace, so the knees bend (a real crouch) and the graphite tip reaches the cog (it stopped short)
            c.setdefault('offsets', []).append({'vector': [0.0, -MS_POKE['dip_m'], 0.0], 'window': [R2['poke'][0] - 0.2, R2['poke'][2] + 0.12], 'blend_s': 0.2})
        if MS_POKE['plant_dip_m']:   # (ms) and into the tripod plant (the engine figure dipped ~9 cm there too)
            c.setdefault('offsets', []).append({'vector': [0.0, -MS_POKE['plant_dip_m'], 0.0], 'window': [RB['plant'] - 0.2, RB['plant'] + 0.4], 'blend_s': 0.2})
        v2['poke'] = {'cog_top_m': list(np.round(cog, 5)), 'tip_target_m': list(np.round(tip_t, 5)), 'hit': R2['poke'][1]}
        v2['tripod'] = {'pick': RB['pick'], 'plant': RB['plant'], 'right_on_leg_to': 105.7, 'left_on_leg_to': RB['plant'] + 0.32, 'fp': list(RB['fp'])}
    # the because gate (C3, 99.6-101.0): the engine walks Charlie through the gate's centre line right where Max stands testing the e
    # (hips 10 cm apart at 100.61 on the smooth bodies, guitars through bodies; their paths cross in z): Charlie walks 0.40 m further
    # ahead (+x, toward the gate), Max stands 0.18 m back; applied from the C2 cutaway on
    if h in ('charlie', 'max'):
        split_contacts(tm, [OFF_SNAP])   # the feet re-lock at the snap (a lock held across it would slide 27 cm at its release)
        c.setdefault('offsets', []).append({'vector': [0.40, 0.0, 0.0] if h == 'charlie' else [-0.18, 0.0, 0.0], 'window': [OFF_SNAP, 101.0], 'blend_s': 0.005})   # snapped in during the C2 cypress cutaway (no heroes in frame), out at the 101.0 cut
    tm['_v2'] = v2


def leg_axis_track(rd, t0, t1, hand, y):
    """per sample: the point on the held leg's axis at tripod height y + the leg's up direction (world m) for prop_pin"""
    ts, legs = rd['tripod']; k = 1 if hand == 'Right' else 2; P, AX, T = [], [], []
    for t, L in zip(ts, legs):
        if t < t0 - 1e-6 or t > t1 + 1e-6: continue
        M = L[k]; p = M @ np.array([0, -(TRIPOD_H - y) / TRIPOD_H, 0, 1.0]); ax = -(M[:3, :3] @ np.array([0, -1.0, 0])); ax /= np.linalg.norm(ax)
        T.append(t); P.append(list(np.round(p[:3] / UPM, 5))); AX.append(list(np.round(ax, 4)))
    return {'t0': T[0], 'rate': 120.0, 'p': P, 'ax': AX}


def post(h, c, R):
    """after the JADE fragment (hand_prop): the pencils pinned along the tripod legs while both hands hold the tripod (prop_pin runs
    after hand_prop). DECISION (logged): the pencils stay in her fists through the carry (as the master's voxel fists), each lying along
    the leg that hand grips, between the palm and the leg, cap up; the fingers close round leg + pencil."""
    if h != 'jade': return
    hp = next((L for L in c['layers'] if L.get('type') == 'hand_prop'), None)
    if hp is None: return
    rd = room_data(R)
    for pr in hp['props']:
        hand = pr['hand']; y_c, y_p = (CARRY_Y['Right'], 34.0) if hand == 'Right' else (CARRY_Y['Left'], 28.0)
        t_end = 105.7 if hand == 'Right' else RB['plant'] + 0.32
        c['layers'].append({'type': 'prop_pin', 'node': 'hand_prop_' + pr['id'], 'hand': hand, 'prop_axis': pr.get('axis', [0, 1, 0]),
                            'grip_at_m': pr['grip_at_m'], 'radius_m': pr['radius_m'], 'object_radius_m': LEG_R,
                            'windows': [{'t': [RB['pick'] - 0.2, RB['plant'] - 0.04], 'blend_in_s': 0.18, 'blend_out_s': 0.001, 'track': leg_axis_track(rd, RB['pick'] - 0.2, RB['plant'], hand, y_c)},
                                        {'t': [RB['plant'] - 0.04, t_end], 'blend_in_s': 0.001, 'blend_out_s': 0.12, 'track': leg_axis_track(rd, RB['plant'] - 0.04, t_end, hand, y_p)}],
                            'curl': [[50, 55, 35], [55, 58, 38], [58, 60, 40], [60, 62, 42]], 'thumb': [40, 35]})
