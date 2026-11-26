# summarize sep.json: per camera, per pair: min gap (screen, in world units at the nearer hero's depth = gap_px / ppu), torso-to-torso; pelvis xz distance
import json, sys, math
for fn in sys.argv[1:]:
    D = json.load(open(fn)); print('==', fn)
    pairs = [('jade', 'charlie'), ('charlie', 'max'), ('jade', 'max')]
    for cam in ['show', 'trio']:
        for win in [(81.4, 86.45), (83.9, 84.45)]:
            res = []
            for a, b in pairs:
                best = (1e9, None, None)
                for s in D['samples']:
                    if not (win[0] <= s['t'] <= win[1]): continue
                    if a not in s['h'] or b not in s['h']: continue
                    A, B = s['h'][a][cam], s['h'][b][cam]
                    if None in (A['lo'], A['hi'], B['lo'], B['hi'], A['tlo'], B['tlo']) or A['lo'] > 960 or A['hi'] < 0 or B['lo'] > 960 or B['hi'] < 0: continue
                    # body gap: joints interval (padded ~ half limb thickness 3 u each side)
                    ppu = max(A['ppu'], B['ppu'])
                    g = max(B['lo'] - A['hi'], A['lo'] - B['hi']) / ppu - 6
                    gt = max(B['tlo'] - A['thi'], A['tlo'] - B['thi']) / ppu - 6
                    if g < best[0]: best = (g, s['t'], gt)
                res.append(f"{a[0]}{b[0]} {best[0]:6.1f}u@{best[1]:.2f} (torso {best[2]:.1f})" if best[1] else f"{a[0]}{b[0]} n/a")
            print(f"  {cam:5s} {win}: " + ' | '.join(res))
    md = (1e9, 0)
    for s in D['samples']:
        if s['t'] < 82.4: continue
        for a, b in pairs:
            if a in s['h'] and b in s['h']:
                A, B = s['h'][a]['pel'], s['h'][b]['pel']; d = math.hypot(A[0] - B[0], A[2] - B[2])
                if d < md[0]: md = (d, s['t'], a + b)
    print('  pelvis xz min', md)
    # order on trio screen at a few times
    for t0 in [] if not any(s['h'] for s in D['samples']) else [82.5, 83.0, 83.5, 84.0, 84.2, 84.5, 85.0, 85.5, 86.0, 86.4]:
        s = min([s for s in D['samples'] if s['h']], key=lambda s: abs(s['t'] - t0))
        print('   ', t0, ' '.join(f"{n[0]}:{(v['trio']['lo']+v['trio']['hi'])/2:.0f}/{(v['show']['lo']+v['show']['hi'])/2:.0f}" for n, v in sorted(s['h'].items(), key=lambda kv: kv[1]['trio']['lo'])))
