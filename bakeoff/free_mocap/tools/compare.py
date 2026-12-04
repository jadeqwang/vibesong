# free_mocap: side-by-side motion comparison clip (540p): each panel = a take retargeted (playthru motion/retarget.py) onto a cast glb,
# rendered by tools/render_cmp.py (Blender 4.5 under the GPU lock), labelled, stacked horizontally.
#   .venv/bin/python bakeoff/free_mocap/tools/compare.py specs/cmp_<id>.json [--only k] [--no-render] [--stack-only]
# --no-render: retarget + write p<k>.json only (render later in one lock with tools/batch_render.sh); --stack-only: label + stack existing frames.
# SPEC: {"id", "fps": 30, "panels": [{"label", "char": "max"|"jade_down"|.., "take", "t": [a, b] TAKE seconds (t0-based),
#        "place": "clip"|"world", "props": [...render_cmp props...], "cam": {...}, "retarget_args": [..]}]}
import json, os, subprocess, sys
H = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); VS = os.path.normpath(f'{H}/../..')
PY = f'{VS}/.venv/bin/python'; PT = os.path.expanduser('~/Documents/playthru/motion'); BL = '/home/jade/opt/blender-4.5.17-linux-x64/blender'
S = json.load(open(sys.argv[1])); sid = S['id']; fps = S.get('fps', 30); only = sys.argv[sys.argv.index('--only') + 1] if '--only' in sys.argv else None
os.makedirs(f'{H}/render/{sid}', exist_ok=True); vids = []
for k, p in enumerate(S['panels']):
    take = p['take'] if os.path.isabs(p['take']) else os.path.normpath(f'{H}/{p["take"]}')
    T0 = json.load(open(take)).get('t0', 0.0); glb = f'{H}/anim/{sid}_{k}.glb'; fr = f'{H}/render/{sid}/p{k}'
    if (only is None or str(k) == only) and '--stack-only' not in sys.argv:
        c = [PY, f'{PT}/retarget.py', '--char', f'{VS}/bakeoff/common/characters/{p["char"]}.glb', '--take', take, '--out', glb, '--clip', f'{sid}_{k}', '--align', 'none']
        if p.get('place') == 'world': c += ['--place', 'world', '--world_ground', '0.0', '--ground', '0.0']
        r = subprocess.run(c + p.get('retarget_args', []), capture_output=True, text=True)
        if r.returncode: raise SystemExit(r.stdout[-1500:] + r.stderr[-2000:])
        rep = r.stdout.strip().splitlines()[-1]; print(k, rep[:260])
        pj = {'glb': glb, 'out': fr, 't': [p['t'][0] - T0, p['t'][1] - T0], 'fps': fps, 'res': p.get('res', [480, 540]), 'cam': p.get('cam', {}),
              'props': p.get('props', []), 'floor': p.get('floor', 'auto')}
        json.dump(pj, open(f'{H}/render/{sid}/p{k}.json', 'w'), indent=1)
        if '--no-render' not in sys.argv:
            subprocess.run(f'rm -f {fr}/*.jpg', shell=True)
            r = subprocess.run(['flock', '/tmp/vibesong-gpu.lock', BL, '-b', '--factory-startup', '--python', f'{H}/tools/render_cmp.py', '--', f'{H}/render/{sid}/p{k}.json'],
                               capture_output=True, text=True)
            print([l for l in r.stdout.splitlines() if 'RENDER_CMP' in l] or r.stdout[-800:] + r.stderr[-1200:])
    if '--no-render' in sys.argv: continue
    lab = p['label'].replace(':', '\\:').replace("'", '')
    v = f'{H}/render/{sid}/p{k}.mp4'
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-framerate', str(fps), '-i', f'{fr}/f%04d.jpg', '-vf',
                    f"drawtext=fontfile=/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf:text='{lab}':x=10:y=10:fontsize=17:fontcolor=white:box=1:boxcolor=black@0.55:boxborderw=6,"
                    f"drawtext=fontfile=/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf:text='%{{eif\\:t+{p['t'][0]}\\:d}}.%{{eif\\:mod((t+{p['t'][0]})*100\\,100)\\:d\\:2}} s':x=10:y=h-30:fontsize=14:fontcolor=white:box=1:boxcolor=black@0.4:boxborderw=4",
                    '-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-crf', '20', v], check=True)
    vids.append(v)
if '--no-render' in sys.argv: raise SystemExit(0)
# stack (pad shorter panels by holding the last frame)
out = f'{H}/render/{sid}.mp4'; n = len(vids)
if n == 1: subprocess.run(['cp', vids[0], out], check=True)
else:
    ins = sum([['-i', v] for v in vids], []); fl = ''.join(f'[{i}:v]tpad=stop_mode=clone:stop_duration=30[v{i}];' for i in range(n))
    fl += ''.join(f'[v{i}]' for i in range(n)) + f'hstack=inputs={n}:shortest=0[s];[s]trim=duration={max(p["t"][1]-p["t"][0] for p in S["panels"]) + 0.05}[o]'
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', *ins, '-filter_complex', fl, '-map', '[o]', '-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-crf', '21',
                    '-movflags', '+faststart', out], check=True)
print('COMPARE', out)
