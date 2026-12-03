# free_mocap: build docs/pages/mocap_free_local/index.html (open decisions only, newest first) from bakeoff/free_mocap/page/cards.json;
# media mp4s are HARD LINKS of render/*.mp4 into the page's media/ (gitignored *.mp4).
#   .venv/bin/python bakeoff/free_mocap/tools/build_page.py VERSION
# cards.json: [{"id", "t" (tag), "title", "ctx" (html), "vids": [[render name, label], ...], "opts": [...], "rec": index, "more" (html, optional)}]
import json, os, sys, html
H = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); VS = os.path.normpath(f'{H}/../..'); PG = f'{VS}/docs/pages/mocap_free_local'
V = sys.argv[1]; C = json.load(open(f'{H}/page/cards.json')); os.makedirs(f'{PG}/media', exist_ok=True)
CSS = open(f'{VS}/docs/pages/godot_drop_local/index.html').read().split('<style>')[1].split('</style>')[0]
CSS += '\n  .stage { width:1200px; aspect-ratio:auto; min-height:300px; } .stage video { width:100%; height:auto; }\n'
cards = []
for c in C:
    for k, _ in c['vids']:
        src = f'{H}/render/{k}.mp4'; dst = f'{PG}/media/{k}.mp4'
        if os.path.exists(dst): os.remove(dst)
        os.link(src, dst)
    vb = ''.join(f'<button data-v="{i}">{html.escape(l)}</button>' for i, (_, l) in enumerate(c['vids']))
    opts = ''.join(f'<label><input type="radio" name="{c["id"]}" value="{i}"> {html.escape(o)}' + ('<span class="rec">suggested</span>' if i == c.get('rec') else '') + '</label>'
                   for i, o in enumerate(c['opts']))
    st = ('<div class="bar"><span class="lbl">version</span>' + vb + '<span class="lbl" style="margin-left:14px">speed</span><button data-r="1">1x</button><button data-r="0.5">0.5x</button><button data-r="0.25">0.25x</button></div><div class="stage"></div>') if c['vids'] else ''
    more = f'<details class="more"><summary>details</summary>{c["more"]}</details>' if c.get('more') else ''
    cards.append(f'<div class="card" id="{c["id"]}"><h3><span class="t">{html.escape(c["t"])}</span> {html.escape(c["title"])}</h3><p class="ctx">{c["ctx"]}</p>{st}'
                 f'<div class="opts">{opts}</div><textarea placeholder="Notes (optional)" data-id="{c["id"]}"></textarea>{more}</div>')
Q = {c['id']: {'title': c['title'], 'opts': c['opts'], 'vids': c['vids']} for c in C}
intro = open(f'{H}/page/intro.html').read() if os.path.exists(f'{H}/page/intro.html') else ''
page = f'''<!DOCTYPE html><html><head><meta charset="utf-8"><title>Vibesong: free mocap look test</title>
<style>{CSS}</style></head><body>
<header>
  <h1>Vibesong: free mocap, how does it look?</h1>
  <span class="ver">page {V}</span>
  <span class="count" id="count"></span>
  <button class="primary" onclick="exportAnswers()">Copy my answers</button>
</header>
<main>
{intro}
{''.join(cards)}
</main>
<div id="zoom" onclick="this.style.display='none'"><img alt=""></div>
<div id="out"><b>Paste this into the chat:</b><textarea id="outText"></textarea><div><button onclick="copyOut()">Copy</button> <span id="copied" class="note"></span> <button onclick="document.getElementById('out').style.display='none'">Close</button></div></div>
<script src="../_lib/abswitch.js?v={V}"></script>
<script>
const V='{V}';
const Q={json.dumps(Q)};
const ids=Object.keys(Q);
let active=null;
for(const id of ids){{
  const card=document.getElementById(id), q=Q[id]; if(!q.vids.length)continue;
  const ab=ABSwitch.create({{stage:card.querySelector('.stage'),version:V}}); const vs=[]; let ia=0, rate=1;
  const ctl={{next:()=>go((ia+1)%vs.length),toggle:()=>ab.toggle()}};
  q.vids.forEach(([k,l])=>{{const v=document.createElement('video'); v.controls=true; v.loop=true; v.muted=true; v.setAttribute('src','media/'+k+'.mp4?v='+V); ab.add(v,l); vs.push(v);
    v.addEventListener('play',()=>{{if(v.playbackRate!==rate)v.playbackRate=rate; active=ctl;}});}});
  ab.start(vs[0]);
  const btn=card.querySelectorAll('button[data-v]');
  function go(i){{ia=i; ab.show(vs[i],{{keep:false,play:true}}); btn.forEach((b,k)=>b.setAttribute('aria-pressed',k===i)); active=ctl;}}
  btn.forEach((b,i)=>b.onclick=()=>go(i)); btn.forEach((b,k)=>b.setAttribute('aria-pressed',k===0));
  const rb=card.querySelectorAll('button[data-r]');
  rb.forEach(b=>b.onclick=()=>{{rate=+b.dataset.r; for(const v of vs)v.playbackRate=rate; rb.forEach(x=>x.setAttribute('aria-pressed',x===b));}}); rb[0].setAttribute('aria-pressed',true);
  card.querySelector('.stage').addEventListener('click',()=>{{active=ctl;}});
  if(!active)active=ctl;
}}
document.addEventListener('keydown',e=>{{if(!active||e.repeat||e.ctrlKey||e.metaKey||e.altKey||/TEXTAREA|INPUT|SELECT/.test(e.target.tagName))return;
  if(e.key==='v'||e.key==='V'){{active.next(); e.preventDefault();}} else if(e.key===' '&&!/BUTTON|VIDEO/.test(e.target.tagName)){{active.toggle(); e.preventDefault();}}}});
const KEY='vibesong-mocap-free-'+V;
let state=JSON.parse(localStorage.getItem(KEY)||'{{}}');
for(const k of Object.keys(state))if(!Q[k])delete state[k];
const answered=id=>{{const s=state[id]||{{}}; return s.choice!==undefined||(s.note||'').trim();}};
const mark=()=>{{let n=0; for(const id of ids){{const a=!!answered(id); document.getElementById(id).classList.toggle('answered',a); n+=a;}} document.getElementById('count').textContent=n+' of '+ids.length+' answered';}};
const save=()=>{{localStorage.setItem(KEY,JSON.stringify(state)); mark();}};
for(const id of ids){{const card=document.getElementById(id), s=state[id]||{{}};
  if(s.choice!==undefined){{const r=card.querySelector('input[type=radio][value="'+s.choice+'"]'); if(r)r.checked=true;}}
  card.querySelector('textarea[data-id]').value=s.note||'';
  card.addEventListener('change',e=>{{if(e.target.type==='radio'){{(state[id]||={{}}).choice=+e.target.value; save();}}}});
  card.addEventListener('input',e=>{{if(e.target.tagName==='TEXTAREA'){{(state[id]||={{}}).note=e.target.value; save();}}}});}}
mark();
function copyText(t,done){{const fb=()=>{{const ta=document.createElement('textarea'); ta.value=t; document.body.appendChild(ta); ta.select(); try{{document.execCommand('copy');}}catch(e){{}} ta.remove(); done();}};
  if(navigator.clipboard&&navigator.clipboard.writeText)navigator.clipboard.writeText(t).then(done,fb); else fb();}}
function exportAnswers(){{
  const lines=['Decisions (docs/pages/mocap_free_local, page '+V+'):'];
  for(const id of ids){{const s=state[id]||{{}}, note=(s.note||'').trim();
    const ans=s.choice!==undefined?Q[id].opts[s.choice]:(note?'(no option picked)':'(not answered)');
    lines.push('- '+Q[id].title+': '+ans+(note?' — '+note.replace(/\\n+/g,' / '):''));}}
  document.getElementById('outText').value=lines.join('\\n'); document.getElementById('out').style.display='flex'; document.getElementById('copied').textContent='';
}}
function copyOut(){{const t=document.getElementById('outText'); t.select(); copyText(t.value,()=>document.getElementById('copied').textContent='Copied.');}}
</script></body></html>'''
open(f'{PG}/index.html', 'w').write(page); print('PAGE', f'{PG}/index.html', V, len(C), 'cards')
