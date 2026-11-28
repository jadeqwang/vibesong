#!/usr/bin/env python3
"""(godot_v6) additive patch of docs/pages/bakeoff_local/index.html: page VER 2026-11-27bk7, new default version "Godot v6"
(real-mocap walk + strap v2), engine v6 clips beside it with an A/B button, v6 section (notes, QA table, stills).
Inputs: bakeoff/godot/out/v6/{show,trio}.mp4, docs/pages/bakeoff_engine_local/{show,trio}_egltf7_2026-11-27eg10.mp4,
bakeoff/godot/out/v6/page/{v6_sheet.jpg, v6_ab.jpg, qa_table.html}. Backup: index.html.pre_2026-11-27bk7.bak. Idempotent guard."""
import pathlib, shutil, sys
R = pathlib.Path(__file__).resolve().parents[2]
P = R / 'docs/pages/bakeoff_local'; IDX = P / 'index.html'; OLD, NEW = '2026-11-27bk6', '2026-11-27bk7'
G = R / 'bakeoff/godot/out/v6'; E = R / 'docs/pages/bakeoff_engine_local'
s = IDX.read_text()
if NEW in s: sys.exit('already patched')
bak = P / f'index.html.pre_{NEW}.bak'
if not bak.exists(): shutil.copy2(IDX, bak)
for v in ('show', 'trio'):
    shutil.copy2(G / f'{v}_540.mp4' if (G / f'{v}_540.mp4').exists() else G / f'{v}.mp4', P / f'{v}_godot6_v6.mp4')
    shutil.copy2(E / f'{v}_egltf7_2026-11-27eg10.mp4', P / f'{v}_eng6_v6.mp4')
for f in ('v6_sheet.jpg', 'v6_ab.jpg', 'v6_strap.jpg', 'crop_85.jpg'):
    if (G / 'page' / f).exists(): shutil.copy2(G / 'page' / f, P / f)
s = s.replace(OLD, NEW)

def rep(a, b):
    global s
    assert s.count(a) == 1, a[:80]
    s = s.replace(a, b)

rep('<div class="bar"><span>version</span>',
    '<div class="bar"><span>version</span><button data-ver="godot6">Godot v6 (real walk + strap v2)</button><button data-ver="eng6">engine v6 (--gltf v6 --strap v2)</button>')
rep('<div class="stage" id="stage"></div>',
    '<div class="bar"><span>A/B</span><button id="abEG">engine v6 &#8644; Godot v6</button><span style="min-width:0">or press <b>E</b>; same camera, same playhead</span></div>\n<div class="stage" id="stage"></div>')
rep("const LAB={cur:", "const LAB={godot6:'Godot v6',eng6:'engine v6 (our three.js engine)',cur:")
rep("const SUF={godot3:'v3',", "const SUF={godot6:'v6',eng6:'v6',godot3:'v3',")
rep("for(const r of ['cur','r15v2','godot','godot3','godot4','godot5','godotpix'])", "for(const r of ['godot6','eng6','cur','r15v2','godot','godot3','godot4','godot5','godotpix'])")
rep("let view='trio',ver='godot5';", "let view='trio',ver='godot6';")
rep("ab.bindKeys(()=>go(view,{cur:'r15v2',", "ab.bindKeys(()=>go(view,{godot6:'eng6',eng6:'cur',cur:'r15v2',")
rep("godotpix:'cur'}[ver]));", "godotpix:'godot6'}[ver]));\ndocument.getElementById('abEG').onclick=()=>go(view,ver==='godot6'?'eng6':'godot6');\ndocument.addEventListener('keydown',e=>{if((e.key==='e'||e.key==='E')&&!e.target.closest('input,textarea'))go(view,ver==='godot6'?'eng6':'godot6');});")
qa = (G / 'page' / 'qa_table.html').read_text() if (G / 'page' / 'qa_table.html').exists() else ''
sec = f'''<h2>v6: real-mocap walk + strap on the body, Godot port of engine v6 (new, 2026-11-27)</h2>
<p>Jade asked to see engine v6 in Godot. <b>Godot v6</b> is now the default above; <b>engine v6</b> is the clip from the engine page (eg10). The <b>A/B</b> button (or <b>E</b>) flips between the two with the same camera and playhead.
Godot flags: <code>--guitar natural --walk real --strap v2 --spread engine</code>. Without them Godot renders v5 as before.</p>
<ul>
<li><b>Same assets as engine v6:</b> the v6 characters (Max/Charlie jacket and shirt "wings" fix, Charlie's P13c hair, Jade's jacket fix) and the same baked clips. Max and Charlie walk on the real 100STYLE "Monk" mocap (<code>*_walkreal</code> clips and timemaps). As in the engine, each clip is placed in the world with no root fit, and the formation spread applies to Jade only.</li>
<li><b>Strap v2, done the Godot way:</b> each pose, the torso is skinned with <code>MeshInstance3D.bake_mesh_from_current_skeleton_pose()</code>. "Outermost skin along a ray" is answered by a <code>TriangleMesh</code> ray bundle, both in C++. The strap's path matches the engine's: over the shoulder, a helix across the back, then a straight, taut span to each strap button. It is pushed out of the skin only where it touches the body, and its edges follow the body across its width. Tan colour, 4.5 cm wide.</li>
<li><b>Two Godot-side fixes</b> for Max's strap fluttering at the right-back flank: (1) the push-out fades in and out at the ends of the contact stretch instead of switching on and off; (2) below the chest, the strap is pushed only off skin that faces away from the body's axis. The underside of Max's untucked shirt hem had been pulling the strap 2 cm down from one frame to the next.</li>
<li><b>Credit:</b> walk mocap from the 100STYLE dataset by Ian Mason (CC BY 4.0).</li>
</ul>
<img src="v6_ab.jpg?v={NEW}" alt="Trio close-up frames: engine v6 (top row) vs Godot v6 (bottom row)">
<p>Trio close-up at 82.6, 83.6 and 85.15 s: engine v6 on top, Godot v6 below.</p>
<img src="crop_85.jpg?v={NEW}" alt="85.15 s trio close-up, Charlie and Jade: Godot v6 left, engine v6 right">
<p>85.15 s, Charlie with his cap off: Godot v6 on the left, engine v6 on the right. The P13c hair is the same model in both. In Godot it reads as brown hair; in the engine it renders as a dark, helmet-like cap.</p>
<img src="v6_strap.jpg?v={NEW}" alt="Godot v6 strap from behind: Max and Charlie">
<p>Godot v6 from behind at 84.4 and 85.1 s (Max top, Charlie bottom): the tan strap lies on the shoulder and back. The camera follows each hero from behind, so the other guitarist is in the frame too.</p>
<img src="v6_sheet.jpg?v={NEW}" alt="Godot v6 frames, show camera and trio close-up">
<p>Godot v6 frames from the show and trio cameras.</p>
<h3>QA: Godot v6 vs engine v6 (mw1) vs Godot v5</h3>
{qa}
'''
rep('<h2>v5: natural guitar playing (new, 2026-11-27)</h2>', sec + '<h2>v5: natural guitar playing (2026-11-27)</h2>')
IDX.write_text(s)
print('patched', IDX, NEW)
