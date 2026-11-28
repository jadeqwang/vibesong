# Phase 0 look-test review page: docs/pages/godot_look_local/index.html
#   blind A/B per camera (labels X / Y randomised per page load, reveal toggle + "my guess" buttons), stills sheets, metrics table,
#   per-frame dE / SSIM strip, findings. Uses docs/pages/_lib/abswitch.js (cache-busted srcs, corner label).
# usage: make_page.py <tag> <version> [findings.html]
import sys, os, json, shutil, glob, numpy as np
TAG, VER = sys.argv[1], sys.argv[2]; FIND = sys.argv[3] if len(sys.argv) > 3 else None
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); O = f'{ROOT}/out/{TAG}'
PAGE = '/home/jade/Documents/vibesong/docs/pages/godot_look_local'; os.makedirs(PAGE + '/media', exist_ok=True)
for f in glob.glob(PAGE + '/media/*'):   # keep only this version's media (older versions are superseded; regenerate with their tag if needed)
    if VER not in f: os.remove(f)
REF = '/home/jade/Documents/vibesong/engine/out/dev/engine_gltf/clips/{}_v7.mp4'
M = json.load(open(f'{O}/metrics.json'))
# neutral file names (the page assigns X / Y at random on every load; names do not say which engine made them)
files = {}
for cam in ['show', 'trio']:
    for who, src in [('e', REF.format(cam)), ('g', f'{O}/{cam}.mp4')]:
        import hashlib; name = f'{cam}_{hashlib.sha1((VER + cam + who).encode()).hexdigest()[:6]}_{VER}.mp4'; shutil.copyfile(src, f'{PAGE}/media/{name}'); files[(cam, who)] = name
for cam in ['show', 'trio']: shutil.copyfile(f'{O}/stills_{cam}.jpg', f'{PAGE}/media/stills_{cam}_{VER}.jpg')
summary = open(f'{O}/summary.md').read().split('\n', 2)[2]
def md_table(md):
    rows = [r.strip().strip('|').split('|') for r in md.strip().split('\n') if r.startswith('|')]
    h = '<tr>' + ''.join(f'<th>{c.strip()}</th>' for c in rows[0]) + '</tr>'
    b = ''.join('<tr>' + ''.join(f'<td>{c.strip()}</td>' for c in r) + '</tr>' for r in rows[2:])
    return f'<table class="m">{h}{b}</table>'
def strip(cam, key, lo, hi, col, label):
    xs = M[cam]; W, H = 900, 70; pts = ' '.join(f'{i * W / 149:.1f},{H - (min(max(x[key], lo), hi) - lo) / (hi - lo) * H:.1f}' for i, x in enumerate(xs))
    return f'<div class="strip"><span>{label}</span><svg viewBox="0 0 {W} {H}" width="{W}" height="{H}"><polyline fill="none" stroke="{col}" stroke-width="1.5" points="{pts}"/></svg><span class="ax">{lo} .. {hi}</span></div>'
strips = ''
for cam in ['show', 'trio']:
    strips += f'<h4>{cam}: per frame, 81.40 -> 86.37 s</h4>' + strip(cam, 'dE', 0, 10, '#e0a030', 'dE2000 full') + strip(cam, 'w_dE', 0, 10, '#40a0e0', 'dE2000 world-only') + strip(cam, 'ssim', 0.5, 1.0, '#90d070', 'SSIM full') + strip(cam, 'w_ssim', 0.5, 1.0, '#c070e0', 'SSIM world-only')
find_html = open(FIND).read() if FIND else ''
html = f'''<!doctype html><html><head><meta charset="utf-8"><title>Godot look test (Phase 0) {VER}</title>
<style>body{{background:#141414;color:#ddd;font:15px/1.45 system-ui,sans-serif;margin:16px auto;max-width:1000px}} h1{{font-size:20px}} h2{{font-size:17px;margin-top:28px;border-top:1px solid #333;padding-top:12px}}
.stage{{width:960px;height:540px;background:#000}} video{{width:960px;height:540px}} button{{font:14px system-ui;margin:4px 4px 4px 0;padding:5px 12px;background:#2a2a2a;color:#eee;border:1px solid #555;border-radius:3px;cursor:pointer}}
button[aria-pressed=true]{{background:#f2c230;color:#111}} .ver{{position:fixed;right:10px;top:8px;background:#f2c230;color:#111;padding:2px 8px;font-weight:600;border-radius:2px}}
table.m{{border-collapse:collapse;font-size:13px}} table.m td,table.m th{{border:1px solid #444;padding:3px 7px}} .strip{{display:flex;align-items:center;gap:8px;font-size:12px}} .strip span{{width:130px}} .strip svg{{background:#1d1d1d}} .ax{{color:#888}}
#reveal{{color:#f2c230;font-weight:600}} img.sheet{{width:960px}} .note{{color:#aaa;font-size:13px}}</style></head><body>
<div class="ver">godot_look {VER}</div>
<h1>Phase 0 look test: can Godot reproduce the engine's voxel-world look? (81.4–86.38 s, show + trio)</h1>
<p class="note">Blind A/B: X and Y are the engine v7 render and the Godot render, assigned at random each time the page loads. Watch, decide which one is Godot, press your guess, then check. Keys: <b>V</b> swap X/Y, <b>space</b> play/pause. Both clips: 960x540, 30 fps, 8 sub-frame motion blur (0.33 shutter), same song audio. Heroes in the Godot clip are the Godot v7 cast (the bake-off port), so hero motion differs slightly; judge the world look.</p>
<div><button id="cs" aria-pressed="true">show cam</button><button id="ct" aria-pressed="false">trio cam</button>
 &nbsp; <button id="bx" aria-pressed="true">X</button><button id="by" aria-pressed="false">Y</button>
 &nbsp; <button id="gx">my guess: X is Godot</button><button id="gy">my guess: Y is Godot</button><button id="rv">reveal</button> <span id="reveal"></span></div>
<div class="stage" id="stage"></div>
<p class="note">Your guesses this page load: <span id="log">none yet</span></p>
<h2>Stills at 6 times (engine | Godot | dE2000 map, white = 20)</h2>
<img class="sheet" src="media/stills_show_{VER}.jpg?v={VER}"><img class="sheet" src="media/stills_trio_{VER}.jpg?v={VER}">
<h2>Metrics on matched frames (150 per camera)</h2>
{md_table(summary)}
<p class="note">SSIM on luma (gaussian 11/1.5); dE = CIEDE2000 per pixel, mean over the frame; dE p95 px = 95th percentile pixel; hist = 16^3 RGB histogram intersection (1 = identical colour distribution); dL* = mean lightness offset Godot - engine. World-only = Godot's hero mask dilated 24 px removed (engine heroes stand in nearly the same places). Rough scale: dE2000 &lt; 1 invisible, 1-2 close inspection, 2-5 visible side by side, &gt; 5 obvious.</p>
{strips}
<h2>Findings</h2>{find_html}
<script src="../_lib/abswitch.js"></script>
<script>
const V='{VER}', F={json.dumps({f"{c}_{w}": n for (c, w), n in files.items()})};
const stage=document.getElementById('stage'); const ab=ABSwitch.create({{stage, version:V}});
const godotIsX = Math.random() < 0.5; const vids={{}};
for (const cam of ['show','trio']) {{ for (const xy of ['X','Y']) {{ const v=document.createElement('video'); v.controls=true; v.loop=true;
  const who = (xy==='X') === godotIsX ? 'g' : 'e'; v.setAttribute('src','media/'+F[cam+'_'+who]); vids[cam+xy]=v; ab.add(v, cam+' '+xy); }} }}
let cam='show', xy='X'; ab.start(vids.showX);
const btn=(id,on)=>document.getElementById(id).setAttribute('aria-pressed',on);
function upd(){{ btn('cs',cam==='show'); btn('ct',cam==='trio'); btn('bx',xy==='X'); btn('by',xy==='Y'); }}
function go(){{ ab.show(vids[cam+xy]); upd(); }}
document.getElementById('cs').onclick=()=>{{cam='show';go();}}; document.getElementById('ct').onclick=()=>{{cam='trio';go();}};
document.getElementById('bx').onclick=()=>{{xy='X';go();}}; document.getElementById('by').onclick=()=>{{xy='Y';go();}};
ab.bindKeys(()=>{{ xy = xy==='X'?'Y':'X'; go(); }});
const guesses=[]; const say=()=>document.getElementById('log').textContent = guesses.length? guesses.join('; ') : 'none yet';
function guess(g){{ const right = (g==='X') === godotIsX; guesses.push(cam+': '+(right?'right':'wrong')); say(); reveal(); }}
function reveal(){{ document.getElementById('reveal').textContent = 'Godot = ' + (godotIsX?'X':'Y') + ', engine = ' + (godotIsX?'Y':'X'); }}
document.getElementById('gx').onclick=()=>guess('X'); document.getElementById('gy').onclick=()=>guess('Y'); document.getElementById('rv').onclick=reveal;
</script></body></html>'''
open(f'{PAGE}/index.html', 'w').write(html); print('page', PAGE + '/index.html', VER)
