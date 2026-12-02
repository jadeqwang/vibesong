# Local review page gw3 (engine/checkpoints/native_world_v8.md): native world clip re-rendered with hero preset v8 (feet blend) next to
# gw2 (v7 feet). Same join / crossfade as make_page.py / make_page_v2.py (engine to 81.3667, 4-frame crossfade, 100 % Godot from 81.500).
#   .venv/bin/python tools/make_page_v3.py <native_tag> <native_tj_tag> <ver> <prev_ver> <prev_native_tag> <oracle_tag> <qa_json>
# e.g. make_page_v3.py nat3 nat3tj gw3 gw2 nat2 o1 out/qa_v8/summary.json -> media/native_gw3.mp4, crops_gw3.jpg, metrics_gw3.json, index.html
# (engine_gw1 / oracle_gw1 / native_gw1 / native_gw2 clips stay). PNGs of the previous native clip are gone (deleted for disk), so the
# previous-vs-new comparison uses both mp4 decodes (clip_metrics.py <tag> <prev>; same encoder settings: identical frames give 0.000).
import sys, os, json, shutil, subprocess, numpy as np
from PIL import Image, ImageDraw
sys.path.insert(0, '/home/jade/Documents/vibesong/bakeoff/godot_look/tools'); from imgmetrics import srgb2lab, de2000
NT, NTJ, VER, PV, PNT, OT, QA = sys.argv[1:8]
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); PG = '/home/jade/Documents/vibesong/docs/pages/godot_world_port_local'; MED = PG + '/media'
SONG = '/home/jade/Documents/vibesong/inputs/The Vibe Coding song (一笔一画).mp3'
TJ = '/home/jade/Documents/vibesong/bakeoff/turn_join/out'; REF = '/home/jade/Documents/vibesong/bakeoff/godot_look/out/ref/show_all'
F0, F1, J, L = 2394, 2591, 2441, 4
ld = lambda p: np.asarray(Image.open(p).convert('RGB')).astype(np.float32)
def eng(f): return ld(f'{REF}/f{f - 2442:04d}.png') if f >= 2442 else ld(f'{TJ}/eng/fr/f_{f:05d}.png')
def god(f): return ld(f'{R}/out/{NTJ}/show/f0002.png') if f == 2441 else ld(f'{R}/out/{NT}/show/f{f - 2442:04d}.png')
def frame(f):
    if f < J: return eng(f)
    a = 1.0 if f >= J + L else (f - J + 1) / (L + 1)
    return god(f) if a >= 1 else eng(f) * (1 - a) + god(f) * a
if not os.environ.get('NOCLIP'):
    tmp = f'{R}/out/pagefr_{VER}'; shutil.rmtree(tmp, ignore_errors=True); os.makedirs(tmp)
    for i, f in enumerate(range(F0, F1)): Image.fromarray(np.clip(frame(f) + 0.5, 0, 255).astype(np.uint8)).save(f'{tmp}/f{i:04d}.png')
    subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-framerate', '30', '-i', f'{tmp}/f%04d.png', '-ss', '79.8', '-t', f'{(F1 - F0) / 30}', '-i', SONG, '-map', '0:v', '-map', '1:a',
                    '-c:v', 'libx264', '-crf', '16', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-shortest', f'{MED}/native_{VER}.mp4'], check=True)
    shutil.rmtree(tmp, ignore_errors=True); print('clip native', VER)
# crops: previous | new at the 7 old Godot-only pop times (feet_pops_v8.md), 2x around where the two frames differ most (hero area)
POPS = [(82.3167, "Jade right toe snap (FAIL)"), (83.1333, "Jade left knee (FAIL)"), (84.575, "Jade right knee"), (84.7917, "Jade left knee"),
        (85.2, "Jade right knee"), (85.4083, "Jade left knee"), (86.0083, "Jade right knee")]
P0 = f'{R}/out/{PNT}/show_mp4'; P1 = f'{R}/out/{NT}/show_mp4'
cw, ch = 240, 135; S = Image.new('RGB', (2 * 480 + 8, len(POPS) * (270 + 20)), (20, 20, 20)); d = ImageDraw.Draw(S)
for r, (t, what) in enumerate(POPS):
    k = int(round((t - 81.4) * 30)); a, b = ld(f'{P0}/f{k:04d}.png'), ld(f'{P1}/f{k:04d}.png')
    hm = np.asarray(Image.open(f'{R}/out/{NT}/show/m{k:04d}.png').convert('L')) > 127
    dm = np.abs(a - b).sum(2) * hm; ys, xs = np.nonzero(dm > 30)
    cy, cx = (int(np.median(ys)), int(np.median(xs))) if len(ys) > 20 else np.argwhere(hm).mean(0).astype(int)
    y0 = int(np.clip(cy - ch // 2, 0, 540 - ch)); x0 = int(np.clip(cx - cw // 2, 0, 960 - cw))
    for c, im in enumerate([a, b]):
        S.paste(Image.fromarray(im[y0:y0 + ch, x0:x0 + cw].astype(np.uint8)).resize((480, 270), Image.NEAREST), (c * 488, r * 290 + 20))
    d.text((4, r * 290 + 4), f'{t:.3f} s (frame {k}, {81.4 + k / 30:.3f})  {what}:   left {PV} (v7 feet)  |  right {VER} (v8 feet)   2x crop', fill=(255, 220, 60))
S.save(f'{MED}/crops_{VER}.jpg', quality=88)
M = {k: json.load(open(f'{R}/out/{t}/clip_metrics_{v}.json'))['summary'] for k, t, v in
     [(f'native_{PV}_vs_engine', PNT, 'engine'), (f'native_{VER}_vs_engine', NT, 'engine'), (f'native_{PV}_vs_oracle', PNT, OT), (f'native_{VER}_vs_oracle', NT, OT),
      (f'native_{VER}_vs_native_{PV}', NT, PNT)]}
qa = json.load(open(QA if QA.startswith('/') else f'{R}/{QA}'))
json.dump({'clip': M, 'qa': qa}, open(f'{MED}/metrics_{VER}.json', 'w'), indent=1)
rows = ''.join(f"<tr><td>{k.replace('_', ' ')}</td><td>{m['world_dE']:.3f}</td><td>{m['world_dE_p95']:.2f}</td><td>{m['world_ssim']:.3f}</td><td>{m['full_dE']:.3f}</td><td>{m['full_ssim']:.3f}</td><td>{100 * m['world_px_dE_gt2']:.2f}%</td></tr>" for k, m in M.items())
qrows = ''.join(f"<tr><td>{r[0]}</td><td>{r[1]}</td><td>{r[2]}</td></tr>" for r in qa['rows'])
html = f'''<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><title>Native Godot world (act 3): {VER}-v8</title>
<style>
body{{font:15px/1.45 system-ui,sans-serif;background:#16151a;color:#e8e4d8;max-width:1000px;margin:20px auto;padding:0 12px}}
h1{{font-size:21px;margin:0 0 4px}} h2{{font-size:17px;margin:26px 0 6px;border-top:1px solid #333;padding-top:12px}}
.ver{{color:#f2c230;font-weight:600}} .stage{{width:960px;height:540px;background:#000;position:relative}} .stage video{{width:960px;height:540px}}
.bar{{margin:6px 0 2px;display:flex;flex-wrap:wrap;gap:6px}}
button{{font:600 13px system-ui;padding:5px 10px;border:1px solid #666;background:#2a2830;color:#eee;border-radius:3px;cursor:pointer}}
button[aria-pressed=true]{{background:#f2c230;color:#16130a;border-color:#f2c230}}
.note{{color:#b8b2a2;font-size:13px}} table{{border-collapse:collapse;font-size:13px}} td,th{{border:1px solid #444;padding:3px 7px;text-align:right}}
th{{background:#24222a}} td:first-child,th:first-child{{text-align:left}} img.sheet{{width:968px;display:block;margin:6px 0}}
</style></head><body>
<h1>Act 3 in Godot, world built natively</h1>
<p class="ver">Version {VER}-v8 (2026-12-02), next to {PV}. Local page, nothing published.</p>
<p><b>New in {VER}:</b> the same native-world clip (all 256 world objects built by Godot) re-rendered with the band's default foot setting <b>v8</b>
(blended foot lock, chosen on 2026-11-28). {PV} was rendered before that, with the older v7 feet. The world is unchanged. Two other differences come from
changes made since {PV}: Jade's right-toe snap at 82.31 s and her 6 small knee pops are gone, and Charlie's hair uses the round-2 colour fix
(less beige scalp at the front).</p>
<p>Each clip runs 79.8–86.37 s with the song: the engine render up to the agreed join (81.367 s, 4-frame crossfade), then Godot only from 81.500 s.
Keys: <b>V</b> = next version, <b>space</b> = play/pause.</p>
<div class="bar"><button id="n0">engine</button><button id="n1">Godot native {PV} (v7 feet)</button><button id="n2">Godot native {VER} (v8 feet)</button>
<button id="j1">jump to 82.1 s (Jade's toe snap)</button><button id="j2">jump to 83.0 s</button><button id="j3">jump to 84.4 s</button><button id="sl">speed 1x</button></div>
<div class="stage" id="stage"></div>
<p class="note">What to look for: Jade's feet around 82.3 s (in {PV} her right foot jumps about 40 cm in a single frame) and her knees at 83.1, 84.6, 84.8, 85.2, 85.4 and 86.0 s.</p>
<h2>Old pop moments, 2x crops ({PV} left, {VER} right)</h2>
<img class="sheet" src="media/crops_{VER}.jpg?v={VER}" alt="crops">
<h2>Motion QA (bakeoff/qa/check.py on the heroes, sampled at this clip's own frame times)</h2>
<table><tr><th>check</th><th>{PV} (v7 feet)</th><th>{VER} (v8 feet)</th></tr>{qrows}</table>
<p class="note">{qa.get('note', '')}</p>
<h2>Image numbers (150 frames, 81.40–86.37 s, both decoded from mp4)</h2>
<table><tr><th>comparison</th><th>dE2000 world only</th><th>p95 of frames</th><th>SSIM world</th><th>dE full frame</th><th>SSIM full</th><th>world pixels dE&gt;2</th></tr>{rows}</table>
<p class="note">"World only" leaves out the characters (hero mask grown by 24 px). Two separately encoded mp4s of identical frames measure 0.000 here (gw2 vs gw1).
The oracle is Godot drawing the world exported from the engine.</p>
<p class="note">Files: bakeoff/godot_native (render_clip.sh nat3 --native all, preset v8), checkpoint engine/checkpoints/native_world_v8.md. Older versions: engine/oracle/gw1 clips still in media/.</p>
<script src="../_lib/abswitch.js"></script>
<script>
const V='{VER}-v8-2026-12-02'; const ab=ABSwitch.create({{stage:document.getElementById('stage'),version:V}});
const L=['engine','Godot native {PV} (v7 feet)','Godot native {VER} (v8 feet)'];
const vs=[['engine','gw1'],['native','{PV}'],['native','{VER}']].map(([k,ver],i)=>{{const v=document.createElement('video'); v.controls=true; v.loop=true; v.setAttribute('src','media/'+k+'_'+ver+'.mp4'); ab.add(v,L[i]); return v;}});
ab.start(vs[2]); let ia=2;
const go=i=>{{ia=i; ab.show(vs[i]); for(let k=0;k<3;k++)document.getElementById('n'+k).setAttribute('aria-pressed',k===i);}};
for(let i=0;i<3;i++)document.getElementById('n'+i).onclick=()=>go(i); go(2);
document.getElementById('j1').onclick=()=>ab.jump(82.1-79.8);
document.getElementById('j2').onclick=()=>ab.jump(83.0-79.8);
document.getElementById('j3').onclick=()=>ab.jump(84.4-79.8);
const rates=[1,0.5,0.25]; let ri=0; document.getElementById('sl').onclick=e=>{{ri=(ri+1)%3; for(const v of vs)v.playbackRate=rates[ri]; e.target.textContent='speed '+rates[ri]+'x';}};
document.addEventListener('keydown',e=>{{ if(e.repeat)return; if(e.key==='v'||e.key==='V')go((ia+1)%3); else if(e.key===' '){{e.preventDefault(); ab.toggle();}} }});
</script></body></html>
'''
open(f'{PG}/index.html', 'w').write(html); print('page', PG + '/index.html')
