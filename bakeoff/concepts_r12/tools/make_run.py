#!/usr/bin/env python3
"""concepts r12 lookdev set: write the run config, the shot track and the bug cast configs for the playthru runner
(bakeoff/concepts_r12/godot). Battle window 110.45-119.0 (db1 takes: the band = act3_cast/cast_db1, bugs = cast_db1_bugs anims).

Each bug is TWO characters on the same anims: "<proxy>_drawer" (drawer model: dust + stuck fault) shown until it locks onto the
beat, "<proxy>" (befriended model) from then on (LOCK ends, db_bugs_bhv.gd). Models: bakeoff/common/bugs/stationery/<name>.glb and
<name>_drawer.glb when they exist, else the RIG proxies (so the set runs before the stationery models land).
  .venv/bin/python bakeoff/concepts_r12/tools/make_run.py [--tag r12] [--from 110.15] [--to 119.0]
"""
import json, math, os, sys
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE); VS = os.path.normpath(f'{ROOT}/../..')
GD = f'{ROOT}/godot'; CAST = f'{ROOT}/cast'; SRC = f'{VS}/bakeoff/act3_cast/cast_db1_bugs'; BAND = f'{VS}/bakeoff/act3_cast/cast_db1'
ST = f'{VS}/bakeoff/common/bugs/stationery'
NAME = {'ladybug': 'pin', 'beetle': 'clip', 'moth': 'nib', 'caterpillar': 'link', 'firefly': 'bulb'}
LOCK = {"firefly": [113.683, 114.7], "beetle": [113.9, 115.0], "moth": [114.2, 115.4], "ladybug": [114.5, 115.6], "caterpillar": [114.9, 116.3]}
C0 = np.array([31.7, 0.0, 11.0])
args = sys.argv[1:]
def arg(k, d): return args[args.index(k) + 1] if k in args else d
T0, T1 = float(arg('--from', 110.15)), float(arg('--to', 119.0))


def model_for(proxy, drawer):
    if proxy[:3] == 'cat' and proxy[3:].isdigit():
        for nm in (['link_seg_drawer.glb'] if drawer else [f'link_seg_{proxy[3:]}.glb']) + ['link_seg.glb']:
            if os.path.exists(f'{ST}/{nm}'): return f'{ST}/{nm}'
        return f'{VS}/bakeoff/common/bugs/caterpillar_seg.glb'
    n = NAME[proxy]
    for nm in ([f'{n}_drawer.glb'] if drawer else []) + [f'{n}.glb']:
        if os.path.exists(f'{ST}/{nm}'): return f'{ST}/{nm}'
    return f'{VS}/bakeoff/common/bugs/{proxy}.glb'


def bug_configs():
    os.makedirs(CAST, exist_ok=True)
    ids = json.load(open(f'{SRC}/cast_list.json'))['ids']
    out = []
    for pid in ids:
        c = json.load(open(f'{SRC}/{pid}.json'))
        lock_end = LOCK['caterpillar' if pid[:3] == 'cat' else pid][1]
        for drawer in (True, False):
            d = json.loads(json.dumps(c))
            d['id'] = pid + ('_drawer' if drawer else '')
            d['model'] = model_for(pid, drawer)
            d['timemap'] = f'{SRC}/{c["timemap"]}'
            for s in d['clips']['segments']: s['song'] = os.path.normpath(f'{SRC}/{s["song"]}')
            d['hidden'] = [[lock_end, 1e9]] if drawer else [[-1e9, lock_end]]
            d['_doc'] = f'concepts r12 set: {pid} ({"drawer" if drawer else "befriended"}) on the db1 anims; model {os.path.relpath(d["model"], VS)}'
            p = f'{CAST}/{d["id"]}.json'; json.dump(d, open(p, 'w'), indent=1); out.append(p)
    return out


def look_at(pos, tgt):
    f = np.array(tgt, float) - np.array(pos, float); f /= np.linalg.norm(f)
    z = -f; x = np.cross([0, 1, 0], z); x /= np.linalg.norm(x); y = np.cross(z, x)
    m = np.array([x, y, z]).T   # basis columns
    tr = m[0, 0] + m[1, 1] + m[2, 2]
    if tr > 0:
        s = math.sqrt(tr + 1.0) * 2; w = 0.25 * s; qx = (m[2, 1] - m[1, 2]) / s; qy = (m[0, 2] - m[2, 0]) / s; qz = (m[1, 0] - m[0, 1]) / s
    elif m[0, 0] > m[1, 1] and m[0, 0] > m[2, 2]:
        s = math.sqrt(1.0 + m[0, 0] - m[1, 1] - m[2, 2]) * 2; w = (m[2, 1] - m[1, 2]) / s; qx = 0.25 * s; qy = (m[0, 1] + m[1, 0]) / s; qz = (m[0, 2] + m[2, 0]) / s
    elif m[1, 1] > m[2, 2]:
        s = math.sqrt(1.0 + m[1, 1] - m[0, 0] - m[2, 2]) * 2; w = (m[0, 2] - m[2, 0]) / s; qx = (m[0, 1] + m[1, 0]) / s; qy = 0.25 * s; qz = (m[1, 2] + m[2, 1]) / s
    else:
        s = math.sqrt(1.0 + m[2, 2] - m[0, 0] - m[1, 1]) * 2; w = (m[1, 0] - m[0, 1]) / s; qx = (m[0, 2] + m[2, 0]) / s; qy = (m[1, 2] + m[2, 1]) / s; qz = 0.25 * s
    return [qx, qy, qz, w]


# shot list: (start, end, pos0, pos1, tgt0, tgt1, fov). Cuts on the bar lines (db_bugs_bhv BAR).
def P(dx, dy, dz): return list(C0 + [dx, dy, dz])
SHOTS = [
    ('wide', 110.15, 112.066, P(0, 9.5, 31), P(0, 8.0, 27), P(0, 1.5, -5), P(0, 1.2, -5), 46),          # the set: stage, cavea, lights, books at the edges
    ('bugs_round', 112.066, 113.683, P(-1.8, 0.75, 2.9), P(-1.4, 0.7, 2.6), P(-1.8, 0.4, 0), P(-1.5, 0.4, 0), 44),   # the five, drawer state, off the beat
    ('locking', 113.683, 115.303, P(-4.4, 0.8, 2.8), P(-3.2, 0.85, 3.2), P(-1.4, 0.4, 0), P(-1.0, 0.4, 0), 42),    # they lock in one by one (swap + burst)
    ('crowd', 115.303, 116.915, P(5.5, 3.8, 9.5), P(4.5, 3.6, 9.0), P(-2.0, 1.2, -6), P(-2.0, 1.2, -6), 50),      # the string lights lock with them
    ('unison', 116.915, 119.01, P(0.3, 1.1, 8.5), P(0.3, 1.6, 11.5), P(0, 1.0, -1), P(0, 1.2, -2), 52),           # all on the beat: the colour wave
]


def shots_doc():
    fps = 30.0; n = int(round((T1 - T0) * fps)) + 2
    ts, pos, quat, fov = [], [], [], []
    for i in range(n):
        t = T0 + i / fps
        s = next((s for s in SHOTS if s[1] - 1e-6 <= t < s[2]), SHOTS[-1] if t >= SHOTS[-1][1] else SHOTS[0])
        u = min(max((t - s[1]) / (s[2] - s[1]), 0.0), 1.0); u = u * u * (3 - 2 * u)
        p = np.array(s[3]) * (1 - u) + np.array(s[4]) * u; g = np.array(s[5]) * (1 - u) + np.array(s[6]) * u
        ts.append(round(t, 4)); pos.append([round(float(x), 4) for x in p]); quat.append([round(float(x), 6) for x in look_at(p, g)]); fov.append(s[7])
    return {"format": "playthru-shots-v1", "camera_fps": fps, "_doc": "concepts r12 set shots: " + ", ".join(f'{s[0]} {s[1]}-{s[2]}' for s in SHOTS),
            "cuts": [s[1] for s in SHOTS[1:]],
            "shots": dict({"main": {"mode": "track", "t": ts, "pos": pos, "quat_xyzw": quat, "fov_y_deg": fov, "near": 0.05, "far": 600}},
                          **{s[0]: {"mode": "track", "t": [0.0, 1000.0], "pos": [s[3], s[3]], "quat_xyzw": [look_at(s[3], s[5])] * 2, "fov_y_deg": [s[7], s[7]],
                                    "fps": 0.001, "near": 0.05, "far": 600} for s in SHOTS})}


def main():
    bugs = bug_configs()
    json.dump(shots_doc(), open(f'{GD}/shots.json', 'w'))
    TJ = json.load(open(f'{VS}/analysis/timing.json'))['beat_grid']['beats']
    beats = [round(b['t'] if isinstance(b, dict) else b, 4) for b in TJ]
    run = {"format": "playthru-run-v1", "_doc": "concepts r12 lookdev set: dance battle 110.45-119.0 (tools/make_run.py)",
           "clock": {"from": T0, "to": T1, "fps": 30, "preroll": 0.0, "beats": {"times": beats}},
           "characters": [f'{BAND}/{h}.json' for h in ('max', 'charlie', 'jade')] + bugs,
           "shots": "shots.json", "default_shot": "main", "set_scene": "res://set/stage_set.tscn", "ground_y": 0.0, "cuts": [s[1] for s in SHOTS[1:]]}
    json.dump(run, open(f'{GD}/run.json', 'w'), indent=1)
    used = sorted({json.load(open(b))['model'] for b in bugs})
    print('run ->', f'{GD}/run.json', '|', len(bugs), 'bug configs | models:', *[os.path.relpath(u, VS) for u in used])


if __name__ == '__main__':
    main()
