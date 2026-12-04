"""make_page_r4.py FACTS.json VERSION: face_quality_local page for r4 paint (open cards only, newest first).
Media from out/jade_r4/render/<variant>/ (r4_render.py) -> docs/pages/face_quality_local/media/ with versioned names."""
import sys, os, re, json, html, shutil, pathlib, subprocess
from PIL import Image, ImageDraw
ROOT = pathlib.Path('/home/jade/Documents/vibesong'); PAGE = ROOT / 'docs/pages/face_quality_local'; MED = PAGE / 'media'
FACTS = json.load(open(sys.argv[1])); V = sys.argv[2]; tag = 'r4' + (V.split('-')[2] if V.count('-') > 2 else '')
R4 = ROOT / 'bakeoff/face_mh/out/jade_r4'; RD = R4 / 'render'
old = (PAGE / 'index.html').read_text()
bk = ROOT / 'bakeoff/face_mh/out' / ('index_backup_before_' + V + '.html')
if not bk.exists(): bk.write_text(old)
style = re.search(r'<style>.*?</style>', old, re.S).group(0)
VAR = FACTS['variants']            # [[dir, label], ...] in display order
def tile(out, rows, cell, labels):
    cols = max(len(r) for r in rows); w, h = cell
    S = Image.new('RGB', (w * cols, (h + 24) * len(rows)), (28, 28, 32)); d = ImageDraw.Draw(S)
    for i, r in enumerate(rows):
        for j, p in enumerate(r):
            if p is None or not pathlib.Path(p).exists(): continue
            im = p if isinstance(p, Image.Image) else Image.open(p).convert('RGB')
            S.paste(im.resize((w, h)), (j * w, i * (h + 24) + 24)); d.text((j * w + 6, i * (h + 24) + 6), labels[i][j], fill=(235, 235, 235))
    S.save(MED / out, quality=90); return out
tmp = R4 / 'page_tmp'; tmp.mkdir(exist_ok=True)
an = Image.open(ROOT / 'inputs/jade_anime.png').convert('RGB').crop((80, 5, 190, 120)); an.save(tmp / 'anime.png')
bx = (150, 90, 490, 450)
rows, labs = [], []
for vn in ('front', 'q34'):
    r, l = [tmp / 'anime.png'], ['anime reference']
    for d_, lab in VAR:
        p = RD / d_ / f'ctx_{vn}.png'
        if p.exists(): Image.open(p).convert('RGB').crop(bx).save(tmp / f'{d_}_{vn}.png')
        r.append(tmp / f'{d_}_{vn}.png'); l.append(f'{lab}: {vn}')
    rows.append(r); labs.append(l)
m_close = tile(f'r4_close_{tag}.jpg', rows, (400, 420), labs)
m_eyes = tile(f'r4_eyes_{tag}.jpg', [[RD / d_ / 'eyes_front.png' for d_, _ in VAR], [RD / d_ / 'eyes_q34.png' for d_, _ in VAR]], (420, 420),
              [[f'{lab}: eyes front' for _, lab in VAR], [f'{lab}: eyes 3/4' for _, lab in VAR]])
m_alone = tile(f'r4_alone_{tag}.jpg', [[RD / d_ / f'alone_{v}.png' for v in ('front', 'q34', 'side')] for d_, _ in VAR], (360, 360),
               [[f'{lab}: {v} (head alone)' for v in ('front', 'q34', 'side')] for _, lab in VAR])
vids = []
for d_, lab in VAR:
    td = RD / d_ / 'turn'
    if td.exists():
        mp = RD / d_ / 'turn.mp4'
        subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-framerate', '16', '-i', str(td / '%03d.png'), '-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-crf', '20', str(mp)], check=True)
        dst = MED / f'r4_turn_{d_}_{tag}.mp4'
        if dst.exists(): dst.unlink()
        os.link(mp, dst); vids.append((dst.name, lab))
# expression sheet (best route) + jaw before/after
best = FACTS['best']; ex = sorted((RD / best / 'expr').glob('*.png'))
cols = 4; rws = [ex[i:i + cols] for i in range(0, len(ex), cols)]
m_expr = tile(f'r4_expr_{tag}.jpg', rws, (380, 380), [[p.stem.split('_', 1)[1].replace('_', ' ') for p in r] for r in rws])
J = FACTS['jaw']   # [[dir, label], [dir, label]] before / after
m_jaw = tile(f'r4_jaw_{tag}.jpg', [[RD / d_ / f'jaw{a}_{v}.png' for a in ('000', '050', '100') for v in ('front', 'side')] for d_, _ in J], (300, 300),
             [[f'{lab}: jaw {int(a)/100:g} {v}' for a in ('000', '050', '100') for v in ('front', 'side')] for _, lab in J])
for extra in FACTS.get('extra_imgs', []):
    shutil.copy(R4 / extra[0], MED / extra[1])
cards = []
def card(cid, title, ctx, body, opts, rec=0):
    cards.append((cid, title, opts))
    return (f'<div class="card" id="{cid}"><h3><span class="t">face r4</span> {html.escape(title)}</h3><p class="ctx">{ctx}</p>{body}<div class="opts">'
            + ''.join(f'<label><input type="radio" name="{cid}" value="{i}"> {html.escape(o)}' + ('<span class="rec">suggested</span>' if i == rec else '') + '</label>' for i, o in enumerate(opts))
            + f'</div><textarea placeholder="Notes (optional)" data-id="{cid}"></textarea></div>')
img = lambda m, alt: f'<img class="sheet" src="media/{m}?v={V}" onclick="zoom(this)" alt="{alt}">'
turn = ''
if vids:
    turn = ('<div class="stage" id="stage">' + ''.join(f'<video id="v{i}" src="media/{n}" muted loop playsinline></video>' for i, (n, _) in enumerate(vids)) + '</div>'
            '<div class="bar"><span class="lbl">turntable</span>' + ''.join(f'<button id="b{i}">{html.escape(l)}</button>' for i, (_, l) in enumerate(vids))
            + '<span class="note" style="margin-left:10px">press <b>V</b> to step through, space to play/pause</span></div>')
F = FACTS
c_route = card('r4_route', 'Which face paint for Jade?', F['route_ctx'], turn + img(m_close, 'close-ups') + img(m_eyes, 'eyes') + img(m_alone, 'head alone') + F.get('route_body', ''), F['route_opts'], F.get('route_rec', 0))
c_jaw = card('r4_jaw', 'Jaw open: chin back?', F['jaw_ctx'], img(m_jaw, 'jaw') + F.get('jaw_body', ''), F['jaw_opts'], 0)
c_expr = card('r4_expr', f'Expressions on the {F["best_label"]} face', F['expr_ctx'], img(m_expr, 'expressions'), F['expr_opts'], 0)
c_tools = card('r4_tools', 'Dedicated tools: worth trying?', F['tools_ctx'], F['tools_body'], F['tools_opts'], F.get('tools_rec', 0))
Q = {cid: {'title': t, 'opts': o} for cid, t, o in cards}
vjs = json.dumps([l for _, l in vids])
page = f'''<!DOCTYPE html><html><head><meta charset="utf-8"><title>Face route B: clean anime face paint (r4)</title>
{style}</head><body>
<header><h1>Face route B: clean anime face paint for Jade</h1><span class="ver">page {V}</span><span class="count" id="count"></span>
<button class="primary" onclick="exportAnswers()">Copy my answers</button></header>
<main><p class="note">{F['intro']}</p>
{c_route}
{c_jaw}
{c_expr}
{c_tools}
<div id="out"><b>Paste this into the chat:</b><textarea id="outText" readonly></textarea><div><button class="primary" onclick="copyOut()">Copy to clipboard</button> <button onclick="document.getElementById('out').style.display='none'">Close</button> <span id="copied" class="note"></span></div></div>
</main>
<script src="../_lib/abswitch.js?v={V}"></script>
<script>
const V='{V}'; const Q={json.dumps(Q)}; const VL={vjs};
const vs=VL.map((_,i)=>document.getElementById('v'+i)), bs=VL.map((_,i)=>document.getElementById('b'+i));
if(vs.length){{const ab=ABSwitch.create({{stage:document.getElementById('stage'),version:V}}); vs.forEach((v,i)=>ab.add(v,VL[i])); ab.start(vs[0]);
  ab.onchange=el=>bs.forEach((b,i)=>b.setAttribute('aria-pressed',vs[i]===el));
  bs.forEach((b,i)=>b.onclick=()=>ab.show(vs[i])); ab.bindKeys(()=>ab.show(vs[(vs.indexOf(ab.cur)+1)%vs.length])); vs[0].play();}}
const KEY='face-quality-decisions-'+V; const state=JSON.parse(localStorage.getItem(KEY)||'{{}}');
const ids=Object.keys(Q);
const answered=id=>{{const s=state[id]||{{}}; return s.choice!==undefined||(s.note||'').trim();}};
const mark=()=>{{let n=0; for(const id of ids){{const a=!!answered(id); document.getElementById(id).classList.toggle('answered',a); n+=a;}} document.getElementById('count').textContent=n+' of '+ids.length+' answered';}};
const save=()=>{{localStorage.setItem(KEY,JSON.stringify(state)); mark();}};
for(const id of ids){{const card=document.getElementById(id), s=state[id]||{{}};
  if(s.choice!==undefined)card.querySelector('input[type=radio][value="'+s.choice+'"]').checked=true;
  card.querySelector('textarea').value=s.note||'';
  card.addEventListener('change',e=>{{if(e.target.type==='radio'){{(state[id]||={{}}).choice=+e.target.value; save();}}}});
  card.addEventListener('input',e=>{{if(e.target.tagName==='TEXTAREA'){{(state[id]||={{}}).note=e.target.value; save();}}}});}}
mark();
function exportAnswers(){{
  const lines=['Decisions (docs/pages/face_quality_local, page '+V+'):']; let any=false;
  for(const id of ids){{if(!answered(id))continue; any=true; const s=state[id];
    lines.push('- '+id+' ('+Q[id].title+'): '+(s.choice!==undefined?Q[id].opts[s.choice]:'(no option picked)')+((s.note||'').trim()?' — '+s.note.trim().replace(/\\n+/g,' / '):''));}}
  if(!any)lines.push('(nothing answered yet)');
  document.getElementById('outText').value=lines.join('\\n'); document.getElementById('out').style.display='flex'; document.getElementById('copied').textContent='';
}}
function copyOut(){{const t=document.getElementById('outText'); t.select(); navigator.clipboard?.writeText(t.value).then(()=>document.getElementById('copied').textContent='Copied.',()=>{{document.execCommand('copy'); document.getElementById('copied').textContent='Copied.';}});}}
function zoom(i){{const z=document.getElementById('zoom'); z.querySelector('img').src=i.src; z.style.display='flex';}}
</script><div id="zoom" onclick="this.style.display='none'"><img></div></body></html>'''
(PAGE / 'index.html').write_text(page); print('wrote', V, m_close, m_eyes, m_alone, m_expr, m_jaw, [n for n, _ in vids])
