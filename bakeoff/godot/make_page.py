#!/usr/bin/env python3
"""Build the LOCAL review page docs/pages/bakeoff_local/index.html (never publish) from the QA reports.
usage: python3 bakeoff/godot/make_page.py"""
import html, os, re
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
QA = os.path.join(ROOT, 'bakeoff/qa/out')
OUT = os.path.join(ROOT, 'docs/pages/bakeoff_local/index.html')
VER = '2026-11-27bk3'


def md_tables(md):
    """markdown -> html; only headings (##) and pipe tables are kept"""
    out, rows = [], []
    def flush():
        if not rows: return
        h = rows[0]; body = [r for r in rows[2:]]
        out.append('<table><tr>' + ''.join(f'<th>{html.escape(c)}</th>' for c in h) + '</tr>' +
                   ''.join('<tr>' + ''.join(f'<td>{fmt(c)}</td>' for c in r) + '</tr>' for r in body) + '</table>')
        rows.clear()
    for line in md.splitlines():
        if line.startswith('|'):
            rows.append([c.strip() for c in line.strip().strip('|').split('|')])
        else:
            flush()
            if line.startswith('## '): out.append(f'<h3>{html.escape(line[3:])}</h3>')
    flush()
    return '\n'.join(out)


def fmt(c):
    s = html.escape(c)
    s = re.sub(r'\bFAIL\b', '<b class="f">FAIL</b>', s); s = re.sub(r'\bWARN\b', '<b class="w">WARN</b>', s); s = re.sub(r'\bPASS\b', '<span class="p">PASS</span>', s)
    return s


def summary(name):
    md = open(os.path.join(QA, name + '.md')).read()
    m = md.split('## Summary', 1)[1].split('## Details', 1)[0]
    return md_tables(m)


cmp = md_tables(open(os.path.join(QA, 'compare4.md')).read())
S = {k: summary(k) for k in ('current', 'r15_v2', 'godot_v2g', 'godot_v3', 'godot_v4')}


def guitar(name):
    md = open(os.path.join(QA, name + '.md')).read()
    return md_tables(md.split('## Guitar playing (g)', 1)[1]) if '## Guitar playing (g)' in md else '<p>(no guitar section)</p>'


GT = {k: guitar(k) for k in ('godot_v2g', 'godot_v3')}

page = f'''<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Godot bake-off 82-86</title>
<style>
:root{{--bg:#15140f;--fg:#ece6d6;--mut:#a59d88;--acc:#f2c230;--card:#211f18}}
body{{margin:0;background:var(--bg);color:var(--fg);font:15px/1.5 system-ui,sans-serif}}
main{{max-width:1100px;margin:0 auto;padding:16px}}
h1{{font-size:20px;margin:4px 0 2px}}h2{{font-size:17px;margin:22px 0 4px}}h3{{font-size:15px;margin:14px 0 2px;color:var(--acc)}}p{{margin:6px 0;color:var(--mut)}}b{{color:var(--fg)}}
.stage{{position:relative;width:100%;aspect-ratio:16/9;background:#000}}.stage video{{width:100%;height:100%}}
.bar{{display:flex;flex-wrap:wrap;gap:6px;margin:8px 0;align-items:center}}.bar span{{color:var(--mut);min-width:64px}}
button{{background:var(--card);color:var(--fg);border:1px solid #444;border-radius:3px;padding:6px 10px;font:inherit;cursor:pointer}}
button[aria-pressed=true]{{background:var(--acc);color:#16130a;border-color:var(--acc)}}
img{{width:100%;display:block;margin:6px 0 14px}}
.tw{{overflow-x:auto}}table{{border-collapse:collapse;width:100%;margin:6px 0 14px;font-size:13px}}td,th{{border-bottom:1px solid #333;padding:3px 7px;text-align:left;vertical-align:top}}th{{color:var(--mut);font-weight:500}}
b.f{{color:#ff6b5b}}b.w{{color:#f2c230}}span.p{{color:#7fcf7a}}
ul{{color:var(--mut);padding-left:22px}}li{{margin:4px 0}}li b{{color:var(--fg)}}
details{{margin:8px 0}}summary{{cursor:pointer;color:var(--acc)}}
</style></head><body><main>
<h1>Godot 4 bake-off: trio walk-dance 81.4–86.4 s</h1>
<p>Same section and the same two cameras (camera tracks exported from the engine). Engine clips have motion blur (--mblur 8 --shutter 0.33); Godot clips have none.
<b>V</b> cycles the versions, <b>Space</b> plays or pauses, and switching keeps the playhead. Page version <b>{VER}</b>.</p>
<div class="bar"><span>view</span><button data-view="show">show camera</button><button data-view="trio">trio close-up</button></div>
<div class="bar"><span>version</span><button data-ver="cur">current (--walk mix)</button><button data-ver="r15v2">r15_v2 (--phys r15)</button><button data-ver="godot">Godot v2</button><button data-ver="godot3">Godot v3 (guitar hands)</button><button data-ver="godot4">Godot v4 (Charlie hatless hair)</button><button data-ver="godotpix">Godot v2 + pixel pass</button></div>
<div class="stage" id="stage"></div>
<script src="../_lib/abswitch.js"></script>
<script>
const VER='{VER}', stage=document.getElementById('stage');
const LAB={{cur:'current --walk mix',r15v2:'r15_v2',godot:'Godot v2',godot3:'Godot v3',godot4:'Godot v4',godotpix:'Godot v2 + pixel pass',show:'show camera',trio:'trio close-up'}};
const SUF={{godot3:'v3',godot4:'v4'}};
const V={{}};
for(const v of ['show','trio'])for(const r of ['cur','r15v2','godot','godot3','godot4','godotpix']){{const el=document.createElement('video');el.src=`${{v}}_${{r}}_${{SUF[r]||'v1'}}.mp4?v=${{VER}}`;el.controls=true;el.loop=true;el.preload='auto';stage.appendChild(el);V[v+'|'+r]=el;}}
const ab=ABSwitch.create({{stage,version:VER}});
for(const k in V){{const [v,r]=k.split('|');ab.add(V[k],LAB[v]+' · '+LAB[r]);}}
let view='trio',ver='godot4';ab.start(V[view+'|'+ver]);
const sync=()=>{{document.querySelectorAll('[data-view]').forEach(b=>b.setAttribute('aria-pressed',b.dataset.view===view));document.querySelectorAll('[data-ver]').forEach(b=>b.setAttribute('aria-pressed',b.dataset.ver===ver));}};sync();
const go=(nv,nr)=>{{view=nv;ver=nr;sync();ab.show(V[nv+'|'+nr]);}};
document.querySelectorAll('[data-view]').forEach(b=>b.onclick=()=>go(b.dataset.view,ver));
document.querySelectorAll('[data-ver]').forEach(b=>b.onclick=()=>go(view,b.dataset.ver));
ab.bindKeys(()=>go(view,{{cur:'r15v2',r15v2:'godot',godot:'godot3',godot3:'godot4',godot4:'godotpix',godotpix:'cur'}}[ver]));
</script>
<img src="cmp_r15v2_godot_v1.png?v={VER}" alt="trio close-up at 83.0 s (top) and 85.0 s (bottom): r15_v2 left, Godot right">
<p>Trio close-up at 83.0 s (top) and 85.0 s (bottom): r15_v2 on the left, Godot on the right.</p>

<h2>v4: Charlie without the cap (new, 2026-11-27)</h2>
<p>Jade asked for Charlie to look reasonable when he throws his cap (84.68–85.66 s). The source mesh had no hair under the cap, so v3 showed a dark smooth dome (it read like a beanie) with a thin ring of leftover cap edge. Only the hatless moments change; everything else is the same as v3.</p>
<img src="charlie_hatless_v4.png?v={VER}" alt="Charlie hatless, Godot v4: the approved sheet's head for reference, then front, 3/4, side and back close-ups at 85.1-85.4 s, and the trio camera at 85.1 s">
<p>Top row: the approved character sheet (reference), front, 3/4. Bottom row: side, back, trio camera. All at 85.1–85.4 s while the cap is in the air.</p>
<ul>
<li><b>Hair:</b> a full head of loose dark curls with volume on top and a curly fringe, taken from a hatless image-to-3D head. The steps: a nano-banana edit of Charlie's A-pose render without the cap (front and back views), then Hunyuan3D v3.1, then the hair is fitted to his face and grafted on (<code>bakeoff/common/tools/hair_hatless.py</code>, a <code>hatless_hair</code> step in the rig pipeline). It is a second skinned mesh in charlie.glb (Head plus the back-hair springs) and is hidden while the cap is on. Cost: fal $0.91.</li>
<li><b>Cap ring gone:</b> while the cap is off, the body also hides the cap-edge ring, the cap-coloured shards and the old flat black hair that the new curls cover.</li>
<li><b>Unchanged:</b> the body mesh, skeleton and animations are byte-identical to v3, and the QA report with the current tool is identical to v3.</li>
<li><b>Weak spots:</b> close up, the back of the neck under the curls shows a jagged seam. In front of the ears the old black sideburn stays as a flat block. A thin dark band of the old under-cap fringe sits just above the brows. The new curls are a little greyer than the sheet's dark brown. At the show and trio cameras none of this is visible.</li>
</ul>

<h2>v3: guitar hands (2026-11-26)</h2>
<p>Fixes for "Max's arms clip through the guitar" and "Charlie's hands stick out straight". Close-up cameras follow each guitarist; same Godot v3 build.</p>
<div class="bar"><span>close-up</span><button data-cu="max">Max</button><button data-cu="charlie">Charlie (hat throw 84.68–85.66)</button></div>
<div class="stage" id="cu"></div>
<img src="hands_v3_sheet.png?v={VER}" alt="v3 stills: Max and Charlie guitar hands at the close-up cameras">
<ul>
<li><b>Guitar on a strap:</b> it hangs from a visible strap over the left shoulder to the end pin, rests on the belly and right hip (clearance solved against the skinned torso over the whole clip), neck up about 15°, top facing out. It follows the torso with a small lag.</li>
<li><b>Arms:</b> a new two-bone IK aims the PALM, not the wrist, and sets the hand rotation every frame. The fretting palm sits under the neck with the thumb behind it. The strumming forearm rests over the upper edge of the body and the hand hangs over the strings. The elbow is pushed (never the hand) until the forearm clears the guitar, and the wrist stays under 55°.</li>
<li><b>Fingers:</b> the finger bones are posed: a chord shape that changes every second beat (the fretting hand slides only then) and a loose pick grip.</li>
<li><b>Strum:</b> a wrist flick plus a small forearm swing, timed to the clip's strum rhythm. The arm does not travel.</li>
<li><b>Charlie's hat:</b> his strumming hand leaves the strings at 84.68 and grabs the cap. He throws it at 84.98, and it flies to the next switch and back onto his head at 85.66. His hand is back on the strings by 85.32.</li>
<li><b>QA found a bug in v1/v2:</b> the pose dumper read the pose BEFORE Godot's IK. The earlier Godot QA never saw the IK arms or feet. The v2 row below is re-dumped with the fixed dumper, and that confirms Jade's notes: Charlie's arms were fully straight in 81% (left) and 100% (right) of frames, and Max's right forearm was 5 cm inside the guitar body in every frame.</li>
</ul>
<h3>Guitar QA, v2 (re-dumped) vs v3</h3>
<details open><summary>v3</summary><div class="tw">{GT['godot_v3']}</div></details>
<details><summary>v2 (before)</summary><div class="tw">{GT['godot_v2g']}</div></details>
<script>
const cu=document.getElementById('cu'),CU={{}};
for(const h of ['max','charlie']){{const el=document.createElement('video');el.src=`hands_${{h}}_v3.mp4?v=${{VER}}`;el.controls=true;el.loop=true;el.preload='auto';cu.appendChild(el);CU[h]=el;}}
const ab2=ABSwitch.create({{stage:cu,version:VER}});for(const h in CU)ab2.add(CU[h],h+' hands v3');ab2.start(CU.max);
document.querySelectorAll('[data-cu]').forEach(b=>b.onclick=()=>{{document.querySelectorAll('[data-cu]').forEach(x=>x.setAttribute('aria-pressed',x===b));ab2.show(CU[b.dataset.cu]);}});
</script>

<h2>Notes (honest)</h2>
<h3>Verdict</h3>
<ul>
<li><b>Motion: Godot is cleaner, but mostly because of the new assets and the retarget, not because of Godot.</b> The stray arms are gone because the cast was rebuilt as properly skinned glTF bodies without guitars (one arm per side, real weights). The QA shows 0 pops, 0 bad joint angles, 0 self-penetration and a lower hip acceleration than r15_v2. Those same glTF characters and clips would play in three.js (our engine) too.</li>
<li><b>Look: does not match yet.</b> The Godot heroes are smooth textured figures and the set is a rough stand-in (no temple model, lasers, glyphs or straps). A screen-space pixel pass (the fourth version) gives a retro feel but is not voxels. Matching properly would need the engine's voxel sets exported to glTF and a voxelising pass on the skinned heroes.</li>
</ul>
<h3>What Godot gave for free</h3>
<ul>
<li>A deterministic headless pipeline: Movie Maker at a fixed 30 fps with fixed physics steps (120 Hz). Each camera renders in about 30 s.</li>
<li>AnimationTree cross-fade from an in-place walk loop into the beat-timed clip at tA, with no pop.</li>
<li>TwoBoneIK3D for the feet (ground clamp plus planted lock) and for both hands on the guitar grips. The fretting hand stays on the neck, and Charlie's hat-throw arm leaves the strings, winds up, throws and comes back by 85.32.</li>
<li>SpringBoneSimulator3D on the bun and pencils, the side hair, Charlie's cap and back hair, and Max's hair.</li>
<li>A CharacterBody3D under real gravity carries Jade's flight. Its takeoff speed comes from the planned 0.40 s hang, and physics lands it at 84.350 against the 84.352 bar.</li>
<li>Shadows, SSAO and fog.</li>
</ul>
<h3>What still needed hand work (most of the effort)</h3>
<ul>
<li><b>Assets, in Blender (scripted):</b> new A-pose Max and Charlie (nano-banana edit plus Hunyuan3D, fal $1.24), Jade from her r9 mesh with the r10d paint projected on, landmark rig, heat weights with fusion cleanup, and procedural guitars.</li>
<li><b>Mocap retarget and timing, in Blender/numpy:</b> a port of the engine's beat warp and r15 jump plan, foot locks, and fixes for the crooked auto-rig spines.</li>
<li><b>Godot glue (about 500 lines of GDScript):</b> root placement on the engine's paths, guitar placement in the chest frame, the strum and hat-throw IK paths, and the pose dumper for QA.</li>
<li>Godot has no built-in solution for any of these: beat sync, formation, guitar playing, or prop throws.</li>
</ul>
<h3>Known weaknesses in the Godot render</h3>
<ul>
<li>Max and Charlie have new faces (likeness is only partly kept). Charlie's T-shirt is boxier, and the fingers are mittens.</li>
<li>Jade's hands were fused to her pockets in the source mesh: small holes show on the pockets when her arms swing (white specks on her trousers).</li>
<li>(v2 only; fixed in v3) There were no guitar straps, and the cap stayed on Charlie's head during the throw.</li>
<li>Max walks his natural stride: his root deviates up to 0.5 m from the engine path, where the engine shortened his steps to 0.42 of his take's stride.</li>
<li>The trio still starts overlapped at 81.6–82.0, the same as the engine.</li>
<li>The QA flags skin-coloured clusters on both guitars. These are wood and binding colours (a known limitation of the colour test), not stray limbs.</li>
<li>The QA also flags a few detached points at the shoulders: mesh flaps where Hunyuan fused the sleeve and torso.</li>
</ul>
<h3>Effort to port the second half (86.4–201 s, acts 3–5)</h3>
<ul>
<li><b>One-time work, about 5–8 agent-days:</b>
  <ul>
  <li>an exporter from engine sets and props to glTF (three.js GLTFExporter) so the voxel world matches exactly;</li>
  <li>a voxelising look for the skinned heroes;</li>
  <li>2D/paper and art2d layers composited over the Godot passes;</li>
  <li>effects (lasers, glyphs, glow);</li>
  <li>camera export for every shot (the QA dumper already does this);</li>
  <li>a face/viseme rig if lip-sync is wanted.</li>
  </ul></li>
<li><b>Per shot with characters, about 1–1.5 agent-days:</b> mocap (GVHMR) and retarget, a timemap, prop interactions as IK paths, the set import, render, and QA. At roughly 25–35 such shots, that is about 25–50 agent-days, or 30–55 in total.</li>
<li><b>Cheaper alternative:</b> keep our engine and only swap in the glTF characters, the retarget and the QA. three.js has SkinnedMesh, and IK and springs already exist in our engine. The look stays exactly the same, and this test suggests that is where most of the motion gain came from.</li>
</ul>

<h2>QA side by side (bakeoff/qa/check.py, 81.6–86.38 s)</h2>
<p>All three are checked by the same tool. Engine joints are at 120 Hz with voxel-quad surface samples; Godot joints are at 120 Hz with CPU-skinned surface samples (about 3.5k per hero). Thresholds are in bakeoff/qa/README.md. FAIL/WARN in pairs at 81.6–82.0 come from the shared start overlap.</p>
<div class="tw">{cmp}</div>
<details><summary>Per-render summary tables</summary>
<h3>current</h3><div class="tw">{S['current']}</div>
<h3>r15_v2</h3><div class="tw">{S['r15_v2']}</div>
<h3>Godot v2 (re-dumped post-IK)</h3><div class="tw">{S['godot_v2g']}</div>
<h3>Godot v3</h3><div class="tw">{S['godot_v3']}</div>
<h3>Godot v4 (hatless hair; identical to v3)</h3><div class="tw">{S['godot_v4']}</div>
</details>
<p>Rebuild: <code>bakeoff/godot/render.sh v3</code> (guitar close-ups: <code>CAMS=\"close:max:front:1.1 close:charlie:right:1.6\"</code>) (Movie Maker plus a 120 Hz dump), then <code>.venv/bin/python bakeoff/qa/check.py bakeoff/godot/out/v2/godot.pose.json --to 86.38</code>, then <code>python3 bakeoff/godot/make_page.py</code>. Engine side: <code>bakeoff/qa/run_engine.sh</code>.</p>
</main></body></html>'''

# (guitar_natural_godot) --godot5: add Godot v5 (`--guitar natural`, port of the engine's ?gltf=v3 natural guitar playing) as a version + section
import sys
if '--godot5' in sys.argv:
    VER5 = '2026-11-27bk4'
    page = page.replace(f"Page version <b>{VER}</b>", f"Page version <b>{VER5}</b>").replace(f"const VER='{VER}'", f"const VER='{VER5}'").replace(f"?v={VER}", f"?v={VER5}")
    def rep(a, b):
        global page
        assert page.count(a) == 1, a
        page = page.replace(a, b)
    rep('<button data-ver="godot4">Godot v4 (Charlie hatless hair)</button>', '<button data-ver="godot4">Godot v4 (Charlie hatless hair)</button><button data-ver="godot5">Godot v5 (natural guitar)</button>')
    rep("godot4:'Godot v4',", "godot4:'Godot v4',godot5:'Godot v5',")
    rep("const SUF={godot3:'v3',godot4:'v4'};", "const SUF={godot3:'v3',godot4:'v4',godot5:'v5'};")
    rep("for(const r of ['cur','r15v2','godot','godot3','godot4','godotpix'])", "for(const r of ['cur','r15v2','godot','godot3','godot4','godot5','godotpix'])")
    rep("let view='trio',ver='godot4';", "let view='trio',ver='godot5';")
    rep("godot4:'godotpix',", "godot4:'godot5',godot5:'godotpix',")
    def arm(path):
        out = {}; h = None
        for line in open(path):
            m = re.match(r'### (\w+)', line)
            if m: h = m.group(1); continue
            m = re.match(r'(Right|Left): (.*)', line)
            if m and h:
                out[(h, m.group(1))] = {k: float(v) for k, v in re.findall(r'(\w+) (-?[\d.]+) \[', m.group(2))}
        return out
    A = {'v4': arm(os.path.join(ROOT, 'bakeoff/godot/out/v4/arm.txt')), 'v5': arm(os.path.join(ROOT, 'bakeoff/godot/out/n1/arm.txt')),
         'eng': arm(os.path.join(ROOT, 'engine/out/dev/guitar_nat/qa/t16_arm.txt'))}
    rows = ''
    for h in ('max', 'charlie'):
        for side, nm in (('Right', 'strumming'), ('Left', 'fretting')):
            for k, lab in (('elev', 'upper arm elevation'), ('flex', 'upper arm forward flex'), ('abd', 'upper arm abduction'), ('elbow', 'elbow angle'), ('wrist_ext', 'wrist extension (- = flexed)')):
                g = [A[x].get((h, side), {}).get(k) for x in ('v4', 'v5', 'eng')]
                rows += f'<tr><td>{h.title()}</td><td>{nm}</td><td>{lab}</td>' + ''.join(f'<td>{v:.1f}</td>' if v is not None else '<td>-</td>' for v in g) + '</tr>'
    sec = f'''<h2>v5: natural guitar playing (new, 2026-11-27)</h2>
<p>Port of the engine's <code>?gltf=v3</code> guitar layer (Jade: "the strumming arm looks like they'd be in pain after half a song"). Godot flag <code>--guitar natural</code>; without it Godot renders v4 exactly (the pose dump is byte-identical). Only the guitars, arms and hands change.</p>
<div class="bar"><span>close-up</span><button data-cu5="max">Max</button><button data-cu5="charlie">Charlie (hat throw 84.68–85.66)</button></div>
<div class="stage" id="cu5"></div>
<img src="natural_v5_sheet.png?v={VER5}" alt="83.5 s close-ups. Top: Max v4 front, v5 front, v5 right side. Bottom: Charlie v4 right, v5 right, and a front camera blocked by Jade">
<p>83.5 s. Top: Max v4, then v5 front and v5 side. Bottom: Charlie v4, then v5 (the third camera is blocked by Jade).</p>
<img src="natural_v5_times.png?v={VER5}" alt="v5 at 82.6, 84.4 and 85.9 s: Max front close-up (top) and Charlie side close-up (bottom)">
<p>v5 at 82.6, 84.4 and 85.9 s: Max (top), Charlie (bottom).</p>
<ul>
<li><b>Relaxed strumming arm first:</b> the upper arm hangs near the side (forward flex about 30°, not 55°), the elbow rests on the guitar's upper edge, and the guitar is raised to meet it (Max +6 cm, Charlie +9 cm). The guitar's top leans back onto the belly (tilt 20° Max, 12° Charlie), and the neck points 24° up.</li>
<li><b>Strum:</b> eighth notes on the song's beat grid (down on the beat, up on the "and") with accents, ghost strokes and humanised timing. The forearm swings about a still elbow and the pick trails the wrist.</li>
<li><b>Fretting hand:</b> chords change per bar. The fingers lift and land one after another just before the beat, and the hand slides and drifts a little. The wrist bend limit is now 30° (it was 55°).</li>
<li><b>Guitar on the strap:</b> it bounces on a strap spring driven by the walk, sways a little, and the lower bout swings out when the stepping thigh bumps it. The right shoulder drops slightly, and the spine twists a little on accents.</li>
<li><b>Same as the engine:</b> the setup lands on the engine's numbers (upper arm flex 27.5°, abduction 35° / 30°; guitar height within 3 mm). The arm angles below match the engine's final t16 run within about 2°.</li>
</ul>
<h3>Arm posture, median over 82.4–86.38 s (bakeoff/qa/arm_report.py)</h3>
<div class="tw"><table><tr><th>hero</th><th>arm</th><th>measure (deg)</th><th>Godot v4</th><th>Godot v5</th><th>engine v3 (t16)</th></tr>{rows}</table></div>
<p>Real players (reference clips): strumming elbow 79–98°, wrist about +5 to +12° (extended), fretting elbow about 95°.</p>
<h3>Guitar QA, v4 vs v5</h3>
<details open><summary>v5</summary><div class="tw">{guitar('godot_n1')}</div></details>
<details><summary>v4 (before)</summary><div class="tw">{guitar('godot_v4')}</div></details>
<script>
const cu5=document.getElementById('cu5'),CU5={{}};
for(const h of ['max','charlie']){{const el=document.createElement('video');el.src=`hands_${{h}}_v5.mp4?v=${{VER}}`;el.controls=true;el.loop=true;el.preload='auto';cu5.appendChild(el);CU5[h]=el;}}
const ab5=ABSwitch.create({{stage:cu5,version:VER}});for(const h in CU5)ab5.add(CU5[h],h+' hands v5');ab5.start(CU5.max);
document.querySelectorAll('[data-cu5]').forEach(b=>b.onclick=()=>{{document.querySelectorAll('[data-cu5]').forEach(x=>x.setAttribute('aria-pressed',x===b));ab5.show(CU5[b.dataset.cu5]);}});
</script>

'''
    rep('<h2>v4: Charlie without the cap (new, 2026-11-27)</h2>', sec + '<h2>v4: Charlie without the cap (2026-11-27)</h2>')
    rep("<h3>Godot v4 (hatless hair; identical to v3)</h3><div class=\"tw\">{S['godot_v4']}</div>".replace("{S['godot_v4']}", S['godot_v4']),
        "<h3>Godot v4 (hatless hair; identical to v3)</h3><div class=\"tw\">" + S['godot_v4'] + "</div>\n<h3>Godot v5 (--guitar natural)</h3><div class=\"tw\">" + summary('godot_n1') + "</div>")
_trim = os.path.join(os.path.dirname(OUT), 'trim_section.html')   # (charlie_hair_trim) hair trim section, kept across rebuilds
if os.path.exists(_trim) and '<h2>v4: Charlie without the cap' in page:
    _vm = re.search(r"const VER='([^']+)'", page)
    page = page.replace('<h2>v4: Charlie without the cap', open(_trim).read().replace('@@VER@@', _vm.group(1) if _vm else '') + '<h2>v4: Charlie without the cap', 1)
open(OUT, 'w').write(page)
print('wrote', OUT)
