# Local OPEN-DECISIONS page for the Godot act-3 port (engine/checkpoints/godot_native_behaviour.md), design after
# ~/Documents/proof/media/decisions.html: open decision cards first, decided / older material behind a <details> toggle.
#   .venv/bin/python tools/make_page_v4.py <bhv_tag> <prev_tag> <prev_ver> <tj_tag>
# e.g. make_page_v4.py bhv2 nat3 gw3 nat3tj -> media/native_bhv2.mp4, crops_bhv2.jpg, metrics_bhv2.json, index.html
# Clip: same join / crossfade as make_page_v3.py (engine to 81.3667, 4-frame crossfade, 100 % Godot from 81.500). The join frame 81.3667
# (2441) comes from <tj_tag> (no --bhv native turn-join render exists; behaviour starts at 81.367, so that frame is the same world).
# Older page files (engine_gw1 / oracle_gw1 / native_gw1..3 mp4, stills_gw1/2, crops_gw3, metrics_gw1..3) stay and are linked in the
# decided section. Needs out/<bhv>/clip_metrics_{engine,<prev>,bhv1}.json (clip_metrics.py).
import sys, os, json, shutil, subprocess, numpy as np
from PIL import Image, ImageDraw
NT, PNT, PV, NTJ = sys.argv[1:5]
VER = NT; PAGEV = f'{VER}-2026-12-02'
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
# stills sheet: per jump time, full frames prev | new (half size) + 2x crops where they differ most
JT = [(82.3, "Max's chord beam starts"), (84.35, "Jade lands"), (86.0, "end of the act-3 run"), (85.6333, "largest difference: beams + boomerang hat")]
P0 = f'{R}/out/{PNT}/show_mp4'; P1 = f'{R}/out/{NT}/show_mp4'
cw, ch = 240, 135; S = Image.new('RGB', (968, len(JT) * (270 * 2 + 36)), (20, 20, 20)); d = ImageDraw.Draw(S)
for r, (t, what) in enumerate(JT):
    k = int(round((t - 81.4) * 30)); a, b = ld(f'{P0}/f{k:04d}.png'), ld(f'{P1}/f{k:04d}.png'); y = r * (270 * 2 + 36)
    dm = np.abs(a - b).sum(2); ys, xs = np.nonzero(dm > 30)
    cy, cx = (int(np.median(ys)), int(np.median(xs))) if len(ys) > 20 else (270, 480)
    y0 = int(np.clip(cy - ch // 2, 0, 540 - ch)); x0 = int(np.clip(cx - cw // 2, 0, 960 - cw))
    for c, im in enumerate([a, b]):
        S.paste(Image.fromarray(im.astype(np.uint8)).resize((480, 270), Image.LANCZOS), (c * 488, y + 22))
        S.paste(Image.fromarray(im[y0:y0 + ch, x0:x0 + cw].astype(np.uint8)).resize((480, 270), Image.NEAREST), (c * 488, y + 22 + 272))
    d.text((4, y + 5), f'{81.4 + k / 30:.3f} s (frame {k})  {what}:  left {PV} ({PNT}, replayed behaviour)  |  right {VER} (native behaviour).  Top: full frame; below: 2x crop where they differ most', fill=(255, 220, 60))
S.save(f'{MED}/crops_{VER}.jpg', quality=88)
M = {}
for k, t, v in [(f'{PV} ({PNT}) vs engine', PNT, 'engine'), (f'bhv1 vs engine', 'bhv1', 'engine'), (f'{VER} vs engine', NT, 'engine'),
                (f'bhv1 vs {PV} ({PNT})', 'bhv1', PNT), (f'{VER} vs {PV} ({PNT})', NT, PNT), (f'{VER} vs bhv1', NT, 'bhv1')]:
    p = f'{R}/out/{t}/clip_metrics_{v}.json'
    if os.path.exists(p): M[k] = json.load(open(p))['summary']
json.dump({'clip': M}, open(f'{MED}/metrics_{VER}.json', 'w'), indent=1)
rows = ''.join(f"<tr><td>{k}</td><td>{m['world_dE']:.3f}</td><td>{m['world_dE_p95']:.2f}</td><td>{m['world_ssim']:.3f}</td><td>{m['world_ssim_min']:.3f}</td><td>{m['full_dE']:.3f}</td><td>{m['full_ssim']:.3f}</td></tr>" for k, m in M.items())
NOTES = json.load(open(f'{R}/out/{NT}/page_notes.json')) if os.path.exists(f'{R}/out/{NT}/page_notes.json') else {}
diffs = NOTES.get('differences', '')
OFF = 79.8
html = f'''<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><title>Act 3 in Godot: decisions for Jade ({PAGEV})</title>
<style>
  :root {{ --paper:#f6f1e6; --ink:#2b2824; --mute:#6f675c; --gold:#b48a2c; --line:#d9cfbd; --done:#5a7a4a; }}
  * {{ box-sizing:border-box; }}
  body {{ margin:0; background:var(--paper); color:var(--ink); font:16px/1.5 Georgia, "Iowan Old Style", serif; }}
  header {{ position:sticky; top:0; z-index:60; background:rgba(246,241,230,.96); border-bottom:1px solid var(--line); padding:12px 28px; display:flex; gap:18px; align-items:center; flex-wrap:wrap; }}
  header h1 {{ font-size:20px; margin:0; font-weight:normal; letter-spacing:.02em; }}
  header .count {{ color:var(--mute); font-size:14px; }}
  header .ver {{ color:var(--gold); font:13px ui-monospace, Menlo, monospace; }}
  header button.primary {{ margin-left:auto; }}
  button {{ font:inherit; font-size:14px; padding:6px 14px; border:1px solid var(--ink); background:#fffaf0; cursor:pointer; border-radius:3px; }}
  button.primary {{ background:var(--ink); color:var(--paper); }}
  button[aria-pressed=true] {{ background:var(--gold); border-color:var(--gold); color:#fff; }}
  main {{ max-width:1180px; margin:0 auto; padding:10px 28px 80px; }}
  h2 {{ font-weight:normal; font-size:24px; margin:40px 0 6px; border-bottom:1px solid var(--line); padding-bottom:4px; }}
  .card {{ background:#fffdf7; border:1px solid var(--line); border-left:4px solid var(--gold); margin:16px 0; padding:16px 20px; border-radius:3px; }}
  .card.answered {{ border-left-color:var(--done); }}
  .card h3 {{ margin:0 0 6px; font-size:18px; display:flex; gap:10px; align-items:baseline; flex-wrap:wrap; }}
  .card h3 .t {{ color:var(--gold); font-size:15px; font-family:ui-monospace, Menlo, monospace; }}
  .card .ctx {{ color:var(--mute); font-size:15px; margin:0 0 10px; }}
  .stage {{ width:960px; max-width:100%; aspect-ratio:16/9; background:#000; position:relative; margin:8px 0 4px; }}
  .stage video {{ width:100%; height:100%; }}
  .bar {{ margin:6px 0 4px; display:flex; flex-wrap:wrap; gap:6px; align-items:center; }}
  .bar .lbl {{ color:var(--mute); font-size:13px; margin-right:2px; }}
  .bar button {{ font-size:13px; padding:4px 10px; }}
  .opts label {{ display:block; padding:3px 0; cursor:pointer; }}
  .opts .rec {{ color:var(--gold); font-size:13px; margin-left:6px; }}
  .opts .sub {{ margin-top:8px; padding-top:6px; border-top:1px dotted var(--line); }}
  textarea {{ width:100%; min-height:44px; font:inherit; font-size:14px; padding:6px 8px; border:1px solid var(--line); background:#fff; margin-top:6px; }}
  .note {{ color:var(--mute); font-size:14px; }}
  table {{ border-collapse:collapse; font-size:13px; font-family:ui-monospace, Menlo, monospace; margin:6px 0; }}
  td, th {{ border:1px solid var(--line); padding:3px 7px; text-align:right; }} th {{ background:#efe7d6; font-weight:normal; }}
  td:first-child, th:first-child {{ text-align:left; }}
  img.sheet {{ width:100%; max-width:968px; display:block; margin:6px 0; border:1px solid var(--line); cursor:zoom-in; }}
  details.more {{ margin:10px 0 0; font-size:14px; }} details.more summary {{ cursor:pointer; color:var(--mute); }}
  details.done {{ margin-top:50px; border-top:1px solid var(--line); padding-top:10px; color:var(--mute); font-size:14px; }}
  details.done summary {{ cursor:pointer; font-size:16px; color:var(--ink); }}
  details.done h4 {{ margin:16px 0 2px; font-weight:normal; color:var(--ink); }}
  details.done ul {{ margin:0; padding-left:20px; }}
  #zoom {{ position:fixed; inset:0; background:rgba(20,18,15,.92); display:none; align-items:center; justify-content:center; z-index:70; cursor:zoom-out; }}
  #zoom img {{ max-width:96vw; max-height:94vh; }}
  #out {{ position:fixed; inset:5vh 10vw; background:#fffdf7; border:1px solid var(--ink); z-index:71; display:none; padding:16px; flex-direction:column; gap:8px; }}
  #out textarea {{ flex:1; font-family:ui-monospace, Menlo, monospace; font-size:13px; }}
</style></head><body>
<header>
  <h1>Act 3 in Godot: decisions for Jade</h1>
  <span class="ver">page {PAGEV}</span>
  <span class="count" id="count"></span>
  <button class="primary" onclick="exportAnswers()">Copy my answers</button>
</header>
<main>
  <p class="note">2026-12-02, after round 7. Open questions only; what is already decided is at the bottom, folded away. Pick an option or write a note,
  then press "Copy my answers" and paste the result into the chat. Local page, nothing published.</p>

  <div class="card" id="bhv_default">
    <h3><span class="t">81.367-86.385</span> Make native Godot behaviour (--bhv native) the default for act 3?</h3>
    <p class="ctx">Everything that moves in the world from the turn to 86.385 (the causeway segments and switches, the parachute, the 2D cubes,
    the void wall, sparks and dust, the boomerang hat, the beams, the avenue paint, the camera and the colour script) now runs inside Godot
    instead of being replayed from numbers exported from the engine. The state matches the engine's to rounding error. The one intended
    difference: the beams start at the Godot cast's guitar and hand (you picked this). <b>bhv2</b> is the re-render with that behaviour,
    v8 feet and the grain fix. <b>gw3 v8</b> is the current default: the same native world with the same v8 feet but replayed behaviour.
    Each clip runs 79.8-86.37 s with the song: the engine up to the join (81.367 s, 4-frame crossfade), then Godot only.
    Keys: <b>V</b> = next version, <b>space</b> = play/pause.</p>
    <div class="bar"><span class="lbl">version</span><button id="n0">engine</button><button id="n1">gw3 v8 (nat3)</button><button id="n2">bhv2 (native behaviour)</button></div>
    <div class="stage" id="stage"></div>
    <div class="bar"><span class="lbl">jump</span><button id="j0">82.3 s</button><button id="j1">84.35 s</button><button id="j2">86.0 s</button>
      <span class="lbl" style="margin-left:14px">speed</span><button id="s0">1x</button><button id="s1">0.5x</button><button id="s2">0.25x</button></div>
    <p class="note">What to look for: the beams at 82.3 s (Max's chord) and 84.35 s (Jade's flick) start at the guitar / hand you see.
    {diffs}</p>
    <div class="opts">
      <label><input type="radio" name="bhv_default" value="0"> Yes: make --bhv native the default<span class="rec">suggested</span></label>
      <label><input type="radio" name="bhv_default" value="1"> Not yet: something looks off (say what in the note)</label>
      <label><input type="radio" name="bhv_default" value="2"> No: keep the replayed behaviour (gw3 v8) as default</label>
      <div class="sub"><label><input type="checkbox" name="feet_v8" value="0"> Also: the v8 feet in the native world (gw3 v8 / nat3, and the same feet in bhv2) look right</label></div>
    </div>
    <textarea placeholder="Notes or corrections (optional)" data-id="bhv_default"></textarea>
    <details class="more"><summary>Stills and numbers</summary>
      <img class="sheet" src="media/crops_{VER}.jpg?v={PAGEV}" alt="stills at 82.3, 84.35, 86.0">
      <table><tr><th>comparison (150 frames, 81.40-86.37 s, from mp4)</th><th>dE world</th><th>p95</th><th>SSIM world</th><th>min</th><th>dE full</th><th>SSIM full</th></tr>{rows}</table>
      <p class="note">"World" leaves out the characters (hero mask grown by 24 px); dE = CIEDE2000, lower is closer. bhv1 was the first
      native-behaviour render (before the grain fix). Files: bakeoff/godot_native (render_clip.sh {VER} --native all --bhv native, preset v8),
      checkpoint engine/checkpoints/godot_native_behaviour.md.</p>
    </details>
  </div>

  <details class="done" id="done"><summary>Decided, and older versions of this page</summary>
    <h4>Decided 2026-12-02</h4>
    <ul>
      <li>Beams start at the Godot cast's guitar / hand, not at the engine cast's positions. You picked Godot.</li>
      <li>HUD-shatter plates 81.40-81.90: port them to Godot (in progress; bhv2 still uses the engine plates).</li>
      <li>Charlie hair round 3 (temple ledge becomes hair): approved.</li>
      <li>Hero foot preset v8 (blended foot lock) is the default (2026-11-28). bhv2 and gw3 both use it.</li>
    </ul>
    <h4>Older versions (files kept)</h4>
    <ul>
      <li>gw3 v8 (2026-12-02): <a href="media/native_gw3.mp4">native_gw3.mp4</a>, <a href="media/crops_gw3.jpg">v7 vs v8 feet crops</a>, <a href="media/metrics_gw3.json">metrics_gw3.json</a></li>
      <li>gw2 (2026-11-28, v7 feet): <a href="media/native_gw2.mp4">native_gw2.mp4</a>, <a href="media/stills_gw2.jpg">stills_gw2.jpg</a>, <a href="media/metrics_gw2.json">metrics_gw2.json</a></li>
      <li>gw1 (2026-11-28): <a href="media/native_gw1.mp4">native_gw1.mp4</a>, <a href="media/oracle_gw1.mp4">oracle_gw1.mp4</a>, <a href="media/engine_gw1.mp4">engine_gw1.mp4</a>, <a href="media/stills_gw1.jpg">stills_gw1.jpg</a>, <a href="media/metrics_gw1.json">metrics_gw1.json</a></li>
    </ul>
  </details>
</main>
<div id="zoom" onclick="this.style.display='none'"><img alt=""></div>
<div id="out"><b>Paste this into the chat:</b><textarea id="outText" readonly></textarea><div><button class="primary" onclick="copyOut()">Copy to clipboard</button> <button onclick="document.getElementById('out').style.display='none'">Close</button> <span id="copied" class="note"></span></div></div>
<script src="../_lib/abswitch.js"></script>
<script>
const V='{PAGEV}'; const OFF={OFF};
const ab=ABSwitch.create({{stage:document.getElementById('stage'),version:V}});
const L=['engine','gw3 v8 (nat3)','bhv2 (native behaviour)'];
const vs=[['engine','gw1'],['native','{PV}'],['native','{VER}']].map(([k,ver],i)=>{{const v=document.createElement('video'); v.controls=true; v.loop=true; v.setAttribute('src','media/'+k+'_'+ver+'.mp4'); ab.add(v,L[i]); return v;}});
let ia=2; ab.start(vs[2]);
const go=i=>{{ia=i; ab.show(vs[i]); for(let k=0;k<3;k++)document.getElementById('n'+k).setAttribute('aria-pressed',k===i);}};
for(let i=0;i<3;i++)document.getElementById('n'+i).onclick=()=>go(i); go(2);
[82.3,84.35,86.0].forEach((t,i)=>document.getElementById('j'+i).onclick=()=>ab.jump(t-OFF));
const rates=[1,0.5,0.25]; const setRate=i=>{{for(const v of vs)v.playbackRate=rates[i]; for(let k=0;k<3;k++)document.getElementById('s'+k).setAttribute('aria-pressed',k===i);}};
for(let i=0;i<3;i++)document.getElementById('s'+i).onclick=()=>setRate(i); setRate(0);
for(const v of vs)v.addEventListener('play',()=>{{const r=rates[[0,1,2].find(k=>document.getElementById('s'+k).getAttribute('aria-pressed')==='true')||0]; if(v.playbackRate!==r)v.playbackRate=r;}});
ab.bindKeys(()=>go((ia+1)%3));
// answers (as in proof/media/decisions.html)
const KEY='godot-port-decisions-v1'; const state=JSON.parse(localStorage.getItem(KEY)||'{{}}');
const OPTS={{bhv_default:['Yes: make --bhv native the default','Not yet: something looks off','No: keep the replayed behaviour (gw3 v8) as default']}};
const card=document.getElementById('bhv_default');
const answered=()=>{{const s=state.bhv_default||{{}}; return s.choice!==undefined||s.feet||(s.note||'').trim();}};
const mark=()=>{{card.classList.toggle('answered',!!answered()); document.getElementById('count').textContent=(answered()?1:0)+' of 1 answered';}};
const save=()=>{{localStorage.setItem(KEY,JSON.stringify(state)); mark();}};
(()=>{{const s=state.bhv_default||{{}}; if(s.choice!==undefined)card.querySelector('input[type=radio][value="'+s.choice+'"]').checked=true;
  card.querySelector('input[name=feet_v8]').checked=!!s.feet; card.querySelector('textarea').value=s.note||''; mark();}})();
card.addEventListener('change',e=>{{const s=(state.bhv_default||={{}}); if(e.target.type==='radio')s.choice=+e.target.value; if(e.target.name==='feet_v8')s.feet=e.target.checked; save();}});
card.addEventListener('input',e=>{{if(e.target.tagName==='TEXTAREA'){{(state.bhv_default||={{}}).note=e.target.value; save();}}}});
document.querySelectorAll('img.sheet').forEach(im=>im.onclick=()=>{{const z=document.getElementById('zoom'); z.querySelector('img').src=im.src; z.style.display='flex';}});
function exportAnswers(){{
  const s=state.bhv_default||{{}}; const lines=['Decisions (docs/pages/godot_world_port_local, page '+V+'):'];
  if(answered()){{ lines.push('- Make --bhv native the default for 81.367-86.385: '+(s.choice!==undefined?OPTS.bhv_default[s.choice]:'(no option picked)')+(s.feet?' | v8 feet in the native world look right':'')+((s.note||'').trim()?' — '+s.note.trim().replace(/\\n+/g,' / '):'')); }}
  else lines.push('(nothing answered yet)');
  document.getElementById('outText').value=lines.join('\\n'); document.getElementById('out').style.display='flex'; document.getElementById('copied').textContent='';
}}
function copyOut(){{const t=document.getElementById('outText'); t.select(); navigator.clipboard?.writeText(t.value).then(()=>document.getElementById('copied').textContent='Copied.',()=>{{document.execCommand('copy'); document.getElementById('copied').textContent='Copied.';}});}}
</script></body></html>
'''
open(f'{PG}/index.html', 'w').write(html); print('page', PG + '/index.html', PAGEV)
