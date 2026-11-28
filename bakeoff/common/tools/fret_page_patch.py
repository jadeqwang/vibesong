#!/usr/bin/env python3
"""(fret_hold) additive "fretting hand" section on the local review pages, before/after via docs/pages/_lib/abswitch.js.
usage: fret_page_patch.py godot|engine
godot : docs/pages/bakeoff_local/index.html   VER 2026-11-27bk7 -> 2026-11-28bk8 (files fret_*_bk8.*, src ?v=VER)
engine: docs/pages/bakeoff_engine_local/index.html VER 2026-11-27eg10 -> 2026-11-28eg11 (page convention: every *_<VER>.* asset is
        re-linked under the new VER name, hard links, so the main stage keeps working)
Backups: index.html.pre_<NEW>.bak. The section is inserted above the newest existing section; nothing else changes (defaults kept)."""
import pathlib, shutil, sys, os, json, subprocess
R = pathlib.Path(__file__).resolve().parents[3]
kind = sys.argv[1]
if kind == 'godot':
    P = R / 'docs/pages/bakeoff_local'; OLD, NEW = '2026-11-27bk7', '2026-11-28bk8'
    G = R / 'bakeoff/godot/out'
    vids = {('trio', 'before'): G / 'v6/trio.mp4', ('trio', 'after'): G / 'v7fret/trio.mp4', ('show', 'before'): G / 'v6/show.mp4', ('show', 'after'): G / 'v7fret/show.mp4'}
    for h in ('max', 'charlie'):
        for v in ('face', 'player'):
            for ba, tg in (('before', 'base'), ('after', 'hold')):
                vids[(f'{h}_{v}', ba)] = G / f'fret/clips/{tg}_fret_{h}_{v}_0.42.mp4'
    sheet = G / 'fret/sheet_godot_final.jpg'; qa = R / 'bakeoff/qa/out/fret_godot.md'
    anchor = '<h2>v6: real-mocap walk + strap on the body, Godot port of engine v6 (new, 2026-11-27)</h2>'
    flag = '<code>--fret hold</code> (Godot user arg, e.g. <code>GARGS="--guitar natural --walk real --strap v2 --spread engine --fret hold" ./render.sh</code>)'
    suf = lambda k, ba, ext: f'fret_{k}_{ba}_bk8.{ext}'
    who = 'Godot'
else:
    P = R / 'docs/pages/bakeoff_engine_local'; OLD, NEW = '2026-11-27eg10', '2026-11-28eg11'
    E = R / 'engine/out/dev'
    vids = {('trio', 'before'): P / f'trio_egltf7_{OLD}.mp4', ('trio', 'after'): E / 'engine_gltf/clips/trio_fret1.mp4',
            ('show', 'before'): P / f'show_egltf7_{OLD}.mp4', ('show', 'after'): E / 'engine_gltf/clips/show_fret1.mp4'}
    for h in ('max', 'charlie'):
        for ba, tg in (('before', 'base'), ('after', 'hold')):
            vids[(f'{h}_face', ba)] = E / f'fret_hold/clips/{tg}_{h}_face.mp4'
    sheet = E / 'fret_hold/sheet_engine.jpg'; qa = R / 'bakeoff/qa/out/fret_engine.md'
    anchor = None
    flag = '<code>?fret=hold</code> / <code>render.js --fret hold</code> (with <code>--gltf v6 --strap v2</code>)'
    suf = lambda k, ba, ext: f'fret_{k}_{ba}_{NEW}.{ext}'
    who = 'engine'
IDX = P / 'index.html'; s = IDX.read_text()
if NEW in s: sys.exit('already patched')
bak = P / f'index.html.pre_{NEW}.bak'
if not bak.exists(): shutil.copy2(IDX, bak)
if kind == 'engine':   # page convention: assets carry the VER in their names
    for f in list(P.iterdir()):
        if OLD in f.name and not f.name.endswith('.bak'):
            t = P / f.name.replace(OLD, NEW)
            if not t.exists(): os.link(f, t)
keys = []
for (k, ba), src in vids.items():
    if not src.exists(): print('MISSING', src); continue
    shutil.copy2(src, P / suf(k, ba, 'mp4'))
    if k not in keys: keys.append(k)
shutil.copy2(sheet, P / suf('sheet', 'ba', 'jpg'))
for h in ('max', 'charlie'):
    for g in sorted((R / 'bakeoff/common/fret').glob(f'solve_{h}_*_A5.png')): shutil.copy2(g, P / suf(f'solve_{h}', 'A5', 'png'))
qa_md = qa.read_text() if qa.exists() else ''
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
LAB = {'trio': 'trio camera', 'show': 'show camera', 'max_face': 'Max hand, front', 'charlie_face': 'Charlie hand, front', 'max_player': "Max hand, player's view", 'charlie_player': "Charlie hand, player's view"}
order = [k for k in ('max_face', 'charlie_face', 'max_player', 'charlie_player', 'trio', 'show') if k in keys]
vsrc = {k: {ba: suf(k, ba, 'mp4') for ba in ('before', 'after')} for k in order}
sec = f'''<h2 id="fret">Fretting hand: one static chord held on the neck ({who}, {flag}, new {NEW[:10]})</h2>
<p>Jade: "the strumming hand is fine, the other one is funny", and it is fine to hold one fret position for the whole shot.
Now each guitarist holds <b>one chord shape</b>, fixed to the guitar neck for the whole shot: no chord changes and no timing.
Both play the same <b>A5 two-finger power chord</b>: index on the low E string behind the 5th fret, ring finger on the A string behind the 7th fret.
The thumb is behind the neck, and the middle and little fingers stay loosely curled. Without the flag, the page and runtime look as before.</p>
<div class="bar"><span>clip</span>{''.join(f'<button data-fk="{k}">{LAB[k]}</button>' for k in order)}</div>
<div class="bar"><span>A/B</span><button data-fba="before">before (old moving fretting hand)</button><button data-fba="after">after (static A5)</button><span style="min-width:0">or press <b>F</b>; same playhead</span></div>
<div class="stage" id="stage_fret"></div>
<script>
(function(){{const st=document.getElementById('stage_fret');const abF=ABSwitch.create({{stage:st,version:VER}});const S={json.dumps(vsrc)};const L={json.dumps(LAB)};const VF={{}};
for(const k in S)for(const ba of ['before','after']){{const el=document.createElement('video');el.src=S[k][ba]+'?v='+VER;el.controls=true;el.loop=true;el.preload='auto';st.appendChild(el);VF[k+'|'+ba]=el;abF.add(el,L[k]+' · '+ba);}}
let fk='{order[0]}',fba='after';abF.start(VF[fk+'|'+fba]);
const sy=()=>{{document.querySelectorAll('[data-fk]').forEach(b=>b.setAttribute('aria-pressed',b.dataset.fk===fk));document.querySelectorAll('[data-fba]').forEach(b=>b.setAttribute('aria-pressed',b.dataset.fba===fba));}};sy();
const g=(k,ba)=>{{fk=k;fba=ba;sy();abF.show(VF[k+'|'+ba]);}};
document.querySelectorAll('[data-fk]').forEach(b=>b.onclick=()=>g(b.dataset.fk,fba));document.querySelectorAll('[data-fba]').forEach(b=>b.onclick=()=>g(fk,b.dataset.fba));
document.addEventListener('keydown',e=>{{if((e.key==='f'||e.key==='F')&&!e.target.closest('input,textarea'))g(fk,fba==='after'?'before':'after');}});}})();
</script>
<img src="{suf('sheet', 'ba', 'jpg')}?v={NEW}" alt="Fretting-hand stills, before and after, Max and Charlie, several camera angles">
<p>Stills at 83.0 s: each pair is before, then after. Rows are Max and Charlie, seen from the front, from the player's eyes, from under the neck and from above.</p>
<h3>How it is built (reusable, not hero-specific)</h3>
<ul>
<li><b>The guitar is measured from its own model.</b> <code>bakeoff/common/tools/fret_geom.py</code> reads the Strat and acoustic GLBs and writes <code>bakeoff/common/fret/guitars.json</code>: the string positions, the nut and the bridge (scale length 64.8 and 64.5 cm), and the fretboard and neck size. The models have no fret wires, so frets are placed by equal temperament.</li>
<li><b>Chords are data.</b> <code>chords.json</code> maps each finger to a string and a fret (A5, A5_3, D5, E5, G, Em, C, D, A). <code>cast.json</code> picks the guitar and chord for each character.</li>
<li><b>The pose is solved on the skinned mesh.</b> <code>fret_solve.py</code> skins the hand from the character GLB and solves the hand pose, finger joints, thumb and elbow swivel together, using scipy least squares. Its targets:
  <ul><li>the pad of each pressing finger sits on its string, just behind the fret, with the last finger joint pointing steeply down onto the board</li>
  <li>no hand vertex is inside the neck, and the palm stays at least 5 mm clear</li>
  <li>the other skin stays above the strings</li>
  <li>the thumb pad rests on the back of the neck</li>
  <li>the knuckles sit at or below the fretboard, just under its treble edge</li>
  <li>the wrist bend against the forearm stays in the relaxed band, checked over all shoulder positions in the shot</li></ul>
  The result goes to <code>pose_&lt;char&gt;_&lt;guitar&gt;_&lt;chord&gt;.json</code>. Godot (<code>scripts/fret_hold.gd</code>) and the engine (<code>cast_gltf_fret.js</code>) both read that file. Each frame, the wrist goes to the same point on the guitar through arm IK, the hand gets the same rotation relative to the guitar, and the fingers get the same joint angles.</li>
<li><b>QA</b> (<code>bakeoff/qa/fret_qa.py</code>, from the dump's hand-skin sample points) measures, every frame: fingertip to string, hand inside the neck, palm gap, thumb behind the neck, wrist bend, and how still the hand stays on the neck. "Before" is scored against the same A5 targets.</li>
</ul>
<h3>The fused fingers limit how good this can look</h3>
<p>The auto-rig's finger bones are short and sit <b>between</b> the mesh fingers, and their skin weights blend neighbouring bones. Charlie's ring finger mostly follows the pinky bones; the tip of Max's thumb follows the index bone; Max's index finger owns no middle or tip bone at all. Bending a finger therefore stretches the skin a lot: a gentle curl of every finger stretches the mesh edges by up to 40 % (95th percentile). The fingers are also thick (about 15 mm across).
So the solver works on the mesh, not the bones, and some things are not possible on these hands. Two fingers cannot sit on neighbouring strings at the same fret, so the three-finger A5 and the open G failed. Open chords (C, D) came out as flat, straight fingers fanned across the board. That is why Charlie also plays the two-finger power chord. Up close, the fingers still bend like mittens. Fixing that needs a rig or weight pass on the hands, which was not in scope this round.</p>
<details><summary>Solver views (mesh hand on the neck model; red = targets, blue = solved contact points)</summary>
<img src="{suf('solve_max', 'A5', 'png')}?v={NEW}" alt="solver views, Max A5"><img src="{suf('solve_charlie', 'A5', 'png')}?v={NEW}" alt="solver views, Charlie A5"></details>
<h3>QA: fretting hand, before and after ({who})</h3>
{md2html(qa_md)}
'''
s = s.replace(OLD, NEW)
if anchor is None:
    i = s.index('<h2'); s = s[:i] + sec + s[i:]
else:
    assert s.count(anchor) == 1; s = s.replace(anchor, sec + anchor)
IDX.write_text(s); print('patched', IDX, NEW, 'clips', order)
