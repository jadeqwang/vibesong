#!/bin/bash
# rebuild the baseline tree: current engine/src with every core-unit edit removed
S=/tmp/claude-1000/-home-jade-Documents-vibesong/4c005d46-bce8-4410-ae01-574970fca6a7/scratchpad; P=/home/jade/Documents/vibesong
rm -rf $S/base/engine/src; cp -r $P/engine/src $S/base/engine/src; cd $P
for f in engine/src/core/text.js engine/src/core/ui.js engine/src/core/props.js engine/src/show/build_bar.js engine/src/scenes/type/lib.js engine/src/show/dev.js; do git show HEAD:$f > $S/base/$f; done
cd $S/base/engine && python3 - <<'EOF'
def rev(p, pairs):
    s=open(p).read()
    for new, old in pairs:
        assert new in s, (p, new[:70]); s=s.replace(new, old)
    open(p,'w').write(s)
rev('src/core/stage2d.js', [("""  // half1_v3 (core): `dens` = pixel-grid cells per world unit (Stage2D sets it from stage.dens; 1 unless --art2d pl). The view snaps to
  // that grid, so under 'pl' pans, follows and shakes move in half-unit (one fine pixel) steps instead of whole units.
  get left() { const d = this.dens || 1; return Math.round((this.x - this.vw / 2 + this.shake[0]) * d) / d; }
  get bottom() { const d = this.dens || 1; return Math.round((this.y - this.vh / 2 + this.shake[1]) * d) / d; }""","""  get left() { return Math.round(this.x - this.vw / 2 + this.shake[0]); }
  get bottom() { return Math.round(this.y - this.vh / 2 + this.shake[1]); }"""),("\n    if (this.dens > 1) this.cam.dens = this.dens;","")])
rev('src/core/sprites.js', [("""    if (st.snap === 1) this.place(st.x ?? this.px, st.y ?? this.py); else this.place(Math.round((st.x ?? this.px) / k) * k, Math.round((st.y ?? this.py) / k) * k, false);""","""    this.place(st.x ?? this.px, st.y ?? this.py);""")])
rev('src/core/show.js', [("import { loadFonts, loadHiFonts, setTextDens, textDens } from './text.js';","import { loadFonts } from './text.js';"),
 ("    if (ART2D_PL && from < 86.385) await loadHiFonts();   // half1_v3: baked 2x type for the 2D half (core/text.js)\n",""),
 ("      setTextDens(hiDens(e));   // TextSprites built by this entry rasterise at its stage density (1 unless --art2d pl and a first-half entry)\n      e.inst = await mod.setup({ ...ctx, entry: e }); setTextDens(1);","      e.inst = await mod.setup({ ...ctx, entry: e });"),
])
import re
t=open('src/core/show.js').read()
t,n=re.subn(r"  renderEntry\(e, t, target\) \{ const prev = textDens\(\);[^\n]*\n  renderEntry_\(e, t, target\) \{","  renderEntry(e, t, target) {",t); assert n==1
a=t.index("/** (half1_v3) density of the core 2x art"); b=t.index("const COMP_FS ="); t=t[:a]+t[b:]
assert 'textDens' not in t and 'hiDens' not in t, 'left'
open('src/core/show.js','w').write(t)
open('src/core/props.js','a').write("\nexport const bangCanvasHi = bangCanvas, panelCanvasHi = panelCanvas, bubbleCanvasHi = bubbleCanvas;   // base stubs for scene imports\n")
open('src/core/text.js','a').write("\nexport const textDens = () => 1, setTextDens = () => {}, hasHiFont = () => false, loadHiFonts = async () => {};   // base stubs\n")
s=open('src/core/fx.js').read()
s=s.replace("import { textDens } from './text.js';\n","")
n="    if (o.snap !== false) { const d = this.dens || 1; X = Math.round(X * d) / d; Y = Math.round(Y * d) / d; }   // batch.dens = 2 (opt-in, half1_v3): snap to the 640x360 grid instead of whole units"
assert n in s; s=s.replace(n,"    if (o.snap !== false) { X = Math.round(X); Y = Math.round(Y); }")
a=s.index("    // half1_v3 (core): uK = grain cells"); b=s.index("    if (uRules > 0.0")
s=s[:a]+"""    float n = vn(p * 0.11) * 0.5 + vn(p * 0.37) * 0.3 + h21(p) * 0.2;
    vec3 c = uPaper;
    float b = bayer4(p);
    if (n > 0.66 && b > 0.72) c = uLo; else if (n < 0.30 && b > 0.66) c = uHi;
    if (h21(p + 0.37) > 0.997) c = uSpeck;
"""+s[b:]
a=s.index("    float edge = uBlankX + (vn(vec2(pu.y"); b=s.index("    // missing-texture checkerboard")
s=s[:a]+"    float edge = uBlankX + (vn(vec2(p.y * 0.25, 3.0)) - 0.5) * 10.0;\n    if (p.x < edge) c = uBlank;\n"+s[b:]
s=s.replace(", uTime, uK;",", uTime;").replace(", uK: { value: dens ?? (textDens() > 1 ? 2 : 1) } };"," };").replace("constructor({ rules = 0, dens = null } = {})","constructor({ rules = 0 } = {})")
open('src/core/fx.js','w').write(s)
# hanzi2d: keep the other unit's uPix edit, remove this unit's K build
s=open('src/core/hanzi2d.js').read()
s=s.replace("import { textDens } from './text.js';\n","")
a=s.index("    // half1_v3 (core): under --art2d pl a first-half stage (textDens() > 1) draws"); b=s.index("    const buf = new Uint8Array(cells * cells * 4);")
s=s[:a]+"    const cells = size, tv = vox;\n"+s[b:]
s=s.replace("uK: { value: K },","uK: { value: 1 },").replace(", dens = null } = {}) {"," } = {}) {")
open('src/core/hanzi2d.js','w').write(s)
EOF
