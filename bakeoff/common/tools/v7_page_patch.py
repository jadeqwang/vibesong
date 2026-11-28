#!/usr/bin/env python3
"""(v7, 2026-11-28) additive "v7 = new default" patch for the local review pages, A/B v6 vs v7 via docs/pages/_lib/abswitch.js.
usage: v7_page_patch.py engine|godot
engine: docs/pages/bakeoff_engine_local/index.html VER 2026-11-28eg11 -> 2026-11-28eg12 (every *_<VER>.* asset re-linked, hard links);
        main stage gets "egltf8" = engine v7 as the default; section "v7" on top: A/B v6 vs v7 (trio, show, Max/Charlie fretting hand).
godot : docs/pages/bakeoff_local/index.html VER 2026-11-28bk8 -> 2026-11-28bk9; main stage gets "godot7" (default) + "eng7";
        E toggles Godot v7 / engine v7; section "v7" on top: A/B Godot v6 vs Godot v7.
Backups index.html.pre_<NEW>.bak. QA tables from engine/out/dev/v7/*.md (written by the v7 QA runs)."""
import pathlib, shutil, sys, os, json
R = pathlib.Path(__file__).resolve().parents[3]
kind = sys.argv[1]
E = R / 'engine/out/dev'; G = R / 'bakeoff/godot/out'; V7 = E / 'v7'


def md2html(md):
    rows = [l for l in md.splitlines() if l.startswith('|') and not l.startswith('|---')]
    out = ['<div class="tw"><table>']
    for i, l in enumerate(rows):
        cells = [c.strip().replace('**', '') for c in l.strip('|').split('|')]
        tag = 'th' if i == 0 else 'td'
        def col(c):
            for w, cl in (('FAIL', 'f'), ('WARN', 'w')):
                if w in c: return c.replace(w, f'<b class="{cl}">{w}</b>')
            return c.replace('PASS', '<span class="p">PASS</span>')
        out.append('<tr>' + ''.join(f'<{tag}>{col(c)}</{tag}>' for c in cells) + '</tr>')
    return '\n'.join(out + ['</table></div>'])


def rd(p): return p.read_text() if p.exists() else f'(missing {p.relative_to(R)})'


if kind == 'engine':
    P = R / 'docs/pages/bakeoff_engine_local'; OLD, NEW = '2026-11-28eg11', '2026-11-28eg12'
    vids = {('trio', 'v6'): P / f'trio_egltf7_{OLD}.mp4', ('trio', 'v7'): E / 'engine_gltf/clips/trio_v7.mp4',
            ('show', 'v6'): P / f'show_egltf7_{OLD}.mp4', ('show', 'v7'): E / 'engine_gltf/clips/show_v7.mp4'}
    for h in ('max', 'charlie'):
        vids[(f'{h}_face', 'v6')] = E / f'fret_hold/clips/base_{h}_face.mp4'
        vids[(f'{h}_face', 'v7')] = V7 / f'clips/v7_{h}_face.mp4'
    suf = lambda k, ab: f'v7ab_{k}_{ab}_{NEW}.mp4'
    qa_main = V7 / 'cmp_engine_page.md'; qa_fret = R / 'bakeoff/qa/out/fret_engine_v7.md'
    flag = '<code>render.js --gltf v7</code> (or <code>GV=v7 tools/gltf_cast/render.sh &lt;tag&gt;</code>, URL <code>?gltf=v7</code>)'
    who = 'engine'
else:
    P = R / 'docs/pages/bakeoff_local'; OLD, NEW = '2026-11-28bk8', '2026-11-28bk9'
    vids = {('trio', 'v6'): G / 'v6/trio.mp4', ('trio', 'v7'): G / 'v7/trio.mp4', ('show', 'v6'): G / 'v6/show.mp4', ('show', 'v7'): G / 'v7/show.mp4'}
    for h in ('max', 'charlie'):
        for v in ('face', 'player'):
            vids[(f'{h}_{v}', 'v6')] = G / f'fret/clips/base_fret_{h}_{v}_0.42.mp4'
            vids[(f'{h}_{v}', 'v7')] = G / f'fret/clips/v7_fret_{h}_{v}_0.42.mp4'
    suf = lambda k, ab: f'v7ab_{k}_{ab}_bk9.mp4'
    qa_main = V7 / 'cmp_godot_page.md'; qa_fret = R / 'bakeoff/qa/out/fret_godot_v7.md'
    flag = '<code>./render.sh &lt;tag&gt;</code> with GARGS unset (preset <code>v7</code> in <code>bakeoff/godot/presets.json</code>)'
    who = 'Godot'

IDX = P / 'index.html'; s = IDX.read_text()
if NEW in s: sys.exit('already patched')
assert OLD in s, 'page is not at ' + OLD
bak = P / f'index.html.pre_{NEW}.bak'
if not bak.exists(): shutil.copy2(IDX, bak)
if kind == 'engine':   # page convention: assets carry the VER in their names
    for f in list(P.iterdir()):
        if OLD in f.name and not f.name.endswith('.bak'):
            t = P / f.name.replace(OLD, NEW)
            if not t.exists(): os.link(f, t)
keys = []
for (k, ab), src in vids.items():
    if not src.exists(): print('MISSING', src); continue
    shutil.copy2(src, P / suf(k, ab))
    if k not in keys: keys.append(k)
for k in list(keys):
    if not all((P / suf(k, ab)).exists() for ab in ('v6', 'v7')): keys.remove(k)

# ---- main stage: v7 button, default
s = s.replace(OLD, NEW)
if kind == 'engine':
    shutil.copy2(E / 'engine_gltf/clips/show_v7.mp4', P / f'show_egltf8_{NEW}.mp4'); shutil.copy2(E / 'engine_gltf/clips/trio_v7.mp4', P / f'trio_egltf8_{NEW}.mp4')
    lab = 'engine + glTF v7 (DEFAULT: v6 + carriage vB2 + held A5 chord; --gltf v7)'
    a = '--gltf v6 --strap v2)</button></div>'; assert s.count(a) == 1; s = s.replace(a, a[:-6] + f'<button data-ver="egltf8">{lab}</button></div>')
    a = 'const LAB={'; s = s.replace(a, a + f'"egltf8": {json.dumps(lab)}, ', 1)
    a = '"egltf7"];'; assert s.count(a) == 1; s = s.replace(a, '"egltf7", "egltf8"];')
    a = "let view='trio',ver='egltf7';"; assert s.count(a) == 1; s = s.replace(a, "let view='trio',ver='egltf8';")
else:
    for cam in ('show', 'trio'):
        shutil.copy2(G / f'v7/{cam}.mp4', P / f'{cam}_godot7_v7.mp4'); shutil.copy2(E / f'engine_gltf/clips/{cam}_v7.mp4', P / f'{cam}_eng7_v7.mp4')
    a = '<button data-ver="godot6">'; assert s.count(a) == 1
    s = s.replace(a, '<button data-ver="godot7">Godot v7 (DEFAULT: v6 + carriage vB2 + held A5 chord)</button><button data-ver="eng7">engine v7 (--gltf v7)</button>' + a)
    a = "const LAB={"; s = s.replace(a, a + "godot7:'Godot v7',eng7:'engine v7 (our three.js engine)',", 1)
    a = "const SUF={"; s = s.replace(a, a + "godot7:'v7',eng7:'v7',", 1)
    a = "for(const r of ['godot6',"; assert s.count(a) == 1; s = s.replace(a, "for(const r of ['godot7','eng7','godot6',")
    a = "let view='trio',ver='godot6';"; assert s.count(a) == 1; s = s.replace(a, "let view='trio',ver='godot7';")
    a = "{godot6:'eng6',"; assert s.count(a) == 1; s = s.replace(a, "{godot7:'eng7',eng7:'godot6',godot6:'eng6',")
    a = "godotpix:'godot6'}[ver]"; assert s.count(a) == 1; s = s.replace(a, "godotpix:'godot7'}[ver]")
    a = "go(view,ver==='godot6'?'eng6':'godot6');"; assert s.count(a) == 2
    s = s.replace(a, "go(view,{godot7:'eng7',eng7:'godot7',godot6:'eng6',eng6:'godot6'}[ver]||'godot7');")
    a = '<button id="abEG">engine v6 &#8644; Godot v6</button>'; assert s.count(a) == 1
    s = s.replace(a, '<button id="abEG">engine &#8644; Godot (v7, or v6 when a v6 button is on)</button>')

LAB = {'trio': 'trio camera', 'show': 'show camera', 'max_face': 'Max fretting hand, front', 'charlie_face': 'Charlie fretting hand, front',
       'max_player': "Max fretting hand, player's view", 'charlie_player': "Charlie fretting hand, player's view"}
order = [k for k in ('trio', 'show', 'max_face', 'charlie_face', 'max_player', 'charlie_player') if k in keys]
vsrc = {k: {ab: suf(k, ab) for ab in ('v6', 'v7')} for k in order}
notes = rd(V7 / f'notes_{kind}.html')
sec = f'''<h2 id="v7">v7, the new default: v6 + carriage vB2 + held A5 chord ({who}, {flag}, new {NEW[:10]})</h2>
<p>Jade's picks (2026-11-28): the <b>vB2 player carriage</b> (upper-body sway from the Veo duo, with Charlie's hunch removed) and the
<b>held A5 power chord</b> for both guitarists are now the default. v7 is v6 plus both of them. The older versions still render with their own flags.</p>
<div class="bar"><span>clip</span>{''.join(f'<button data-v7k="{k}">{LAB[k]}</button>' for k in order)}</div>
<div class="bar"><span>A/B</span><button data-v7ab="v6">v6</button><button data-v7ab="v7">v7 (new default)</button><span style="min-width:0">or press <b>A</b>; same playhead</span></div>
<div class="stage" id="stage_v7"></div>
<script>
(function(){{const st=document.getElementById('stage_v7');const abV=ABSwitch.create({{stage:st,version:VER}});const S={json.dumps(vsrc)};const L={json.dumps(LAB)};const VV={{}};
for(const k in S)for(const ab of ['v6','v7']){{const el=document.createElement('video');el.src=S[k][ab]+'?v='+VER;el.controls=true;el.loop=true;el.preload='auto';st.appendChild(el);VV[k+'|'+ab]=el;abV.add(el,L[k]+' · {who} '+ab);}}
let k7='{order[0]}',a7='v7';abV.start(VV[k7+'|'+a7]);
const sy=()=>{{document.querySelectorAll('[data-v7k]').forEach(b=>b.setAttribute('aria-pressed',b.dataset.v7k===k7));document.querySelectorAll('[data-v7ab]').forEach(b=>b.setAttribute('aria-pressed',b.dataset.v7ab===a7));}};sy();
const g=(k,ab)=>{{k7=k;a7=ab;sy();abV.show(VV[k+'|'+ab]);}};
document.querySelectorAll('[data-v7k]').forEach(b=>b.onclick=()=>g(b.dataset.v7k,a7));document.querySelectorAll('[data-v7ab]').forEach(b=>b.onclick=()=>g(k7,b.dataset.v7ab));
document.addEventListener('keydown',e=>{{if((e.key==='a'||e.key==='A')&&!e.target.closest('input,textarea'))g(k7,a7==='v7'?'v6':'v7');}});}})();
</script>
{notes}
<h3>QA: v6, fret hold only, carriage only, v7 ({who}; arm, fretting-hand and strap rows)</h3>
{md2html(rd(qa_main))}
<h3>QA: fretting hand (bakeoff/qa/fret_qa.py)</h3>
{md2html(rd(qa_fret))}
'''
i = s.index('<h2'); s = s[:i] + sec + s[i:]
IDX.write_text(s); print('patched', IDX, NEW, 'clips', order)
