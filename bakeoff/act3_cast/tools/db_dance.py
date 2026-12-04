# (db) dance battle (bakeoff/godot_native/out/db/DANCE_BRIEF.md; engine/checkpoints/native_battle_cast.md "DANCE"): the band's dance
# segments from the free CMU takes (bakeoff/free_mocap/takes, converted by the free-mocap agent; CMU = free for all uses, credit
# courtesy: "The data used in this project was obtained from mocap.cs.cmu.edu ... NSF EIA-0196217").
#   .venv/bin/python bakeoff/act3_cast/tools/db_dance.py [id ...]          (default: all DANCES)
# Per dance: playthru motion/take_tempo.py (tempo + phase onto the song's beats, accents snapped) -> take_fit.py (scale to the hero's leg,
# face the band heading, hips on the band spot db/spots.json, per-foot ground from the stage take) -> retarget.py --place world.
# Writes takes/<id>_<hero>.json + anim/<id>_<hero>.glb (same layout as a dump segment) and out/db/<id>_<hero>.report.json.
import json, os, subprocess, sys
import numpy as np
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); VS = os.path.normpath(f'{R}/../..'); PY = f'{VS}/.venv/bin/python'
PT = os.path.expanduser('~/Documents/playthru/motion'); FM = f'{VS}/bakeoff/free_mocap/takes'; MS = f'{VS}/bakeoff/motion_swap'
BEATS = [b['t'] if isinstance(b, dict) else b for b in json.load(open(f'{VS}/analysis/timing.json'))['beat_grid']['beats']]
SPOTS = json.load(open(f'{R}/db/spots.json'))
C0, D0 = 113.65, 116.885             # hard switches between the frames around W's cuts s195|s196 (113.633|113.667) and s292|s293 (116.867|116.9) (bars 69 / 71)
# id: (hero, cmu trial, src_from, src_to, song_from, song_to, per_beat, rate_range)
DANCES = {
    # fm3 2026-12-03 (Jade: M3 Running Man + R2 both good; Charlie CM3 Slide + CM4 Moonwalk both good) -> Mixamo picks; was CMU 55_27 / 141_12
    'db_c_jade':    ('jade',    'mx_jade_running_man', 1.0, 6.2, C0 - 0.08, D0 + 0.08, 1.0, [0.8, 1.35]),    # Mixamo Running Man (in place)
    # 'db_c_jade':  ('jade',    '55_27', 6.8, 12.0, C0 - 0.08, D0 + 0.08, 1.0, [0.8, 1.35]),    # the 'ant' side-to-side, arms bent
    'db_c_max':     ('max',     '93_08', 0.3, 4.6, C0 - 0.08, D0 + 0.08, 0.5, [0.8, 1.3]),      # Charleston (kicks on the 8ths)
    'db_c_charlie': ('charlie', 'mx_charlie_moonwalk_hiphop', 1.0, 6.2, C0 - 0.08, D0 + 0.08, 1.0, [0.75, 1.25]),   # Mixamo Moonwalk (travels back)
    # 'db_c_charlie': ('charlie', '141_12', 0.6, 4.7, C0 - 0.08, D0 + 0.08, 1.0, [0.75, 1.25]),   # the Twist
    'db_d_jade':    ('jade',    '143_35', 0.5, 10.0, D0 - 0.08, 119.1, 1.0, [0.8, 1.3]),        # UNISON: the Macarena, one move per beat
    'db_d_max':     ('max',     '143_35', 0.5, 10.0, D0 - 0.08, 119.1, 1.0, [0.8, 1.3]),
    'db_d_charlie': ('charlie', '143_35', 0.5, 10.0, D0 - 0.08, 119.1, 1.0, [0.8, 1.3]),
}
TRAVEL = {'db_c_charlie'}   # dances whose travel IS the move (moonwalk): hips pinned to the spot at the start only, not mid / end
TRAVEL_START = {'db_c_charlie': (0.0, -0.45)}   # (db2 12-04) start mark offset (dx, dz m): the moonwalk drifts ~0.9 m downstage (+z) toward the C2 lens; start 0.45 m upstage so it centres on the spot


def run(c):
    r = subprocess.run([str(x) for x in c], capture_output=True, text=True)
    if r.returncode: raise SystemExit(' '.join(map(str, c[:3])) + '\n' + r.stdout[-1500:] + r.stderr[-2500:])
    return r.stdout.strip()


def leg(T):
    P = np.array(T['P'][0]); ix = {n: i for i, n in enumerate(T['names'])}
    return float(np.mean([np.linalg.norm(P[ix[s + '_Hip']] - P[ix[s + '_Knee']]) + np.linalg.norm(P[ix[s + '_Knee']] - P[ix[s + '_Ankle']]) for s in 'LR']))


def heading(T, a=None, b=None):
    P = np.array(T['P']); ix = {n: i for i, n in enumerate(T['names'])}; t = T['t0'] + np.arange(len(P)) / T['fps']
    m = np.ones(len(P), bool) if a is None else (t >= a) & (t <= b)
    l = P[m, ix['L_Hip']] - P[m, ix['R_Hip']]; f = np.cross(l, [0.0, 1.0, 0.0]).mean(0)
    return float(np.degrees(np.arctan2(f[0], f[2])))


def recontact(path):
    """contact flags re-measured on the fitted world take (the CMU conversions under-detect contacts on the balls of the feet: Twist /
    Charleston): a foot is planted where its lower point (ankle or ball) is within 4 cm of its own lowest level over the take (above the
    per-foot ground) and moves < 0.45 m/s horizontally; runs shorter than 0.08 s dropped"""
    T = json.load(open(path)); P = np.array(T['P']); ix = {n: i for i, n in enumerate(T['names'])}; fps = T['fps']
    for s in 'LR':
        g = np.array(T['ground_track'][s]); lo = np.minimum(P[:, ix[s + '_Ankle'], 1] - 0.06, P[:, ix[s + '_Foot'], 1]) - g
        v = np.linalg.norm(np.gradient(P[:, ix[s + '_Foot'], [0, 2]], axis=0), axis=1) * fps
        f = (lo < np.percentile(lo, 3) + 0.04) & (v < 0.45); i = 0; f = f.copy()
        while i < len(f):
            if f[i]:
                j = i
                while j + 1 < len(f) and f[j + 1]: j += 1
                if (j - i + 1) / fps < 0.08: f[i:j + 1] = False
                i = j
            i += 1
        T['contact'][s]['flag'] = f.astype(int).tolist()
    json.dump(T, open(path, 'w'))
    return {s: round(float(np.mean(T['contact'][s]['flag'])), 2) for s in 'LR'}


def build(did):
    h, trial, s0, s1, t0, t1, pb, rr = DANCES[did]
    os.makedirs(f'{R}/out/db', exist_ok=True); tmp = f'{R}/out/db/{did}'
    src = f'{FM}/{trial}.take.json' if not trial[0].isdigit() else f'{FM}/cmu_{trial}.take.json'   # CMU trial number or a take name (mx_*, rk_*)
    print(run([PY, f'{PT}/take_tempo.py', '--take', src, '--out', f'{tmp}.tempo.json', '--src-from', s0, '--src-to', s1, '--song-from', t0, '--song-to', t1,
               '--beats', *[b for b in BEATS if t0 - 1 < b < t1 + 1], '--per-beat', pb, '--rate-range', *rr, '--snap', 0.06, '--report', f'{tmp}.tempo.report.json']))
    T = json.load(open(f'{tmp}.tempo.json'))
    # scale: hero leg / capture leg (the hero leg = its 100STYLE scale x the 100STYLE leg, as retarget.py measures it)
    s100 = json.load(open(f'{MS}/out/scale_{h}.json'))['scale']; l100 = leg(json.load(open(f'{MS}/takes/db_idle_{h}.mm.json')))
    s = s100 * l100 / leg(T)
    yaw = SPOTS['heading_c' if did.startswith('db_c') else 'heading_d'] - heading(T)
    x, z = SPOTS[h]
    mk = ((t0 + 0.08, 4.0),) if did in TRAVEL else ((t0 + 0.08, 4.0), (0.5 * (t0 + t1), 1.0), (t1 - 0.1, 1.0))
    ox, oz = TRAVEL_START.get(did, (0.0, 0.0))
    marks = sum([['--mark', tm, x + (ox if k == 0 else 0.0), z + (oz if k == 0 else 0.0), w] for k, (tm, w) in enumerate(mk)], [])
    print(run([PY, f'{PT}/take_fit.py', '--take', f'{tmp}.tempo.json', '--out', f'{R}/takes/{did}.json', '--scale', s, '--hipmid', '--fix-yaw', '--yaw', yaw,
               '--ground-ref', f'{R}/takes/st_t1_{h}.json', '--report', f'{tmp}.fit.report.json'] + marks)[-400:])
    print('RECONTACT', recontact(f'{R}/takes/{did}.json'))
    out = run([PY, f'{PT}/retarget.py', '--char', f'{VS}/bakeoff/common/characters/{h}.glb', '--take', f'{R}/takes/{did}.json', '--out', f'{R}/anim/{did}.glb',
               '--clip', did, '--align', 'none', '--place', 'world', '--world_ground', '0.0', '--ground', '0.0'])
    print(out.splitlines()[-1][:300])
    rep = {'id': did, 'hero': h, 'cmu': trial, 'src': [s0, s1], 'song': [t0, t1], 'scale': s, 'yaw_deg': yaw,
           'tempo': json.load(open(f'{tmp}.tempo.report.json')), 'fit': json.load(open(f'{tmp}.fit.report.json'))}
    json.dump(rep, open(f'{tmp}.report.json', 'w'), indent=1)


if __name__ == '__main__':
    for d in (sys.argv[1:] or list(DANCES)): print('==', d); build(d)
