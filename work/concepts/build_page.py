#!/usr/bin/env python3
"""Build docs/pages/concepts_half2_local/index.html from assets/concepts/half2_r1/*.png.
Usage: python work/concepts/build_page.py   (run from the repo root). Stills are converted to JPEG into the page's media/.
Missing stills are skipped, so the page can be rebuilt while jobs are running."""
import html, json, os, subprocess, sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
SRC = os.path.join(ROOT, "assets/concepts/half2_r1")
PAGE = os.path.join(ROOT, "docs/pages/concepts_half2_local")
MEDIA = os.path.join(PAGE, "media")
V = "concepts-r1-2026-12-03"

# card: id, tag, title, ctx (html), stills [(file, label)], opts [(text, suggested?)]
CARDS = [
 dict(id="bugs_direction", tag="bugs", title="Which direction for the bugs?",
  ctx="""Four directions for the five dance-battle bugs. All are upright on two legs so human dance mocap can drive them, except the
  desk-drawer set. Story idea behind the doodles: they are the blue-biro doodles from the margins of Charlie's 2011 notebook. Ink
  cannot be erased (so the Eraser can do nothing about them), and you befriend one by colouring it in.
  These are concept drawings: the real test of the doodle look is whether it holds as a 3D model (stills "3D test").""",
  stills=[("bugs_d2_doodle_line.png","Doodles: before (ink only)"),("bugs_d2_doodle_colour.png","Doodles: after (coloured in)"),
          ("bugs_d2_3d_turnaround.png","Doodles: 3D test, ladybug both states"),("bugs_d2_3d_with_jade.png","Doodles: 3D test with Jade"),
          ("bugs_d2_stage_before.png","Doodles on the stage, before"),("world_crowd_syncs.png","Doodles on the stage, in sync (blue hour)"),
          ("bugs_d1_sprite_canon.png","Sprite canon, smooth 3D"),
          ("bugs_d4_folded_paper.png","Folded paper"),("bugs_d4_paper_coloured.png","Folded paper, coloured"),
          ("bugs_d3_desk_drawer.png","Desk-drawer stationery")],
  opts=[("Ballpoint doodles that get coloured in (go to a ladybug 3D look test)", True),
        ("Sprite canon, smooth 3D (what the build uses now)", False),
        ("Folded notebook paper, coloured in when befriended", False),
        ("Desk-drawer stationery bugs", False),
        ("A mix (say which parts in the notes)", False)]),
 dict(id="bugs_identity", tag="bugs", title="Each bug is a classic software bug, and its glitch becomes a dance move?",
  ctx="""Ladybug = off-by-one (always one count late, becomes the echo). Beetle = infinite loop (repeats two counts, becomes the hook and
  the backspin). Moth = null (freezes in a T-pose, becomes the freeze on the stutter stops). Caterpillar = overflow (keeps adding
  segments and trips the line, becomes the wave). Firefly = race condition (two of it arrive in the wrong order, become one; its
  blink becomes the clap). Rating pops name them: <code>OFF BY ONE</code>, <code>LOOP</code>, <code>NULL</code>, <code>OVERFLOW</code>.
  This is timing on top of ordinary dance clips, so it works with any look above.""",
  stills=[], opts=[("Yes, all five", True), ("Yes, but fewer jokes (say which to keep)", False), ("No, just bugs that dance badly then well", False)]),
 dict(id="eraser_direction", tag="eraser", title="Which direction for the Eraser?",
  ctx="""Shared arc: it wears itself down by erasing, and it becomes a friend when Jade asks it to fix one line.
  "Kept everything" adds: its grey is graphite grime made of ghost images of everything it ever erased; once befriended it stamps
  the fixtures back onto the page while Jade colours them, and comes clean pink as it gives them back. The first three keep the
  sleepy face from the first half; "no face" and "kneaded" would mean changing the first-half Eraser too.""",
  stills=[("eraser_d1_before.png","Kept everything: before"),("eraser_d1_wear_sequence.png","Kept everything: wearing down, four stages"),
          ("eraser_d1_ghost_closeup.png","Kept everything: the grime up close"),("eraser_asked_for_help.png","Kept everything: asked for help"),
          ("eraser_stamps_fixtures.png","Kept everything: stamping the fixtures back"),("eraser_d1_after.png","Kept everything: after (first try)"),
          ("eraser_d2_kneaded.png","Kneaded putty giant"),("eraser_d3_wedge.png","Slanted wedge: before and after"),
          ("eraser_d4_faceless.png","No face until Jade draws one")],
  opts=[("Kept everything: the block with the sleepy face, grime of ghost drawings, stamps them back, pink underneath", True),
        ("Kneaded putty giant", False), ("Slanted wedge", False), ("No face until Jade draws one", False),
        ("A mix (say which parts in the notes)", False)]),
 dict(id="eraser_2011", tag="eraser", title="Is it Charlie's eraser from 2011?",
  ctx="""A small <code>EST. 2011</code> on its paper sleeve would make it the eraser that kept his song in the drawer. (Not shown in the
  stills: I kept text out of the generated images.)""",
  stills=[], opts=[("Yes, EST. 2011 on the sleeve", True), ("Imply it, no date", False), ("No, it is just the Eraser", False)]),
 dict(id="world_look", tag="world", title="The drawn look: paper, pencil line, hatching, coloured-pencil colour",
  ctx="""One material recipe for the whole world so library models, procedural columns and hand-made props read as one hand.
  Left half of the still is the uncoloured draft, right half is coloured in. This replaces flat plaster and the near-camera voxels.""",
  stills=[("world_lookdev_material.png","Look test: draft (left) and coloured (right)")],
  opts=[("Yes, go to an in-engine test on one room", True), ("Yes, but subtler (less outline and hatching)", False),
        ("No, keep the plaster look and fix the light only", False)]),
 dict(id="one_night", tag="world", title="One night: afternoon, sunset, blue hour, night, sunrise, morning",
  ctx="""The colour script from the brief as six panels of the same amphitheatre. The paint flood happens at blue hour and glows; the
  erased world is a blank page at night; the sun rises on the 画 slam.""",
  stills=[("world_one_night.png","Six lights, one place")],
  opts=[("Yes, the whole night", True), ("Yes, but keep the flood in daylight as in k09", False), ("No, keep it one golden afternoon", False)]),
 dict(id="turn_flat", tag="world", title="The turn: the black void falls like a stage flat and the world pops up",
  ctx="""Replaces the tile shatter at 1:20. In the silence the camera slides sideways and shows the sprites are thin cards; on the drop
  the black board falls and becomes the causeway, and the colonnades hinge up like a pop-up book.""",
  stills=[("world_flat_falls.png","80.9 s: the flat falls")],
  opts=[("Yes, build it as one shot", True), ("Keep the tile shatter, add only the pop-up unfold", False), ("Keep the current turn", False)]),
 dict(id="stuff_i_read", tag="world", title="The bridge: Charlie's handwriting pressed into the blank page",
  ctx="""After the Eraser, Jade shades the page with the side of her pencil and the impression of Charlie's 2011 handwriting shows up,
  on the line "I think about stuff I read". Is there a real 2011 lyric sheet or chord chart we could trace?""",
  stills=[("world_stuff_i_read.png","135.6 s: stuff I read")],
  opts=[("Yes, and there is a real 2011 page to trace (tell me where)", False), ("Yes, with a handwriting-style rendering", True),
        ("No handwriting; keep the 画 lock only", False)]),
 dict(id="voxels_near", tag="world", title="Voxels next to the smooth cast",
  ctx="""Far temples and hills read well as voxels. Near the cast (cypresses, the green causeway, the flooded ground, near walls)
  they read as a different game.""",
  stills=[], opts=[("Remove voxels near the cast, keep them far away", True), ("Remove them everywhere in the 3D half", False),
                   ("Keep them everywhere", False)]),
 dict(id="cc_by", tag="models", title="Pre-made models that need a credit line",
  ctx="""Most picks are CC0 (Poly Haven, ambientCG, Quaternius, Kenney). A few of the best fits are CC BY 4.0 on Sketchfab and need a
  credit each: a newsboy cap, a Doric column, a cypress. None carries a no-AI tag.""",
  stills=[], opts=[("CC BY is fine, add the credits", True), ("CC0 only; build the rest ourselves", False)]),
]

def esc(s): return html.escape(s, quote=True)

def main():
    os.makedirs(MEDIA, exist_ok=True)
    cards_html, Q, G = [], {}, {}
    for c in CARDS:
        stills = []
        for f, lab in c["stills"]:
            src = os.path.join(SRC, f)
            if not os.path.exists(src): continue
            jpg = os.path.splitext(f)[0] + ".jpg"
            dst = os.path.join(MEDIA, jpg)
            if not os.path.exists(dst) or os.path.getmtime(dst) < os.path.getmtime(src):
                subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", src, "-q:v", "3", dst], check=True)
            stills.append(("media/" + jpg, lab))
        Q[c["id"]] = {"title": c["title"], "opts": [o for o, _ in c["opts"]]}
        h = ['<div class="card" id="%s"><h3><span class="t">%s</span> %s</h3>' % (c["id"], esc(c["tag"]), esc(c["title"])),
             '<p class="ctx">%s</p>' % c["ctx"]]
        if stills:
            G[c["id"]] = stills
            h.append('<div class="ab" data-g="%s"><img class="sheet" onclick="zoom(this)" alt=""><span class="lab"></span></div>' % c["id"])
            if len(stills) > 1:
                h.append('<div class="bar"><span class="lbl">Show:</span>' + "".join(
                    '<button data-g="%s" data-i="%d">%s</button>' % (c["id"], i, esc(l)) for i, (_, l) in enumerate(stills)) + '</div>')
        h.append('<div class="opts">' + "".join(
            '<label><input type="radio" name="%s" value="%d"> %s%s</label>' % (c["id"], i, esc(o), '<span class="rec">suggested</span>' if rec else "")
            for i, (o, rec) in enumerate(c["opts"])) + '</div>')
        h.append('<textarea placeholder="Notes (optional)" data-id="%s"></textarea></div>' % c["id"])
        cards_html.append("\n".join(h))
    page = TEMPLATE.replace("@@V@@", V).replace("@@CARDS@@", "\n".join(cards_html)) \
        .replace("@@Q@@", json.dumps(Q)).replace("@@G@@", json.dumps(G))
    with open(os.path.join(PAGE, "index.html"), "w") as f: f.write(page)
    print("wrote", os.path.join(PAGE, "index.html"), "cards", len(CARDS), "stills", sum(len(v) for v in G.values()))

TEMPLATE = r"""<!DOCTYPE html><html><head><meta charset="utf-8"><title>Half 2 concepts: bugs, Eraser, world</title>
<style>
  :root { --paper:#f6f1e6; --ink:#2b2824; --mute:#6f675c; --gold:#b48a2c; --line:#d9cfbd; --done:#5a7a4a; }
  * { box-sizing:border-box; }
  body { margin:0; background:var(--paper); color:var(--ink); font:16px/1.5 Georgia, "Iowan Old Style", serif; }
  header { position:sticky; top:0; z-index:60; background:rgba(246,241,230,.96); border-bottom:1px solid var(--line); padding:12px 28px; display:flex; gap:18px; align-items:center; flex-wrap:wrap; }
  header h1 { font-size:20px; margin:0; font-weight:normal; letter-spacing:.02em; }
  header .count { color:var(--mute); font-size:14px; }
  header .ver { color:var(--gold); font:13px ui-monospace, Menlo, monospace; }
  header button.primary { margin-left:auto; }
  button { font:inherit; font-size:14px; padding:6px 14px; border:1px solid var(--ink); background:#fffaf0; cursor:pointer; border-radius:3px; }
  button.primary { background:var(--ink); color:var(--paper); }
  button[aria-pressed=true] { background:var(--gold); border-color:var(--gold); color:#fff; }
  main { max-width:1180px; margin:0 auto; padding:10px 28px 80px; }
  .card { background:#fffdf7; border:1px solid var(--line); border-left:4px solid var(--gold); margin:16px 0; padding:16px 20px; border-radius:3px; }
  .card.answered { border-left-color:var(--done); }
  .card h3 { margin:0 0 6px; font-size:18px; display:flex; gap:10px; align-items:baseline; flex-wrap:wrap; }
  .card h3 .t { color:var(--gold); font-size:15px; font-family:ui-monospace, Menlo, monospace; }
  .card .ctx { color:var(--mute); font-size:15px; margin:0 0 10px; }
  .card code { font-size:13px; background:#efe7d6; padding:1px 4px; }
  .bar { margin:6px 0 4px; display:flex; flex-wrap:wrap; gap:6px; align-items:center; }
  .bar .lbl { color:var(--mute); font-size:13px; margin-right:2px; }
  .bar button { font-size:13px; padding:4px 10px; }
  .opts label { display:block; padding:3px 0; cursor:pointer; }
  .opts .rec { color:var(--gold); font-size:13px; margin-left:6px; }
  textarea { width:100%; min-height:44px; font:inherit; font-size:14px; padding:6px 8px; border:1px solid var(--line); background:#fff; margin-top:6px; }
  .note { color:var(--mute); font-size:14px; }
  img.sheet { width:100%; display:block; border:1px solid var(--line); cursor:zoom-in; }
  .ab { position:relative; max-width:968px; margin:6px 0; }
  .ab .lab { position:absolute; left:8px; top:8px; background:#f2c230; color:#16130a; font:600 13px system-ui,sans-serif; padding:3px 8px; border-radius:2px; }
  #zoom { position:fixed; inset:0; background:rgba(20,18,15,.92); display:none; align-items:center; justify-content:center; z-index:70; cursor:zoom-out; }
  #zoom img { max-width:96vw; max-height:94vh; }
  #out { position:fixed; inset:5vh 10vw; background:#fffdf7; border:1px solid var(--ink); z-index:71; display:none; padding:16px; flex-direction:column; gap:8px; }
  #out textarea { flex:1; font-family:ui-monospace, Menlo, monospace; font-size:13px; }
</style></head><body>
<header>
  <h1>Half 2 concepts: bugs, Eraser, world</h1>
  <span class="ver">page @@V@@</span>
  <span class="count" id="count"></span>
  <button class="primary" onclick="exportAnswers()">Copy my answers</button>
</header>
<main>
  <p class="note">2026-12-03. Open questions only, newest first. Each card: switch between stills with the buttons (click a still to
  enlarge), pick an option or write a note, then "Copy my answers" and paste into the chat. Local page, nothing published.
  These are concept stills made with gpt-image through Codex ($0; no fal or Cloudflare spend). They are drawings of ideas, not engine
  renders: costume details and hands in them are not canon-checked. Write-up: docs/art_direction_half2_world.md (sections 4 to 7) and
  docs/art_direction_half2_brief.md. Prompts: assets/concepts/half2_r1/prompts.md.</p>
@@CARDS@@
<div id="out"><b>Paste this into the chat:</b><textarea id="outText" readonly></textarea><div><button class="primary" onclick="copyOut()">Copy to clipboard</button> <button onclick="document.getElementById('out').style.display='none'">Close</button> <span id="copied" class="note"></span></div></div>
</main>
<script src="../_lib/abswitch.js?v=@@V@@"></script>
<script>
const V='@@V@@'; const Q=@@Q@@; const G=@@G@@;
// still switcher per card (same cache-buster + "SHOWING" label convention as abswitch.js, which handles videos only)
for(const g in G){const box=document.querySelector('.ab[data-g="'+g+'"]'), img=box.querySelector('img'), lab=box.querySelector('.lab');
  const btn=document.querySelectorAll('button[data-g="'+g+'"]');
  const show=i=>{img.src=G[g][i][0]+'?v='+V; lab.textContent='SHOWING: '+G[g][i][1]; btn.forEach((b,k)=>b.setAttribute('aria-pressed',k===i));};
  btn.forEach(b=>b.onclick=()=>show(+b.dataset.i)); G[g].forEach(a=>{const im=new Image(); im.src=a[0]+'?v='+V;}); show(0);}
const KEY='concepts-half2-decisions-'+V; const state=JSON.parse(localStorage.getItem(KEY)||'{}');
const ids=Object.keys(Q);
const answered=id=>{const s=state[id]||{}; return s.choice!==undefined||(s.note||'').trim();};
const mark=()=>{let n=0; for(const id of ids){const a=!!answered(id); document.getElementById(id).classList.toggle('answered',a); n+=a;} document.getElementById('count').textContent=n+' of '+ids.length+' answered';};
const save=()=>{localStorage.setItem(KEY,JSON.stringify(state)); mark();};
for(const id of ids){const card=document.getElementById(id), s=state[id]||{};
  if(s.choice!==undefined)card.querySelector('input[type=radio][value="'+s.choice+'"]').checked=true;
  card.querySelector('textarea').value=s.note||'';
  card.addEventListener('change',e=>{if(e.target.type==='radio'){(state[id]||={}).choice=+e.target.value; save();}});
  card.addEventListener('input',e=>{if(e.target.tagName==='TEXTAREA'){(state[id]||={}).note=e.target.value; save();}});}
mark();
function exportAnswers(){
  const lines=['Decisions (docs/pages/concepts_half2_local, page '+V+'):']; let any=false;
  for(const id of ids){if(!answered(id))continue; any=true; const s=state[id];
    lines.push('- '+Q[id].title+': '+(s.choice!==undefined?Q[id].opts[s.choice]:'(no option picked)')+((s.note||'').trim()?' — '+s.note.trim().replace(/\n+/g,' / '):''));}
  if(!any)lines.push('(nothing answered yet)');
  document.getElementById('outText').value=lines.join('\n'); document.getElementById('out').style.display='flex'; document.getElementById('copied').textContent='';
}
function copyOut(){const t=document.getElementById('outText'); t.select(); navigator.clipboard?.writeText(t.value).then(()=>document.getElementById('copied').textContent='Copied.',()=>{document.execCommand('copy'); document.getElementById('copied').textContent='Copied.';});}
function zoom(i){const z=document.getElementById('zoom'); z.querySelector('img').src=i.src; z.style.display='flex';}
</script><div id="zoom" onclick="this.style.display='none'"><img></div></body></html>
"""

if __name__ == "__main__":
    main()
