"""fret_hold QA: fretting-hand checks per frame from a bakeoff-pose-v1 dump (Godot dumper.gd or the engine dumper), engine-neutral.

usage: .venv/bin/python bakeoff/qa/fret_qa.py <label>=<dump.json> [<label>=<dump.json> ...] [--out bakeoff/qa/out/fret_<tag>] [--from 81.6]
Needs, per guitarist: characters[h].extra.fret {labels, pos (world sample points of the fretting-hand skin: tip_<Finger>, mid_*,
palm, skin), chord, guitar, targets, thumb_style, side}; props guitar_<h> frame points g_origin/g_xtip/g_ytip/g_ztip; joints
<side>ForeArm + extra.hand <side>Hand/Index1/Middle1/Pinky1. Geometry: bakeoff/common/fret/guitars.json + chords.json.
Rows (per hero): tips on strings (soft-lowest point of each pressing finger's tip pad vs its string, behind its fret), neck
penetration (any hand sample inside the neck/board solid), palm gap, thumb behind/over the neck, wrist flex/deviation vs the
forearm, rigidity (hand points vs the guitar over the shot). Thresholds: tips p95 PASS <= 4 mm / WARN <= 10; penetration p95 PASS <= 1 mm
/ WARN <= 3; palm gap p5 PASS >= 3 mm / WARN >= 0; thumb placed PASS >= 95 % / WARN >= 80 %; wrist flex p95 PASS <= 30 (arm_posture
RELAX) / WARN <= 45 (STRAIN), |dev| p95 PASS <= 25 / WARN <= 35; rigid p95 PASS <= 1.5 mm / WARN <= 5.
"""
import sys, os, json, argparse
import numpy as np
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
sys.path.insert(0, os.path.join(ROOT, 'bakeoff/common/tools'))
from fretlib import frets_x, board_half_w, neck_sdf

FD = os.path.join(ROOT, 'bakeoff/common/fret')
FINGERS = ['Index', 'Middle', 'Ring', 'Pinky']


def grade(v, ok, warn, higher_better=False):
    if v is None or not np.isfinite(v): return 'n/a'
    if higher_better: return 'PASS' if v >= ok else ('WARN' if v >= warn else 'FAIL')
    return 'PASS' if v <= ok else ('WARN' if v <= warn else 'FAIL')


def softlow(P, ax, tau=0.0015):
    s = P @ ax; w = np.exp(-(s - s.min()) / tau); w /= w.sum(); return w @ P


def analyse(dump, t_from=81.6):
    d = json.load(open(dump)); out = {}
    GG = json.load(open(os.path.join(FD, 'guitars.json'))); CH = json.load(open(os.path.join(FD, 'chords.json'))); CAST = json.load(open(os.path.join(FD, 'cast.json')))
    for h, c in d['characters'].items():
        fr = c.get('extra', {}).get('fret')
        if not fr: continue
        cc = CAST.get(h, {}); chn = cc.get('chord', fr['chord'])          # score every run against the CURRENT cast chord
        G = GG[cc.get('guitar', fr['guitar'])]; chord = CH[chn]; side = fr.get('side', 'Left')
        pr = [p for p in d['props'].values() if p.get('owner') == h][0]
        nm = pr['points']['names']; PP = np.array(pr['points']['pos'], dtype=float)
        o = PP[:, nm.index('g_origin')]; X = (PP[:, nm.index('g_xtip')] - o) / 0.1; Y = (PP[:, nm.index('g_ytip')] - o) / 0.1; Z = (PP[:, nm.index('g_ztip')] - o) / 0.1
        t = np.array(c['t']); labels = np.array(fr['labels'])
        rows = [r for r in fr['pos']]
        ok = np.array([len(r) == len(labels) and r[0][0] is not None for r in rows]) & (t >= t_from)
        idx = np.where(ok)[0]
        W = np.array([rows[i] for i in idx], float)                      # (F, N, 3) world
        Pg = np.einsum('fnk,fk->fn', W - o[idx, None], X[idx])[..., None]
        Pg = np.concatenate([Pg, np.einsum('fnk,fk->fn', W - o[idx, None], Y[idx])[..., None], np.einsum('fnk,fk->fn', W - o[idx, None], Z[idx])[..., None]], 2)
        F = len(idx); res = {'frames': F, 'chord': chn, 'guitar': fr['guitar'], 'on': fr.get('on')}
        # tips
        tip_err = {}
        for f, (s, k) in chord['fingers'].items():
            sel = labels == 'tip_' + f
            xf = frets_x(G, k); xp = frets_x(G, k - 1); lo, hi = xf + 0.002, xf + 0.7 * (xp - xf)
            st = G['strings'][str(s)]; e = []
            for i in range(F):
                cpt = softlow(Pg[i][sel], np.array([0, 0, 1.0]))
                xv = max(0.0, cpt[0] - hi, lo - cpt[0])
                e.append(np.sqrt(xv ** 2 + (cpt[1] - st['y']) ** 2 + (cpt[2] - (st['z_top'] - 0.0004)) ** 2) * 1000)
            tip_err[f] = np.array(e)
        allt = np.max(np.stack(list(tip_err.values())), 0)
        res['tip_mm'] = {f: [round(float(np.median(v)), 1), round(float(np.percentile(v, 95)), 1)] for f, v in tip_err.items()}
        res['tip_worst_p95'] = round(float(np.percentile(allt, 95)), 1)
        # penetration (whole hand sample set), palm gap
        sdf = neck_sdf(G, Pg.reshape(-1, 3)).reshape(F, -1)
        pen = np.maximum(0.0, -sdf.min(1)) * 1000
        res['pen_mm'] = [round(float(np.median(pen)), 2), round(float(np.percentile(pen, 95)), 2), round(float(pen.max()), 2)]
        thumb_l = labels == 'tip_Thumb'
        res['thumb_pen_mm_p95'] = round(float(np.percentile(np.maximum(0, -sdf[:, thumb_l].min(1)) * 1000, 95)), 2)
        palm = labels == 'palm'
        pg = sdf[:, palm].min(1) * 1000; res['palm_gap_mm'] = [round(float(np.percentile(pg, 5)), 1), round(float(np.median(pg)), 1)]
        # thumb behind / over the neck: tip pad centre beside the neck back (z below the board, y within the neck +- 1.5 cm) or over the bass edge
        th = Pg[:, thumb_l].mean(1); hw = board_half_w(G, th[:, 0])
        behind = (th[:, 2] < G['board']['z_top'] - 0.004) & (th[:, 1] > -hw + 0.002) & (th[:, 1] < hw + 0.02) & (th[:, 2] > G['neck']['z_back'] - 0.03)
        res['thumb_placed_pct'] = round(float(behind.mean() * 100), 1)
        # rigidity in the guitar frame
        med = np.median(Pg, 0); dev = np.linalg.norm(Pg - med, axis=2).max(1) * 1000
        res['rigid_mm'] = [round(float(np.median(dev)), 2), round(float(np.percentile(dev, 95)), 2)]
        # wrist from joints
        J = c['joints']; hn = c['extra']['hand']['names']
        jp = np.array([[p if p[0] is not None else [np.nan] * 3 for p in row] for row in c['pos']], float)[idx]
        hp = np.array([[p if p[0] is not None else [np.nan] * 3 for p in row] for row in c['extra']['hand']['pos']], float)[idx]
        Wr = hp[:, hn.index(side + 'Hand')]; M1 = hp[:, hn.index(side + 'HandMiddle1')]; I1 = hp[:, hn.index(side + 'HandIndex1')]; P1 = hp[:, hn.index(side + 'HandPinky1')]
        E = jp[:, J.index(side + 'ForeArm')]
        dd = M1 - Wr; dd /= np.linalg.norm(dd, axis=1, keepdims=True); a = I1 - P1; a -= dd * np.sum(a * dd, 1, keepdims=True); a /= np.linalg.norm(a, axis=1, keepdims=True)
        n = np.cross(dd, a) if side == 'Left' else np.cross(a, dd)
        f_ = Wr - E; f_ /= np.linalg.norm(f_, axis=1, keepdims=True)
        flex = -np.degrees(np.arctan2(np.sum(f_ * n, 1), np.sum(f_ * dd, 1))); devw = np.degrees(np.arctan2(np.sum(f_ * a, 1), np.sum(f_ * dd, 1)))
        res['wrist_flex'] = [round(float(np.median(flex)), 1), round(float(np.percentile(flex, 95)), 1)]
        res['wrist_dev_abs_p95'] = round(float(np.percentile(np.abs(devw), 95)), 1)
        res['grades'] = {'tips': grade(res['tip_worst_p95'], 4, 10), 'pen': grade(res['pen_mm'][1], 1, 3), 'palm': grade(res['palm_gap_mm'][0], 3, 0, True),
                         'thumb': grade(res['thumb_placed_pct'], 95, 80, True), 'wrist_flex': grade(res['wrist_flex'][1], 30, 45),
                         'wrist_dev': grade(res['wrist_dev_abs_p95'], 25, 35), 'rigid': grade(res['rigid_mm'][1], 1.5, 5)}
        out[h] = res
    return out


def table(runs):
    L = ['| hero | run | chord | tips on strings p95 mm (median per finger) | neck pen. mm med/p95/max (thumb p95) | palm gap p5 mm | thumb behind/over % | wrist flex med/p95 deg (|dev| p95) | rigid p95 mm |',
         '|---|---|---|---|---|---|---|---|---|']
    heroes = sorted({h for r in runs.values() for h in r})
    for h in heroes:
        for lab, r in runs.items():
            if h not in r: continue
            x = r[h]; g = x['grades']
            tips = ', '.join(f'{f[0]} {v[0]}' for f, v in x['tip_mm'].items())
            L.append(f"| {h} | {lab} | {x['chord']} | **{x['tip_worst_p95']}** {g['tips']} ({tips}) | {x['pen_mm'][0]}/{x['pen_mm'][1]}/{x['pen_mm'][2]} {g['pen']} ({x['thumb_pen_mm_p95']}) | "
                     f"{x['palm_gap_mm'][0]} {g['palm']} | {x['thumb_placed_pct']} {g['thumb']} | {x['wrist_flex'][0]}/{x['wrist_flex'][1]} {g['wrist_flex']} ({x['wrist_dev_abs_p95']} {g['wrist_dev']}) | "
                     f"{x['rigid_mm'][1]} {g['rigid']} |")
    return '\n'.join(L)


if __name__ == '__main__':
    ap = argparse.ArgumentParser(); ap.add_argument('runs', nargs='+'); ap.add_argument('--out'); ap.add_argument('--from', dest='t_from', type=float, default=81.6)
    a = ap.parse_args()
    runs = {}
    for r in a.runs:
        lab, p = r.split('=', 1); runs[lab] = analyse(p, a.t_from)
    md = '# fret_hold QA (bakeoff/qa/fret_qa.py)\n\nTargets = the cast chord (bakeoff/common/fret/cast.json) for every run, so "before" shows how far the old hand is from that chord.\n\n' + table(runs) + '\n'
    print(md)
    if a.out:
        os.makedirs(os.path.dirname(a.out), exist_ok=True)
        open(a.out + '.md', 'w').write(md); json.dump(runs, open(a.out + '.json', 'w'), indent=1)
