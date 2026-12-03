#!/usr/bin/env python3
"""Build docs/pages/concepts_half2_local/index.html from assets/concepts/half2_r2/*.png.
Usage: python work/concepts/build_page.py   (run from the repo root). Stills are converted to JPEG into the page's media/.
Missing stills are skipped, so the page can be rebuilt while jobs are running."""
import html, json, os, subprocess, sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
SRC = os.path.join(ROOT, "assets/concepts/half2_r2")
PAGE = os.path.join(ROOT, "docs/pages/concepts_half2_local")
MEDIA = os.path.join(PAGE, "media")
V = "concepts-r2-2026-12-03"

# card: id, tag, title, ctx (html), stills [(file, label)], opts [(text, suggested?)]
CARDS = [
 dict(id="completion_rules", tag="world", title="Vibecoded into completion: do these rules read?",
  ctx="""Your idea, made into one rule for the whole half: <b>nothing in the world advances unless one of the three does something on a
  beat, and you see the change leave their body.</b> Each kind of action owns one job. <b>Solving a puzzle raises the world</b> off
  the page (pop-up pieces stand up as a loose sketch). <b>Music cleans the lines</b> (a ring from Max's chord snaps the wobbly sketch
  into a clean pencil drawing). <b>Dance brings colour and life</b> (footprints of coloured pencil; the patch grows with SYNC until it
  is the flood). Your two pencils do the same by hand, one object at a time; Charlie's hat finishes one object outright. The Eraser
  can only remove pencil, never colour. The world is finished at sunrise, in the gang vocal. Spec for the room test:
  <code>docs/art_direction_half2_world.md</code> section 9.""",
  stills=[("world_completion_action.png","All three rules in one frame (concept)"),
          ("world_completion_states.png","The four looks: blank, sketch, fixture, function")],
  opts=[("Yes: puzzles raise, music cleans, dance colours. Build the room test this way", True),
        ("Yes to the idea, but simpler: any action just adds colour", False),
        ("Different mapping (say in the notes)", False)]),
 dict(id="cast", tag="bugs", title="The stationery cast: these five?",
  ctx="""Left to right: <b>Pin</b> (ladybug, a red push-pin, the leader), <b>Clip</b> (beetle, a binder clip whose handles are its
  horns), <b>Nib</b> (moth, a pencil stub with pencil-shaving wings), <b>Link</b> (caterpillar, a paper-clip chain), <b>Bulb</b>
  (firefly, one bulb off the jam room's string of lights). Shared kit so they read as one crew: paper-clip-wire limbs, map-pin hands,
  pencil-cap-eraser shoes, googly eyes. All five fit the dancer skeleton the battle build already uses (the body is one stiff object,
  so their dancing lives in arms, legs and bounce). "Drawer" state = dusty with graphite, the same grime as the Eraser.""",
  stills=[("stationery_lineup_friends.png","Befriended"),("stationery_lineup_drawer.png","Left in the drawer (before)"),
          ("stationery_turn_pin_clip.png","Turnaround: Pin and Clip"),("stationery_turn_nib_link_bulb.png","Turnaround: Nib, Link, Bulb"),
          ("size_chart.png","Size against the band"),
          ("battle_stationery_before.png","Dance battle: before"),("battle_stationery_sync.png","Dance battle: in sync")],
  opts=[("Yes, model these five", True), ("Yes, but change one (say which in the notes)", False),
        ("Keep the objects, lose the googly eyes (drawn or painted eyes instead)", False), ("Not there yet", False)]),
 dict(id="identity", tag="bugs", title="Each bug's fault is a real stuck object (and a classic software bug)?",
  ctx="""The card you skipped last round, now built into the bodies so nobody has to know programming: <b>Pin</b> always lands one
  hole over (off-by-one: dances one count late, which becomes the echo). <b>Clip</b>'s handles are loops and it gets stuck in one
  (infinite loop: becomes the hook and the backspin). <b>Nib</b> is a pencil with no point (null: freezes, becomes the freeze on
  the stutter stops; you fix it by sharpening it, and the fresh shaving is its new wing). <b>Link</b> keeps hooking on more clips and
  tangles (overflow: becomes the wave down the chain). <b>Bulb</b> is a loose bulb (flaky: its blink becomes the clap). No text labels
  needed; rating pops could still name them.""",
  stills=[("stationery_lineup_drawer.png","The faults (before)"),("stationery_lineup_friends.png","Fixed (after)"),
          ("battle_stationery_before.png","On the stage, out of time")],
  opts=[("Yes, physical faults only, no labels", True), ("Yes, and name them in the rating pops (OFF BY ONE, LOOP, NULL...)", False),
        ("No software-bug layer; they are just stationery that dances badly", False)]),
 dict(id="crowd", tag="world", title="The crowd: the rest of the string of lights?",
  ctx="""Instead of an anonymous firefly swarm in the seats, the crowd is the string of fairy lights that hangs over the three of you
  in the 2011 jam-room drawing: hundreds of bulbs on their wire along the stone rows, flickering at random, then all pulsing together
  when the dancers sync. Bulb is one that came loose.""",
  stills=[("battle_stationery_before.png","Before: dark, random flicker"),("battle_stationery_sync.png","In sync: every bulb lit")],
  opts=[("Yes, string lights as the crowd", True), ("Keep free-flying fireflies", False), ("Both: strings on the seats, fireflies in the air", False)]),
 dict(id="materials", tag="look", title="Stationery and Eraser stay real objects in the drawn world?",
  ctx="""The world is a pencil drawing; the bugs and the Eraser are real things that fell onto it (glossy plastic, steel, wood, rubber,
  glass). The contrast is the charm and the rhyme with rewind-take-two. The other choice is to draw them too.""",
  stills=[("battle_stationery_before.png","Real objects on a drawn stage"),("eraser_r2_turnaround.png","Eraser, grey and pink"),
          ("size_chart.png","Sizes")],
  opts=[("Real materials against the drawn world", True), ("Drawn like the world (pencil and coloured pencil)", False)]),
 dict(id="eraser_r2", tag="eraser", title="Eraser, refined: block shape, sleeve, size?",
  ctx="""No date or lettering. It stays a block at every size (last round's small pink one had turned into a pebble). Paper sleeve
  with one plain band and a pencil star, flat drawn face, ghost drawings in the grime, waist-to-chest on the band once it has worn
  down. Implied to be Charlie's by putting the same pink eraser on the desk in the 2011 jam-room drawing in the outro.""",
  stills=[("eraser_r2_turnaround.png","Turnaround, grey and pink"),("size_chart.png","Size against the band")],
  opts=[("Yes, model this", True), ("Smaller (waist-high, like the bugs)", False), ("Changes (say in the notes)", False)]),
 dict(id="desk_arch", tag="world", title="How much desk shows in the world?",
  ctx="""The world stays the drawn Mediterranean draft you approved. The question is how many real desk objects appear at building
  scale, as in rewind's giant books: the SYNTAX and MANUAL books in the rap as real giant books; the stage as a roll of tape; sticky
  notes as steps; the giant pencil as a tower.""",
  stills=[("size_chart.png","Scale: the band are a few centimetres tall")],
  opts=[("Edges only: the two books, plus the stage readable as a tape roll on second viewing", True),
        ("None: only the bugs and the Eraser are real objects", False), ("More: desk objects throughout", False)]),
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

TEMPLATE = r"""<!DOCTYPE html><html><head><meta charset="utf-8"><title>Half 2 concepts, round 2: completion rules, stationery cast, Eraser</title>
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
  <h1>Half 2 concepts, round 2: completion rules, stationery cast, Eraser</h1>
  <span class="ver">page @@V@@</span>
  <span class="count" id="count"></span>
  <button class="primary" onclick="exportAnswers()">Copy my answers</button>
</header>
<main>
  <p class="note">2026-12-03. Open questions only, newest first. Each card: switch between stills with the buttons (click a still to
  enlarge), pick an option or write a note, then "Copy my answers" and paste into the chat. Local page, nothing published.
  These are concept stills made with gpt-image through Codex ($0; no fal or Cloudflare spend). They are drawings of ideas, not engine
  renders: costume details and hands in them are not canon-checked. Round-1 answers are logged in docs/decisions.md and are not asked again. Write-up: docs/art_direction_half2_world.md
  (sections 9 and 10) and docs/art_direction_half2_brief.md (section 0 = decided / open). Prompts: assets/concepts/half2_r2/prompts.md.</p>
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
