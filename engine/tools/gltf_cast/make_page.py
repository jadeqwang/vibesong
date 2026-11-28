#!/usr/bin/env python3
"""engine_gltf: LOCAL review page docs/pages/bakeoff_engine_local/ (never published): cur | r15_v2 | Godot | engine+glTF, show + trio cameras.
Clips are copied in with versioned names (<view>_<ver>_<VER>.mp4), abswitch.js toggling, ?v= cache-busting, version label.
usage: make_page.py VER engine_tag [--godot DIR_or_page_clip_tag] [--qa tag]
  engine clips: engine/out/dev/engine_gltf/clips/{show,trio}_<engine_tag>.mp4
  cur / r15_v2 / Godot clips: copied from docs/pages/bakeoff_local/ (read-only) unless --godot-show/--godot-trio given."""
import argparse, json, re, shutil
from pathlib import Path
ROOT = Path('/home/jade/Documents/vibesong'); PAGE = ROOT / 'docs/pages/bakeoff_engine_local'; SRC = ROOT / 'docs/pages/bakeoff_local'
CL = ROOT / 'engine/out/dev/engine_gltf/clips'; QA = ROOT / 'engine/out/dev/engine_gltf/qa'; BQ = ROOT / 'bakeoff/qa/out'
ap = argparse.ArgumentParser(); ap.add_argument('ver'); ap.add_argument('etag'); ap.add_argument('--qa', default=None); ap.add_argument('--qa1', default=None)
ap.add_argument('--godot-show', default=str(SRC / 'show_godot_v1.mp4')); ap.add_argument('--godot-trio', default=str(SRC / 'trio_godot_v1.mp4'))
ap.add_argument('--godot-label', default='Godot v2'); ap.add_argument('--godot-qa', default=str(BQ / 'godot_v2g.md'))
ap.add_argument('--notes', default=None, help='html file with the notes section')
ap.add_argument('--godot3', action='store_true'); ap.add_argument('--etag1', default=None); ap.add_argument('--elabel', default='engine + glTF')
ap.add_argument('--godot4', action='store_true'); ap.add_argument('--etag2', default=None); ap.add_argument('--qa2', default=None)
ap.add_argument('--img', action='append', default=[], help='still image copied in as <name>_<VER>.png (charlie_hair)')
ap.add_argument('--etag3', default=None); ap.add_argument('--qa3', default=None); ap.add_argument('--elabel3', default='engine + glTF v3 (Charlie hatless hair)')   # guitar_natural
ap.add_argument('--etag4', default=None); ap.add_argument('--qa4', default=None); ap.add_argument('--elabel4', default='engine + glTF v4 (real-walk mocap, --gltf v4)'); ap.add_argument('--default4', action='store_true')   # walk_weight
ap.add_argument('--extra', action='append', default=[], help='extra mp4 copied in as <name>_<VER>.mp4 (guitar_natural)')
a = ap.parse_args(); VER = a.ver; PAGE.mkdir(parents=True, exist_ok=True)
V = [('cur', 'current (--walk mix)'), ('r15v2', 'r15_v2 (--phys r15)'), ('godot', a.godot_label)]
srcs = {('show', 'cur'): SRC / 'show_cur_v1.mp4', ('trio', 'cur'): SRC / 'trio_cur_v1.mp4', ('show', 'r15v2'): SRC / 'show_r15v2_v1.mp4', ('trio', 'r15v2'): SRC / 'trio_r15v2_v1.mp4',
        ('show', 'godot'): Path(a.godot_show), ('trio', 'godot'): Path(a.godot_trio)}
if a.godot3: V.append(('godot3', 'Godot v3 (guitar fix)')); srcs[('show', 'godot3')] = SRC / 'show_godot3_v3.mp4'; srcs[('trio', 'godot3')] = SRC / 'trio_godot3_v3.mp4'
if a.godot4: V.append(('godot4', 'Godot v4 (Charlie hatless hair)')); srcs[('show', 'godot4')] = SRC / 'show_godot4_v4.mp4'; srcs[('trio', 'godot4')] = SRC / 'trio_godot4_v4.mp4'
if a.etag1: V.append(('egltf1', 'engine + glTF v1 (Godot v2 logic)')); srcs[('show', 'egltf1')] = CL / f'show_{a.etag1}.mp4'; srcs[('trio', 'egltf1')] = CL / f'trio_{a.etag1}.mp4'
if a.etag2: V.append(('egltf2', 'engine + glTF v2 (guitar port)')); srcs[('show', 'egltf2')] = CL / f'show_{a.etag2}.mp4'; srcs[('trio', 'egltf2')] = CL / f'trio_{a.etag2}.mp4'
if a.etag3: V.append(('egltf3', a.elabel3)); srcs[('show', 'egltf3')] = CL / f'show_{a.etag3}.mp4'; srcs[('trio', 'egltf3')] = CL / f'trio_{a.etag3}.mp4'
V.append(('egltf', a.elabel)); srcs[('show', 'egltf')] = CL / f'show_{a.etag}.mp4'; srcs[('trio', 'egltf')] = CL / f'trio_{a.etag}.mp4'
if a.etag4: V.append(('egltf4', a.elabel4)); srcs[('show', 'egltf4')] = CL / f'show_{a.etag4}.mp4'; srcs[('trio', 'egltf4')] = CL / f'trio_{a.etag4}.mp4'
for old in PAGE.glob('*.mp4'): old.unlink()
for (v, r), p in srcs.items(): shutil.copy2(p, PAGE / f'{v}_{r}_{VER}.mp4')
for ex in a.extra: shutil.copy2(ex, PAGE / f'{Path(ex).stem}_{VER}.mp4')
for old in PAGE.glob('*.png'): old.unlink()
for im in a.img: shutil.copy2(im, PAGE / f'{Path(im).stem}_{VER}.png')

def summary(md):   # the "## Summary" check table -> {check: {hero: cell}}
    t = Path(md).read_text(); out = {}; heads = None
    for ln in t.split('## Summary', 1)[1].splitlines():
        if not ln.startswith('|'):
            if heads: break
            continue
        cells = [c.strip() for c in ln.strip('|').split('|')]
        if cells[0] == 'check': heads = cells[1:]; continue
        if set(cells[0]) <= set('-'): continue
        if heads: out[cells[0]] = dict(zip(heads, cells[1:]))
    return out
cfg = [('current', BQ / 'current.md'), ('r15_v2', BQ / 'r15_v2.md'), (a.godot_label + ' (post-IK dump)', Path(a.godot_qa))]
if a.godot3: cfg.append(('Godot v3', BQ / 'godot_v3.md'))
if a.godot4: cfg.append(('Godot v4', BQ / 'godot_v4.md'))
if a.qa1: cfg.append(('engine + glTF v1', QA / f'{a.qa1}.md'))
if a.qa2: cfg.append(('engine + glTF v2', QA / f'{a.qa2}.md'))
if a.qa3: cfg.append((a.elabel3, QA / f'{a.qa3}.md'))
cfg.append((a.elabel, QA / f'{a.qa or a.etag}.md'))
if a.qa4: cfg.append((a.elabel4, Path(a.qa4) if '/' in a.qa4 else QA / f'{a.qa4}.md'))
S = {k: summary(p) for k, p in cfg if Path(p).exists()}
checks = list(next(iter(S.values())).keys())
def cls(c): return 'f' if c.startswith('FAIL') else 'w' if c.startswith('WARN') else 'p'
rows = []
for ch in checks:
    for h in ['jade', 'max', 'charlie']:
        tds = ''.join(f'<td class="{cls(S[k].get(ch, {}).get(h, "-"))}">{S[k].get(ch, {}).get(h, "-")}</td>' for k in S)
        rows.append(f'<tr><td>{ch}</td><td>{h}</td>{tds}</tr>')
table = '<table><tr><th>check</th><th>hero</th>' + ''.join(f'<th>{k}</th>' for k in S) + '</tr>' + '\n'.join(rows) + '</table>'
def gstat(md):
    t = Path(md).read_text(); return {g: (re.search(rf'### {g}: (\w+)', t).group(1) if re.search(rf'### {g}: (\w+)', t) else '-') for g in ['guitar_max', 'guitar_charlie']}
G = {k: gstat(p) for k, p in cfg if Path(p).exists()}
table += '<table><tr><th>guitar playing (g)</th>' + ''.join(f'<th>{k}</th>' for k in G) + '</tr>' + ''.join(f'<tr><td>{g}</td>' + ''.join(f'<td class="{cls(G[k][g])}">{G[k][g]}</td>' for k in G) + '</tr>' for g in ['guitar_max', 'guitar_charlie']) + '</table>'
notes = Path(a.notes).read_text().replace('{VER}', VER) if a.notes else ''
html = f'''<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Engine + glTF cast 82-86 (local)</title>
<style>
:root{{--bg:#15140f;--fg:#ece6d6;--mut:#a59d88;--acc:#f2c230;--card:#211f18}}
body{{margin:0;background:var(--bg);color:var(--fg);font:15px/1.5 system-ui,sans-serif}}
main{{max-width:1100px;margin:0 auto;padding:16px}}
h1{{font-size:20px;margin:4px 0 2px}}h2{{font-size:17px;margin:22px 0 4px}}p{{margin:6px 0;color:var(--mut)}}b{{color:var(--fg)}}
.stage{{position:relative;width:100%;aspect-ratio:16/9;background:#000}}.stage video{{width:100%;height:100%}}
.bar{{display:flex;flex-wrap:wrap;gap:6px;margin:8px 0;align-items:center}}.bar span{{color:var(--mut);min-width:64px}}
button{{background:var(--card);color:var(--fg);border:1px solid #444;border-radius:3px;padding:6px 10px;font:inherit;cursor:pointer}}
button[aria-pressed=true]{{background:var(--acc);color:#16130a;border-color:var(--acc)}}
table{{border-collapse:collapse;width:100%;margin:6px 0 14px;font-size:12px}}td,th{{border-bottom:1px solid #333;padding:3px 6px;text-align:left;vertical-align:top}}th{{color:var(--mut);font-weight:500}}
td.f{{color:#ff6b5b}}td.w{{color:#f2c230}}td.p{{color:#9fd69a}}ul{{color:var(--mut);padding-left:22px}}li{{margin:4px 0}}li b{{color:var(--fg)}}
</style></head><body><main>
<h1>Engine + glTF cast: trio walk-dance 81.4–86.4 s</h1>
<p>The bake-off's rigged glTF heroes and Blender retarget clips, played inside our own three.js engine (flag <b>--gltf v1</b>), against the
current engine and Godot. Same section, same two cameras. Engine clips have motion blur (--mblur 8 --shutter 0.33); Godot clips have none.
<b>V</b> cycles the versions, <b>Space</b> plays or pauses, switching keeps the playhead. Page version <b>{VER}</b>.</p>
<div class="bar"><span>view</span><button data-view="show">show camera</button><button data-view="trio">trio close-up</button></div>
<div class="bar"><span>version</span>{''.join(f'<button data-ver="{k}">{l}</button>' for k, l in V)}</div>
<div class="stage" id="stage"></div>
<script src="../_lib/abswitch.js"></script>
<script>
const VER='{VER}', stage=document.getElementById('stage');
const LAB={json.dumps({**{k: l for k, l in V}, 'show': 'show camera', 'trio': 'trio close-up'})};
const ORDER={json.dumps([k for k, _ in V])};
const VID={{}};
for(const v of ['show','trio'])for(const r of ORDER){{const el=document.createElement('video');el.src=`${{v}}_${{r}}_${{VER}}.mp4`;el.controls=true;el.loop=true;el.preload='auto';stage.appendChild(el);VID[v+'|'+r]=el;}}
const ab=ABSwitch.create({{stage,version:VER}});
for(const k in VID){{const [v,r]=k.split('|');ab.add(VID[k],LAB[v]+' · '+LAB[r]);}}
let view='trio',ver='{'egltf4' if a.default4 else 'egltf'}';ab.start(VID[view+'|'+ver]);
const sync=()=>{{document.querySelectorAll('[data-view]').forEach(b=>b.setAttribute('aria-pressed',b.dataset.view===view));document.querySelectorAll('[data-ver]').forEach(b=>b.setAttribute('aria-pressed',b.dataset.ver===ver));}};sync();
const go=(nv,nr)=>{{view=nv;ver=nr;sync();ab.show(VID[nv+'|'+nr]);}};
document.querySelectorAll('[data-view]').forEach(b=>b.onclick=()=>go(b.dataset.view,ver));
document.querySelectorAll('[data-ver]').forEach(b=>b.onclick=()=>go(view,b.dataset.ver));
ab.bindKeys(()=>go(view,ORDER[(ORDER.indexOf(ver)+1)%ORDER.length]));
</script>
{notes}
<h2>QA numbers (bakeoff/qa/check.py, 81.4–86.38 s)</h2>
<p>Same checks for every column. The Godot column is the corrected dump that reads the pose after IK (the guitar agent found the first Godot dumps read it before IK).</p>
<div style="overflow-x:auto">{table}</div>
</main></body></html>
'''
_trim = PAGE / 'trim_section.html'   # (charlie_hair_trim) hair trim stills section, kept across rebuilds (sheets re-linked to this VER)
if _trim.exists() and '<h2>v3: Charlie without the cap' in html:
    import glob as _g, os as _o
    for _t in ('T1', 'T2', 'T3', 'P13'):   # P13: charlie_hair_p13
        _have = sorted(_g.glob(str(PAGE / f'trim_sheet_{_t}_*.png'))); _new = PAGE / f'trim_sheet_{_t}_{VER}.png'
        if _have and not _new.exists(): _o.link(_have[-1], _new)
    html = html.replace('<h2>v3: Charlie without the cap', _trim.read_text().replace('@@VER@@', VER) + '<h2>v3: Charlie without the cap', 1)
(PAGE / 'index.html').write_text(html); print('wrote', PAGE / 'index.html', 'VER', VER)
