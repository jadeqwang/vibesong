"""fret_hold: solve ONE static, anatomically plausible chord hand on a guitar neck, on the skinned mesh -> pose JSON.

usage: .venv/bin/python bakeoff/common/tools/fret_solve.py <character> [--chord A5] [--guitar strat] [--dump godot.pose.json]
                       [--out bakeoff/common/fret/pose_<character>.json] [--plot out.png]
Data (engine-neutral): fret/guitars.json (fret_geom.py), fret/chords.json, fret/hands.json (character glb + tip hints),
fret/cast.json (character -> guitar, chord). The arm reference (shoulder positions / elbow pole in the guitar frame over the shot)
comes from a bakeoff pose dump (--dump; Godot or engine) so the wrist is judged against the forearm the runtime IK will make.

Why the mesh: the auto-rigged finger chains are short and sit between the mesh fingers, with weights blended across neighbours,
so the solver skins the hand (LBS, bind-space verts + IBMs from the GLB) and puts the MESH fingertips on the strings.
Unknowns: hand rotation + wrist position in the guitar frame, per finger MCP flex/abduction + PIP + DIP, thumb 3+2+1.
Costs: pressing tips (soft-lowest point of each tip pad) on [string, just behind fret]; distal part steep onto the board;
no hand vertex inside the neck (palm >= 5 mm clear); non-pressing skin above the string sheet; thumb pad on the neck back
(or over the bass edge); idle fingers relaxed; DIP ~ 0.7 PIP; mesh edge stretch; wrist flex/deviation in a relaxed band
against the forearm from 2-bone IK (shoulder samples, elbow pole); reach margin; forearm clear of the neck.
Output: hand {q (Hand bone rotation in the guitar frame, xyzw), p (wrist = Hand bone origin)}, bones {finger bone: local
rotation xyzw (= Godot set_bone_pose_rotation / three bone.quaternion)}, elbow_pole, targets, qa, sample points for runtime QA.
"""
import sys, os, json, argparse, time
import numpy as np
from scipy.optimize import least_squares
sys.path.insert(0, os.path.dirname(__file__))
from fretlib import SkinHand, FINGERS, quat_to_mat, mat_to_quat, axis_angle, rotvec, frets_x, board_half_w, neck_sdf

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', '..'))
FD = os.path.join(ROOT, 'bakeoff/common/fret')
D2R = np.pi / 180


def arm_ref(dump, hero, side='Left', t0=82.3):
    d = json.load(open(dump))
    c = d['characters'][hero]; J = c['joints']; t = np.array(c['t'])
    pr = [p for p in d['props'].values() if p['owner'] == hero][0]
    nm = pr['points']['names']; PP = np.array(pr['points']['pos'], dtype=float)
    o = PP[:, nm.index('g_origin')]; X = (PP[:, nm.index('g_xtip')] - o) / 0.1; Y = (PP[:, nm.index('g_ytip')] - o) / 0.1; Z = (PP[:, nm.index('g_ztip')] - o) / 0.1
    pos = np.array([[p if p[0] is not None else [np.nan] * 3 for p in row] for row in c['pos']], dtype=float)
    def loc(b):
        P = pos[:, J.index(b)] - o
        return np.stack([np.einsum('ij,ij->i', P, X), np.einsum('ij,ij->i', P, Y), np.einsum('ij,ij->i', P, Z)], 1)
    m = (t >= t0) & np.isfinite(pos[:, 0, 0])
    S = loc(side + 'Arm')[m]; E = loc(side + 'ForeArm')[m]
    return {'S': S[::6], 'S_mean': S.mean(0), 'E_mean': E.mean(0), 'src': os.path.relpath(dump, ROOT), 't0': t0}


def sp(v, tau):
    """smooth hinge max(0, v) (softplus, width tau): keeps the least-squares Jacobian honest"""
    v = np.asarray(v, float) / tau
    return tau * np.where(v > 30, v, np.log1p(np.exp(np.minimum(v, 30))))


def two_bone(S, W, pole, l1, l2, swivel=0.0):
    """elbow of a 2-bone chain S->W in the plane of `pole`, rotated by `swivel` (rad) about the S->W axis"""
    dv = W - S; dl = np.linalg.norm(dv); dlc = np.clip(dl, abs(l1 - l2) + 0.01, (l1 + l2) * 0.995); u = dv / dl
    ca = (l1 * l1 + dlc * dlc - l2 * l2) / (2 * l1 * dlc)
    pv = pole - S; pv = pv - u * (pv @ u); pv /= np.linalg.norm(pv)
    if swivel: pv = np.cos(swivel) * pv + np.sin(swivel) * np.cross(u, pv)
    return S + u * (ca * l1) + pv * np.sqrt(max(l1 * l1 - (ca * l1) ** 2, 0.0))


class Solver:
    def __init__(self, H: SkinHand, G, chord, ref, opts=None):
        self.H = H; self.G = G; self.ch = chord; self.ref = ref; self.o = opts or {}
        side = H.side; self.side = side
        self.fing_b = {f: [side + 'Hand' + f + str(k) for k in (1, 2, 3)] for f in FINGERS + ['Thumb']}
        self.order = H.chain                     # parents before children
        Rb = {b: H.bind[b][:3, :3] for b in H.chain}
        # joint axes in the PARENT's local frame (hero.gd convention: delta rotation pre-multiplies the rest rotation)
        kw, n, d = H.kw, H.n, H.d
        td = H.bind[side + 'HandThumb3'][:3, 3] - H.bind[side + 'HandThumb1'][:3, 3]; td /= np.linalg.norm(td)
        kt = np.cross(td, n); kt /= np.linalg.norm(kt)
        self.ax = {}
        for f in FINGERS:
            b1, b2, b3 = self.fing_b[f]
            self.ax[b1] = [Rb[H.parent[b1]].T @ kw, Rb[H.parent[b1]].T @ n]
            self.ax[b2] = [Rb[b1].T @ kw]; self.ax[b3] = [Rb[b2].T @ kw]
        t1, t2, t3 = self.fing_b['Thumb']
        self.ax[t1] = [Rb[H.parent[t1]].T @ kt, Rb[H.parent[t1]].T @ d, Rb[H.parent[t1]].T @ n]
        self.ax[t2] = [Rb[t1].T @ kt, Rb[t1].T @ n]; self.ax[t3] = [Rb[t2].T @ kt]
        self.rest_R = {b: quat_to_mat(H.rest_q[b]) for b in H.chain}
        # ---- targets
        self.press = {}; self.press_win = {}
        for f, (s, fr) in chord['fingers'].items():
            xf = frets_x(G, fr); xp = frets_x(G, fr - 1)
            x = xf + min(0.3 * (xp - xf), 0.008)              # just behind the fret wire (nut side)
            st = G['strings'][str(s)]
            self.press[f] = np.array([x, st['y'], st['z_top'] - 0.0004])
            self.press_win[f] = (xf + 0.002, xf + 0.7 * (xp - xf))
        xs = [p[0] for p in self.press.values()]; self.x_mid = float(np.mean(xs))
        self.z_str = max(s['z_top'] for s in G['strings'].values())
        self.G_str = json.loads(json.dumps(G)); self.G_str['board']['z_top'] = self.z_str + 0.0015
        # ---- skin regions (rest)
        V = H.V; self.tipreg = {}; self.midreg = {}
        for f, k in H.tips.items():
            dist = np.linalg.norm(V - V[k], axis=1)
            self.tipreg[f] = np.where(dist < 0.009)[0]
            self.midreg[f] = np.where((dist > 0.016) & (dist < 0.026))[0]
        self.press_idx = np.unique(np.concatenate([self.tipreg[f] for f in self.press])) if self.press else np.zeros(0, int)
        self.hand_bone_k = H.chain.index(side + 'Hand')
        self.palm = np.where(H.dom == self.hand_bone_k)[0]
        rng = np.random.default_rng(3)
        allv = np.arange(len(V)); self.sub = np.union1d(rng.choice(allv, min(900, len(V)), replace=False), self.press_idx)
        # string-sheet clearance only for skin that should not touch strings: idle fingers, palm, thumb (pressing fingers may lie
        # on neighbouring strings, as real fretting fingers do; they still must not enter the neck)
        fing = {f: np.where(np.isin(self.H.dom, [self.H.chain.index(b) for b in self.fing_b[f]]))[0] for f in FINGERS}
        self.press_fing = np.unique(np.concatenate([fing[f] for f in self.press] + [self.tipreg[f] for f in self.press] + [np.zeros(0, int)]))
        self.not_press = np.setdiff1d(self.sub, self.press_fing)
        self.Esub = rng.choice(len(H.E), min(3000, len(H.E)), replace=False)
        # finger cores for finger-finger clearance: 3 centroids along each finger (rest), radius = median skin distance
        self.cores = {}
        for f, k in H.tips.items():
            if f == 'Thumb': continue
            dist = np.linalg.norm(V - V[k], axis=1); ids = []
            for r0 in (0.008, 0.020, 0.032):
                ids.append(np.where(np.abs(dist - r0) < 0.004)[0])
            self.cores[f] = ids
        self.nparam = 6 + 16 + 6 + 1
        self.swivel = 0.0
        self.kp = 1.0                    # penalty continuation weight (solve() ramps it up)
        self.relaxed = np.array([22.0, 0.0, 38.0, 24.0])

    # ---------------------------------------------------------------- forward
    def unpack(self, x):
        R = rotvec(x[0:3]) @ self.R0; p = x[3:6]
        ang = {}
        for i, f in enumerate(FINGERS):
            a = x[6 + 4 * i:10 + 4 * i]; b1, b2, b3 = self.fing_b[f]
            ang[b1] = [a[0], a[1]]; ang[b2] = [a[2]]; ang[b3] = [a[3]]
        t = x[22:28]; t1, t2, t3 = self.fing_b['Thumb']
        ang[t1] = list(t[0:3]); ang[t2] = list(t[3:5]); ang[t3] = [t[5]]
        return R, p, ang

    def local_R(self, b, ang):
        D = np.eye(3)
        for axv, a in zip(self.ax[b], ang[b]):
            D = D @ axis_angle(axv, a * D2R)
        return D @ self.rest_R[b]

    def fk(self, x):
        R, p, ang = self.unpack(x); H = self.H
        Gl = {}
        hb = self.side + 'Hand'
        Gl[hb] = np.eye(4); Gl[hb][:3, :3] = R; Gl[hb][:3, 3] = p
        for b in self.order[1:]:
            L = np.eye(4); L[:3, :3] = self.local_R(b, ang); L[:3, 3] = H.rest_t[b]
            Gl[b] = Gl[H.parent[b]] @ L
        return Gl, ang

    def skin(self, Gl, idx=None):
        H = self.H; V = H.V if idx is None else H.V[idx]; W = H.W if idx is None else H.W[idx]
        out = np.zeros((len(V), 3))
        for k, b in enumerate(H.chain):
            w = W[:, k]; m = w > 0
            if not m.any(): continue
            M = Gl[b] @ H.ibm[b]
            out[m] += w[m, None] * (V[m] @ M[:3, :3].T + M[:3, 3])
        return out

    @staticmethod
    def softlow(P, axis_v, tau=0.0015):
        s = P @ axis_v; w = np.exp(-(s - s.min()) / tau); w /= w.sum()
        return w @ P

    def palm_frame(self, R):
        Rb = self.H.bind[self.side + 'Hand'][:3, :3]
        M = R @ Rb.T
        return M @ self.H.d, M @ self.H.n, M @ self.H.a

    def wrist_angles(self, R, p, S=None, swivel=None):
        S = self.ref['S_mean'] if S is None else S
        sw = self.swivel if swivel is None else swivel
        E = two_bone(S, p, self.ref['pole'], self.H.l_upper, self.H.l_fore, sw)
        f = (p - E) / np.linalg.norm(p - E)
        d, n, a = self.palm_frame(R)
        flex = -np.degrees(np.arctan2(f @ n, f @ d))     # + = palmar flexion (hand bent toward the palm side)
        dev = np.degrees(np.arctan2(f @ a, f @ d))
        return flex, dev, E

    # ---------------------------------------------------------------- residuals
    def residuals(self, x, detail=False):
        G = self.G; Gl, ang = self.fk(x); R, p = Gl[self.side + 'Hand'][:3, :3], Gl[self.side + 'Hand'][:3, 3]
        P = self.skin(Gl)
        res = []; info = {}; blk = []
        Zd = np.array([0.0, 0.0, 1.0])
        # 1. pressing fingertips
        for f, tgt in self.press.items():
            c = self.softlow(P[self.tipreg[f]], Zd)
            e = (c - tgt) / 0.001
            # along the neck: anywhere in the back part of the fret (wire-2 mm .. wire-0.7 spacing), mild pull to the preferred spot
            lo, hi = self.press_win[f]
            res += [e[0] * 0.25, (sp(c[0] - hi, 0.0005) + sp(lo - c[0], 0.0005)) / 0.001 * 2.0, e[1] * 1.5, e[2] * 2.0]
            # distal part steep onto the board: tip below its middle region
            mid = P[self.midreg[f]].mean(0); dv = c - mid; dv /= np.linalg.norm(dv)
            res.append(sp(self.o.get('steep', 0.3) - (-dv[2]), 0.03) * 20)
            info[f] = {'tip': c, 'err_mm': float(np.linalg.norm(c - tgt) * 1000), 'steep': float(-dv[2])}
        blk.append(('tips', len(res)))
        # 2. neck penetration + string sheet
        sdf = neck_sdf(G, P[self.sub])
        marg = np.full(len(self.sub), 0.0006)
        marg[np.isin(self.sub, self.palm)] = 0.005
        marg[np.isin(self.sub, self.press_idx)] = -0.0002
        res += list(sp(marg - sdf, 0.0004) / 0.001 * 1.5 * self.kp)
        # string sheet: the neck solid with its top raised to just over the strings (continuous: an sdf, no masks)
        res += list(sp(0.0005 - neck_sdf(self.G_str, P[self.not_press]), 0.0004) / 0.001 * self.kp)
        info['min_sdf_mm'] = float(sdf.min() * 1000); info['palm_sdf_mm'] = float(neck_sdf(G, P[self.palm]).min() * 1000)
        blk.append(('neck', len(res)))
        # 3. thumb
        th = P[self.tipreg['Thumb']]; hw_m = float(board_half_w(G, np.array([self.x_mid]))[0])
        zb = G['neck']['z_back']; zt = G['board']['z_top']
        if self.ch.get('thumb', 'behind') == 'behind':
            c = self.softlow(th, -Zd)          # highest point (toward the neck back)
            tgt = np.array([self.x_mid - 0.004, 0.35 * hw_m, zb - 0.0005])
            res += list((c - tgt) / 0.001 * np.array([0.25, 0.3, 1.0]))
        else:
            c = self.softlow(th, np.array([0.0, -1.0, 0.0]))     # innermost point toward the bass edge
            tgt = np.array([self.x_mid - 0.008, hw_m + 0.0015, 0.5 * (zb + zt) + 0.006])
            res += list((c - tgt) / 0.001 * np.array([0.25, 1.0, 0.5]))
        info['thumb'] = c; info['thumb_err_mm'] = float(np.linalg.norm(c - tgt) * 1000)
        blk.append(('thumb', len(res)))
        # 4. joint regularisation: idle fingers relaxed, DIP ~ 0.7 PIP, everything mildly toward natural
        for i, f in enumerate(FINGERS):
            a = x[6 + 4 * i:10 + 4 * i]
            w = 0.06 if f not in self.press else 0.015
            res += list((a - self.relaxed) * w)
            res.append((a[3] - 0.7 * a[2]) * 0.05)
            if f not in self.press:          # idle tips clear of the strings
                tip = P[self.tipreg[f]]
                res.append(sp(self.z_str + 0.005 - self.softlow(tip, np.array([0, 0, 1.0]))[2], 0.0005) / 0.001)
        res += list(x[22:28] * 0.01)
        # adjacent abduction similar (fused skin between fingers)
        ab = x[[7, 11, 15, 19]]; res += list(np.diff(ab) * 0.08)
        blk.append(('joints', len(res)))
        # 5. mesh stretch
        e = self.H.E[self.Esub]; L = np.linalg.norm(P[e[:, 0]] - P[e[:, 1]], axis=1)
        res += list(sp(np.abs(L / self.H.E_len[self.Esub] - 1.0) - self.o.get("stretch_free", 1.0), 0.05) * 5 * self.kp)   # joint-side compression is normal LBS; only tearing
        info['stretch_p95'] = float(np.percentile(np.abs(L / self.H.E_len[self.Esub] - 1.0), 95))
        blk.append(('stretch', len(res)))
        # 6. finger-finger clearance (cores)
        cores = {f: np.array([P[ids].mean(0) for ids in v]) for f, v in self.cores.items()}
        rads = self.o.get('core_r', 0.0075)
        for f1, f2 in zip(FINGERS[:-1], FINGERS[1:]):
            dmin = np.min(np.linalg.norm(cores[f1][:, None] - cores[f2][None], axis=2))
            res.append(sp(2 * rads - 0.002 - dmin, 0.0005) / 0.001 * self.kp)
        blk.append(('fingers', len(res)))
        # 7. wrist vs forearm (mean shoulder), reach over all shoulder samples, forearm clear of the neck
        flex, dev, E = self.wrist_angles(R, p, swivel=x[28])
        res.append(x[28] * 4.0)          # elbow swivel away from the reference elbow plane: mild cost (rad)
        fl0, fl1 = self.o.get('flex_band', (-10.0, 28.0))
        kw_ = self.o.get("wrist_w", 0.6); res.append(sp(flex - fl1, 2.0) * kw_); res.append(sp(fl0 - flex, 2.0) * kw_)
        res.append(sp(dev - 15.0, 2.0) * 0.4); res.append(sp(-15.0 - dev, 2.0) * 0.4)
        reach = np.linalg.norm(self.ref['S'] - p, axis=1).max()
        res.append(sp(reach - 0.965 * (self.H.l_upper + self.H.l_fore), 0.001) / 0.001)
        fa = np.linspace(0, 1, 7)[:, None] * (p - E) + E
        res += list(sp(0.035 - neck_sdf(G, fa), 0.001) / 0.001 * self.kp)
        info.update({'wrist_flex': float(flex), 'wrist_dev': float(dev), 'reach_frac': float(reach / (self.H.l_upper + self.H.l_fore)), 'elbow': E})
        blk.append(('wrist', len(res)))
        # 8. fretting-hand anatomy priors: knuckle line at/below the board face, close under the treble edge; pressing fingers arched
        if self.o.get('anat', 1.0) > 0:
            ka = self.o.get('anat', 1.0); zt = G['board']['z_top']; hwk = float(board_half_w(G, np.array([self.x_mid]))[0])
            for f in FINGERS:
                k = Gl[self.side + 'Hand' + f + '1'][:3, 3]
                res.append(sp(k[2] - zt, 0.002) / 0.001 * ka); res.append(sp(-hwk - 0.025 - k[1], 0.002) / 0.001 * ka)
            for i, f in enumerate(FINGERS):
                if f in self.press: res.append(sp(30.0 - x[6 + 4 * i + 2], 3.0) * 0.3 * ka)
            # knuckle line centred under the fretted frets (fingers roughly square to the neck, not reaching diagonally)
            kx = np.mean([Gl[self.side + 'Hand' + f + '1'][:3, 3][0] for f in FINGERS])
            res.append(sp(abs(kx - (self.x_mid - 0.008)) - 0.012, 0.002) / 0.001 * self.o.get('anat_x', 0.0))   # off by default: Charlie's fanned mesh fingers need the diagonal
        blk.append(('anat', len(res)))
        r = np.array(res)
        e0 = 0; info['blocks'] = {}
        for nm_, e1 in blk: info['blocks'][nm_] = round(float(0.5 * (r[e0:e1] ** 2).sum()), 1); e0 = e1
        return (r, info, P, Gl, ang) if detail else r

    # ---------------------------------------------------------------- init + solve
    def init_frame(self, tilt_deg, roll_deg):
        H = self.H
        a1 = np.array([1.0, 0.0, 0.0])
        t = tilt_deg * D2R
        d1 = np.array([0.0, np.sin(t), np.cos(t)])          # fingers out of the board face, tilted toward the bass side
        d1 = axis_angle(a1, 0.0) @ d1
        d1 = axis_angle(np.array([0, 0, 1.0]), roll_deg * D2R) @ d1
        a1 = a1 - d1 * (a1 @ d1); a1 /= np.linalg.norm(a1)
        n1 = np.cross(d1, a1)                                # (d, a, n) right-handed as in the bind frame
        Mb = np.stack([H.d, H.a, H.n], 1); Mp = np.stack([d1, a1, n1], 1)
        Rdelta = Mp @ Mb.T
        return Rdelta @ H.bind[self.side + 'Hand'][:3, :3], d1, n1

    SC = np.r_[[0.3] * 3, [0.02] * 3, [20.0] * 22, [0.3]]

    def _ls(self, x0, lb, ub, nfev):
        sc = self.SC
        sol = least_squares(lambda z: self.residuals(z * sc), np.clip(x0 / sc, lb / sc + 1e-9, ub / sc - 1e-9), bounds=(lb / sc, ub / sc),
                            max_nfev=nfev, diff_step=1e-4)
        return sol.x * sc, float(sol.cost)

    def solve(self, inits=None, verbose=True, ramp=(0.03, 0.2, 1.0)):
        """continuation: the stiff contact/penetration hinges are ramped in (kp) so the hand frame finds its basin first"""
        G = self.G; best = None
        hw = float(board_half_w(G, np.array([self.x_mid]))[0]); zt = G['board']['z_top']
        inits = inits or [(t, r, dy, dz, sw) for t in (25.0, 45.0, 65.0) for r in (-20.0, 0.0) for dy in (-0.015, 0.0) for dz in (0.0,) for sw in (-0.6, 0.0)]
        lb = np.r_[[-np.pi] * 3, [-1, -1, -1], [-10, -25, 0, 0] * 4, [-40, -50, -40, -15, -15, -15], [-1.2]]
        ub = np.r_[[np.pi] * 3, [1, 1, 1], [90, 25, 105, 80] * 4, [50, 50, 40, 55, 15, 60], [1.2]]
        self.lb, self.ub = lb, ub
        for (tilt, roll, dy, dz, sw0) in inits:
            self.R0, d1, n1 = self.init_frame(tilt, roll)
            knu = np.array([self.x_mid - 0.01, -hw - 0.012 + dy, zt - 0.004 + dz])
            p0 = knu - 0.072 * d1
            x = np.r_[0, 0, 0, p0, [35, 0, 50, 35] * 4, [10, 0, 0, 10, 0, 10], [sw0]]
            t0 = time.time()
            for kp in ramp[:-1]:
                self.kp = kp; x, cost = self._ls(x, lb, ub, 250)
            self.kp = ramp[-1]; cost = 0.5 * float((self.residuals(x) ** 2).sum())
            if verbose: print(f'  init tilt {tilt:5.1f} roll {roll:5.1f} dy {dy:+.3f} dz {dz:+.3f} sw {sw0:+.1f}: cost@kp1 {cost:10.2f} ({time.time() - t0:.1f}s)', flush=True)
            if best is None or cost < best[0]: best = (cost, x.copy(), self.R0.copy())
        self.R0 = best[2]; x = best[1]
        for kp in ramp[1:]:
            self.kp = kp; x, cost = self._ls(x, lb, ub, 1200)
        # re-centre the hand rotation on the solution (rotvec near 0) and polish
        self.R0 = rotvec(x[0:3]) @ self.R0; x[0:3] = 0
        x, cost = self._ls(x, lb, ub, 1500)
        self.x = x; self.cost = cost; self.swivel = float(x[28])
        return self.x


def sample_points(S: Solver, P):
    """runtime QA sample points: tip pads (all fingers + thumb), palm, finger mids. Each = {label, bones, offsets (bone-local
    bind offset = IBM_b @ v), weights}; posed point = sum_w w * (bone_global_pose * offset)."""
    H = S.H; rng = np.random.default_rng(11); pts = []
    def add(label, ids, n):
        ids = ids if len(ids) <= n else rng.choice(ids, n, replace=False)
        for v in ids:
            bones, offs, ws = [], [], []
            for k, b in enumerate(H.chain):
                w = H.W[v, k]
                if w <= 1e-4: continue
                o = H.ibm[b] @ np.r_[H.V[v], 1.0]
                bones.append(b); offs.append([round(float(c), 6) for c in o[:3]]); ws.append(round(float(w), 5))
            pts.append({'label': label, 'bones': bones, 'off': offs, 'w': ws})
    for f in FINGERS + ['Thumb']:
        add('tip_' + f, S.tipreg[f], 14)
        add('mid_' + f, S.midreg[f], 8)
    add('palm', S.palm, 40)
    rest = np.setdiff1d(np.arange(len(H.V)), np.concatenate([S.palm] + list(S.tipreg.values()) + list(S.midreg.values())))
    add('skin', rest, 60)
    return pts


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('character'); ap.add_argument('--chord'); ap.add_argument('--guitar'); ap.add_argument('--dump', default='bakeoff/godot/out/v6/godot.pose.json')
    ap.add_argument('--hero'); ap.add_argument('--out'); ap.add_argument('--plot'); ap.add_argument('--quick', action='store_true')
    a = ap.parse_args()
    os.chdir(ROOT)
    cast = json.load(open(os.path.join(FD, 'cast.json')))
    hands = json.load(open(os.path.join(FD, 'hands.json')))
    cc = cast[a.character]
    chord_name = a.chord or cc['chord']; gname = a.guitar or cc['guitar']
    G = json.load(open(os.path.join(FD, 'guitars.json')))[gname]
    chord = json.load(open(os.path.join(FD, 'chords.json')))[chord_name]
    hc = hands[a.character]
    H = SkinHand(hc['glb'], side=cc.get('hand', 'Left'), tip_hints=hc.get('tip_hints'))
    ref = arm_ref(a.dump, a.hero or a.character, side=H.side)
    ref['pole'] = ref['E_mean'] + np.array(cc.get('elbow_pole_offset', [0.0, -0.03, 0.0]))
    print(f'[fret_solve] {a.character}: {chord_name} on {gname}; tips {H.tips}; S_mean {ref["S_mean"].round(3)} pole {ref["pole"].round(3)}')
    S = Solver(H, G, chord, ref, cc.get('solve', {}))
    inits = [(40.0, -10.0, -0.01, 0.0, -0.3)] if a.quick else None
    x = S.solve(inits)
    r, info, P, Gl, ang = S.residuals(x, detail=True)
    hb = H.side + 'Hand'
    # per-frame wrist range over the shoulder samples
    fl = [S.wrist_angles(Gl[hb][:3, :3], Gl[hb][:3, 3], s)[:2] for s in ref['S']]
    fl = np.array(fl)
    qa = {'cost': S.cost, 'tips': {f: {'err_mm': round(v['err_mm'], 2), 'steep': round(v['steep'], 2)} for f, v in info.items() if f in FINGERS},
          'min_sdf_mm': round(info['min_sdf_mm'], 2), 'palm_sdf_mm': round(info['palm_sdf_mm'], 2), 'thumb_err_mm': round(info['thumb_err_mm'], 2),
          'stretch_p95': round(info['stretch_p95'], 3), 'wrist_flex': round(info['wrist_flex'], 1), 'wrist_dev': round(info['wrist_dev'], 1),
          'wrist_flex_range': [round(float(fl[:, 0].min()), 1), round(float(fl[:, 0].max()), 1)], 'reach_frac_max': round(info['reach_frac'], 3), 'blocks': info['blocks']}
    print('[fret_solve] qa', json.dumps(qa))
    bones = {}
    for b in H.chain[1:]:
        bones[b] = [round(float(c), 6) for c in mat_to_quat(S.local_R(b, ang))]
    R = Gl[hb][:3, :3]; p = Gl[hb][:3, 3]
    doc = {'_doc': 'fret_hold static chord hand (bakeoff/common/tools/fret_solve.py). Guitar frame = prop local (+X headstock, +Y bass, +Z top). '
                   'Apply: Hand bone global rotation = guitar_rotation * hand.q, wrist target = guitar * hand.p (arm 2-bone IK, pole = guitar * elbow_pole), '
                   'finger bones local rotation = bones[name]. sample_pts: QA points (posed = sum w * bone_global_pose * off).',
           'character': a.character, 'side': H.side, 'guitar': gname, 'chord': chord_name, 'chord_def': chord,
           'hand': {'q': [round(float(c), 6) for c in mat_to_quat(R)], 'p': [round(float(c), 5) for c in p]},
           'bones': bones, 'elbow_pole': [round(float(c), 4) for c in info['elbow']], 'elbow_swivel_deg': round(float(np.degrees(S.swivel)), 1),
           'targets': {f: [round(float(c), 5) for c in t] for f, t in S.press.items()}, 'thumb_style': chord.get('thumb', 'behind'),
           'cam_x': round(S.x_mid, 4), 'arm_ref': {'src': ref['src'], 'S_mean': [round(float(c), 4) for c in ref['S_mean']]},
           'angles_deg': {b: [round(float(v), 2) for v in ang[b]] for b in ang}, 'qa': qa,
           'sample_pts': sample_points(S, P), 'solved': time.strftime('%Y-%m-%d %H:%M')}
    out = a.out or os.path.join(FD, f'pose_{a.character}_{gname}_{chord_name}.json')
    json.dump(doc, open(out, 'w'), indent=None, separators=(',', ':'))
    print('[fret_solve] wrote', out)
    if a.plot: plot(S, P, info, a.plot, f'{a.character} {chord_name} on {gname}')


def plot(S, P, info, path, title):
    import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
    from mpl_toolkits.mplot3d.art3d import Poly3DCollection
    G = S.G; H = S.H
    fig = plt.figure(figsize=(18, 10))
    x0 = S.x_mid - 0.09; x1 = S.x_mid + 0.09
    def neck_boxes():
        hw0 = board_half_w(G, np.array([x0]))[0]; hw1 = board_half_w(G, np.array([x1]))[0]
        zb, zt = G['neck']['z_back'], G['board']['z_top']
        V = np.array([[x0, -hw0, zb], [x1, -hw1, zb], [x1, hw1, zb], [x0, hw0, zb], [x0, -hw0, zt], [x1, -hw1, zt], [x1, hw1, zt], [x0, hw0, zt]])
        F = [[0, 1, 2, 3], [4, 5, 6, 7], [0, 1, 5, 4], [2, 3, 7, 6], [1, 2, 6, 5], [0, 3, 7, 4]]
        return [V[f] for f in F]
    tri = P[H.T]; nn = np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0]); nn /= np.linalg.norm(nn, axis=1, keepdims=True) + 1e-12
    views = [(90, -90, 'face (looking at the board)'), (0, -90, 'along -Y (from the treble edge)'), (0, 180, 'down the neck from the headstock'), (-90, -90, 'from behind the neck'), (35, -60, '3/4'), (15, 0, 'from the body')]
    for i, (el, az, tt) in enumerate(views):
        ax = fig.add_subplot(2, 3, i + 1, projection='3d')
        Lv = np.array([np.cos(np.radians(el)) * np.cos(np.radians(az)), np.cos(np.radians(el)) * np.sin(np.radians(az)), np.sin(np.radians(el))])
        sh = np.clip(np.abs(nn @ Lv), 0.2, 1)[:, None] * np.array([[0.95, 0.78, 0.62]])
        ax.add_collection3d(Poly3DCollection(neck_boxes(), facecolors=(0.35, 0.22, 0.15, 0.35), edgecolor='k', linewidths=0.3))
        ax.add_collection3d(Poly3DCollection(tri, facecolors=sh, edgecolor='none'))
        for s, st in G['strings'].items():
            ax.plot([x0, x1], [st['y']] * 2, [st['z_top']] * 2, c='0.6', lw=0.8)
        for k in range(0, 20):
            xf = frets_x(G, k)
            if x0 < xf < x1:
                hw = board_half_w(G, np.array([xf]))[0]; ax.plot([xf, xf], [-hw, hw], [G['board']['z_top']] * 2, c='y', lw=1.5)
        for f, t in S.press.items():
            ax.scatter(*t, c='r', s=30); ax.scatter(*info[f]['tip'], c='b', s=20)
        c = np.r_[S.x_mid, 0.0, 0.0]; s = 0.085
        ax.set_xlim(c[0] - s, c[0] + s); ax.set_ylim(c[1] - s, c[1] + s); ax.set_zlim(c[2] - s, c[2] + s); ax.set_box_aspect((1, 1, 1))
        ax.view_init(el, az); ax.set_title(tt, fontsize=9); ax.set_axis_off()
    fig.suptitle(title + '  (red = string/fret targets, blue = solved tip contacts, yellow = frets)')
    plt.tight_layout(); plt.savefig(path, dpi=60)


if __name__ == '__main__':
    main()
