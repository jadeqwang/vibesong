"""make_page.py CFG.json VERSION : new version of docs/pages/face_quality_local for the MakeHuman-base head (open cards only).
Copies media from out/<name>/ into the page's media/ with versioned names; keeps the page's existing style block."""
import sys, os, re, json, html, shutil, subprocess, pathlib
from PIL import Image, ImageDraw
ROOT = pathlib.Path('/home/jade/Documents/vibesong'); PAGE = ROOT / 'docs/pages/face_quality_local'; MED = PAGE / 'media'
CFG = json.load(open(sys.argv[1])); V = sys.argv[2]; NAME = CFG['name']
O = ROOT / 'bakeoff/face_mh/out' / NAME; R = O / 'review'; tag = V.split('-')[1] if '-' in V else V
old = (PAGE / 'index.html').read_text()
bk = ROOT / 'bakeoff/face_mh/out' / ('index_backup_before_' + V + '.html')
if not bk.exists(): bk.write_text(old)
style = re.search(r'<style>.*?</style>', old, re.S).group(0)
if '.stage' not in style:
    style = style.replace('</style>', '  .stage { position:relative; max-width:968px; aspect-ratio:2/1; background:#222; } .stage video { width:100%; }\n  .ab .lab, .stage .lab { position:absolute; left:8px; top:8px; background:#f2c230; color:#16130a; font:600 13px system-ui,sans-serif; padding:3px 8px; border-radius:2px; z-index:5 }\n</style>')
def tile(out, rows, cell=None, labels=None):
    ims = [[Image.open(p).convert('RGB') if p else None for p in r] for r in rows]
    w, h = cell or ims[0][0].size; cols = max(len(r) for r in rows)
    S = Image.new('RGB', (w * cols, (h + 24) * len(rows)), (28, 28, 32)); d = ImageDraw.Draw(S)
    for i, r in enumerate(ims):
        for j, im in enumerate(r):
            if im is None: continue
            S.paste(im.resize((w, h)), (j * w, i * (h + 24) + 24))
            if labels: d.text((j * w + 6, i * (h + 24) + 6), labels[i][j], fill=(235, 235, 235))
    S.save(MED / out, quality=88); return out
def crop(p, box): return Image.open(p).convert('RGB').crop(box)
tmp = O / 'page_tmp'; tmp.mkdir(exist_ok=True)
views = ['front', 'q34', 'side']
m_views = tile(f'mh_views_{tag}.jpg', [[R / f'fit_ctx_{v}.png' for v in views], [R / f'fit_old_{v}.png' for v in views], [R / f'fit_alone_{v}.png' for v in views]],
               (480, 480), [[f'NEW head, her hair: {v}' for v in views], [f'CURRENT jade_down: {v}' for v in views], [f'NEW head alone: {v}' for v in views]])
# close-ups: anime ref | current | new | new 3/4
an = Image.open(ROOT / 'inputs/jade_anime.png').convert('RGB').crop((80, 5, 190, 120)); an.save(tmp / 'anime.png')
bx = (150, 90, 490, 450)
for n, p in [('old', R / 'fit_old_front.png'), ('new', R / 'fit_ctx_front.png'), ('newq', R / 'fit_ctx_q34.png'), ('alone', R / 'fit_alone_front.png')]:
    crop(p, bx).save(tmp / f'{n}.png')
m_close = tile(f'mh_close_{tag}.jpg', [[tmp / 'anime.png', tmp / 'old.png', tmp / 'new.png', tmp / 'newq.png']], (420, 440),
               [['anime reference (inputs/jade_anime.png)', 'CURRENT jade_down (painted face)', 'NEW MakeHuman-base head', 'NEW, 3/4']])
m_wire = tile(f'mh_wire_{tag}.jpg', [[R / f'fit_wire_{v}.png' for v in views], [R / 'fit_wireeyes_front.png', R / 'fit_wireeyes_q34.png', None],
                                     [R / 'fit_wiremouth_front.png', R / 'fit_wiremouth_q34.png', None]], (480, 480),
              [[f'wire {v}' for v in views], ['eye loops, front', 'eye loops, 3/4', ''], ['mouth loops, front', 'mouth loops, 3/4', '']])
shutil.copy(O / 'expr_sheet.jpg', MED / f'mh_expr_{tag}.jpg'); m_expr = f'mh_expr_{tag}.jpg'
vids = []
for t in ('ctx', 'old'):
    src = R / f'turn_{t}.mp4'
    if src.exists():
        dst = MED / f'mh_turn_{t}_{tag}.mp4'
        if dst.exists(): dst.unlink()
        os.link(src, dst); vids.append(dst.name)
fit = json.load(open(O / 'fit/fit_report.json')); s06 = json.load(open(O / 's06_log.json'))
nkeys = len(json.load(open(O / 'shape_keys.json'))) - 1 if (O / 'shape_keys.json').exists() else 0
FACTS = json.load(open(O / 'page_facts.json')) if (O / 'page_facts.json').exists() else {}
cards = []
def card(cid, title, ctx, body, opts, rec=0):
    cards.append((cid, title, opts))
    return (f'<div class="card" id="{cid}"><h3><span class="t">face B</span> {html.escape(title)}</h3><p class="ctx">{ctx}</p>{body}<div class="opts">'
            + ''.join(f'<label><input type="radio" name="{cid}" value="{i}"> {html.escape(o)}' + ('<span class="rec">suggested</span>' if i == rec else '') + '</label>' for i, o in enumerate(opts))
            + f'</div><textarea placeholder="Notes (optional)" data-id="{cid}"></textarea></div>')
turn = ''
if len(vids) == 2:
    turn = (f'<div class="stage" id="stage"><video id="va" src="media/{vids[0]}" muted loop playsinline></video><video id="vb" src="media/{vids[1]}" muted loop playsinline></video></div>'
            '<div class="bar"><span class="lbl">turntable</span><button id="ba">NEW head</button><button id="bb">CURRENT jade_down</button>'
            '<span class="note" style="margin-left:10px">press <b>V</b> to switch, space to play/pause</span></div>')
like_ctx = FACTS.get('likeness_ctx', '')
c1 = card('mh_likeness', 'MakeHuman-base head: does it read as Jade?', like_ctx,
          turn + f'<img class="sheet" src="media/{m_close}?v={V}" onclick="zoom(this)" alt="close-ups">'
          f'<img class="sheet" src="media/{m_views}?v={V}" onclick="zoom(this)" alt="views">'
          f'<p class="note">Edge loops (the reason for starting from MakeHuman): rings round each eye and the mouth, carried over from the artist mesh.</p>'
          f'<img class="sheet" src="media/{m_wire}?v={V}" onclick="zoom(this)" alt="wireframe">'
          f'<p class="note">Faceit, run headless on this head: {nkeys} shape keys (52 ARKit + 21 phonemes + 12 tongue). Blink, smile, jaw, visemes A E I O U M F, brows, gaze:</p>'
          f'<img class="sheet" src="media/{m_expr}?v={V}" onclick="zoom(this)" alt="expressions">'
          + FACTS.get('details', ''),
          FACTS.get('like_opts', ['Yes, it reads as her: polish this head (list under "What is left") and put it in a Godot test shot',
                                  'Close, but push it further towards the anime refs: smaller nose and mouth, softer jaw',
                                  'Close, but keep it nearer the current jade_down face', 'No: fall back to Instant Meshes -f 1500']),
          FACTS.get('like_rec', 0))
c2 = card('mh_cast', 'Repeat this for Max and Charlie?', FACTS.get('cast_ctx', ''), '',
          ['After Jade\'s head is polished and approved in a Godot test shot', 'Now, in parallel with Jade\'s polish', 'Not yet'], FACTS.get('cast_rec', 0))
Q = {cid: {'title': t, 'opts': o} for cid, t, o in cards}
page = f'''<!DOCTYPE html><html><head><meta charset="utf-8"><title>Face route B: MakeHuman-base head</title>
{style}</head><body>
<header><h1>Face route B: MakeHuman head shaped to Jade</h1><span class="ver">page {V}</span><span class="count" id="count"></span>
<button class="primary" onclick="exportAnswers()">Copy my answers</button></header>
<main><p class="note">2026-12-03. Open questions only, newest first. Pick an option or write a note, then "Copy my answers" and paste into the chat.
Local page, nothing published, nothing in the game swapped. Spent $0. (Earlier cards here are answered: route B; remesh pick = MakeHuman head first, see docs/decisions.md.)</p>
{c1}
{c2}
<div id="out"><b>Paste this into the chat:</b><textarea id="outText" readonly></textarea><div><button class="primary" onclick="copyOut()">Copy to clipboard</button> <button onclick="document.getElementById('out').style.display='none'">Close</button> <span id="copied" class="note"></span></div></div>
</main>
<script src="../_lib/abswitch.js?v={V}"></script>
<script>
const V='{V}'; const Q={json.dumps(Q)};
const va=document.getElementById('va'), vb=document.getElementById('vb');
if(va&&vb){{const ab=ABSwitch.create({{stage:document.getElementById('stage'),version:V}}); ab.add(va,'NEW MakeHuman-base head'); ab.add(vb,'CURRENT jade_down'); ab.start(va);
  const ba=document.getElementById('ba'), bb=document.getElementById('bb');
  ab.onchange=el=>{{ba.setAttribute('aria-pressed',el===va); bb.setAttribute('aria-pressed',el===vb);}};
  ba.onclick=()=>ab.show(va); bb.onclick=()=>ab.show(vb); ab.bindKeys(()=>ab.show(ab.cur===va?vb:va)); va.play();}}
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
(PAGE / 'index.html').write_text(page); print('wrote', V, [m_views, m_close, m_wire, m_expr] + vids)
