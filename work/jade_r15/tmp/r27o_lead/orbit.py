"""orbit.py GLB LOOK OUTDIR SPEC.json : renders eye-crop shots. SPEC = {"variants": {name: paintlash-params}, "shots": [[expr, pitch, yaw, weight], ...], "frame": "eye"|"face"}"""
import json, sys, subprocess
from pathlib import Path
glb, look, out, spec = sys.argv[1:5]
S = json.load(open(spec)); out = Path(out); out.mkdir(parents=True, exist_ok=True)
base = dict(r26=dict(side_mode=0.0, only_kind=-1.0))
fr = S.get('frame', 'eye')
shots = []
for vn, vp in S['variants'].items():
    for row in S['shots']:
        expr, p, y, w = row[:4]; gz = row[4] if len(row) > 4 else [0, 0]
        name = f'{vn}_{expr}_p{p:+03d}_y{y:+04d}' + (f'_g{gz[0]:+03d}{gz[1]:+03d}' if len(row) > 4 else '')
        if (out / (name + '.png')).exists(): continue
        P = dict(side_mode=0.0, side_yaw_deg=72.0, side_blend=2.5, swap_deg=10.35, swap_blend=2.5, q34_half_deg=29.65, k0_lo=0.30, k0_hi=0.50, only_kind=-1.0, fade_gain=1.0); P.update({k: v for k, v in vp.items() if not k.startswith('_')})
        sh = dict(name=name, yaw=y, pitch=p, gaze=gz, settle=3, look=dict({'paintlash': P}, **({'painteye': vp['_painteye']} if '_painteye' in vp else {})),
                  shapes={} if expr == 'neutral' else {'x_' + ('blink' if expr.startswith('blink') else expr): w})
        if fr == 'eye': sh.update(target=[0, 1.484, 0.079], ortho=0.058, res=[768, 288])
        else: sh.update(target=[0, 1.47, 0.06], ortho=0.17, res=[512, 512])
        shots.append(sh)
print('shots', len(shots), flush=True)
for i in range(0, len(shots), 60):
    b = shots[i:i + 60]
    (out / 'batch.json').write_text(json.dumps([dict(b[0], name='zz_settle')] + b))
    subprocess.run(['nice', '-n', '10', 'bash', 'godot/render.sh', glb, str(out / 'batch.json'), str(out), look], check=True)
    print('done', i + len(b), flush=True)
