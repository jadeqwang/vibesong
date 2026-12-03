# motion_canon review page, round 2 (cast fixes after Jade's mc1 + drop3 answers): OPEN decisions only, decided ones behind the
# "Decided" toggle (proof decisions.html pattern), abswitch per card, cache-busted versioned media (hard links, gitignored).
#   .venv/bin/python tools/make_page_mc2.py [version]
import os, sys, json, html, shutil
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); V = sys.argv[1] if len(sys.argv) > 1 else 'mc2-2026-12-02'
B = os.path.dirname(R); VS = os.path.dirname(B)
PAGE = f'{VS}/docs/pages/motion_canon_local'; MED = f'{PAGE}/media'; os.makedirs(MED, exist_ok=True)
CF = f'{R}/out/cf_mc2'; NAT = f'{R}/natural/page_card'
BENCH_JUMPS = [('idle', 0.0), ('walk', 1.9), ('run', 5.3), ('walk again', 8.4), ('stop', 9.6)]
nat = json.load(open(f'{NAT}/card.json'))
MAXC = json.load(open(f'{CF}/max_card.json')) if os.path.exists(f'{CF}/max_card.json') else None
CARDS = [
 {'id': 'jade_fix', 'time': 'Jade, both models', 'title': "Jade's hands, pencil grip, sleeves and eyes: fixed?",
  'ctx': 'Your drop3 notes. HANDS: the old hands were one fused "mitten" from the 3D scan, cut off her cargo pockets; the cut left fans of thin '
         'triangles and pocket fabric glued to the hand, which rode up with it as dark spikes ("voxel thorns"). Both models now have real hands with '
         'separate fingers (from the free MakeHuman base mesh, CC0), fitted to her own finger bones, with dark nails as before. GRIP: like a drummer '
         'holds a stick: the pencil runs across the palm, the eraser comes out at the heel of the hand, the tip out between thumb and index, the '
         'thumb lies along the pencil, the other fingers wrap it. Graphite (pink cap) in her RIGHT hand, blue in her LEFT for the whole drop, '
         '1.3x size. SLEEVES: a clean straight cuff, and the sleeve now follows the forearm (it used to stretch into sheets when the wrist bent). '
         'EYES (hair-down model): the side hair locks were pulling the outer eye corners when they swung (the eye drift), the eyelash geometry '
         'was jagged, and the texture had no padding round its pieces, so the eyes speckled and flickered in motion. All three fixed. '
         'Clip: the drop 81.4-92.97, before (drop3) vs after; jump to 86.4 and use 0.25x. Sheets below: before | after.',
  'vids': [('drop_before', 'drop: before (drop3)'), ('drop_after', 'drop: after (fixed Jade)')],
  'jumps': [('86.4', 5.0), ('slashes 86.6', 5.2), ('87.6', 6.2), ('89.5', 8.1), ('92.0', 10.6)],
  'imgs': [('img_hands', 'Hands: old mitten vs new hands (same pose, close-up)'), ('img_grip', 'Pencil grip: old fist vs drummer grip (Godot, drop pose)'),
           ('img_cuff', 'Cuffs: old (top) vs new (bottom)'), ('img_eyes', 'Eyes, hair-down model: before (top) vs after (bottom)')],
  'opts': [('Yes: hands, grip, sleeves and eyes are right', True), ('Hands right, grip needs changes (notes)', False), ('Still glitchy somewhere (notes: where)', False)]},
 {'id': 'jade_elated', 'time': 'canon', 'title': "Jade's Elated set with the fixed hands (and her act-3 look: hair down, pencils in hand)",
  'ctx': 'You picked Elated. The "thorns" on her hand in mc1 were the fused-hand leftovers (above). Same bench camera and music as mc1; the close '
         'camera follows her hands. Before = mc1 (bun model, old hands); after = hair down, new hands, pencils in the drummer grip.',
  'vids': [('je_before', 'bench: before (mc1)'), ('je_after', 'bench: after'), ('je_before_close', 'close: before'), ('je_after_close', 'close: after')],
  'jumps': BENCH_JUMPS,
  'opts': [('Good: Elated with the fixed hands', True), ('Hands good, but the walk itself needs work (notes)', False)]},
]
if MAXC: CARDS.append(MAXC)
CARDS += [
 {'id': 'charlie', 'time': 'canon', 'title': "Charlie, now upright: pick his canonical set",
  'ctx': 'Why he looked hunched: not his body, but where his hip joint sat in the skeleton (10 cm in front of his hips), so every mocap tipped his '
         'whole upper body about 10 degrees forward, and the mocap actors also look down (+20 degrees). Fixed once in his calibration, so every '
         'motion on him now stands upright (walk lean 10.9 -> 2.1 degrees, the actor\'s is 1.7; head no longer hangs). Hands in pockets is now '
         'real: the hands go into the jeans pockets, fingers hidden, following the thigh; they come out for the run and go back in. At 3-4x the '
         'pocket edge doesn\'t deform round the hand (a game-style overlap). The pockets walk still leans 9.5 degrees: that is the captured '
         'actor\'s own style; say if you want it straighter. Same bench as mc1; the first video is the old hunched one for comparison.',
  'vids': [('charlie_rec', 'before: hunched (mc1)'), ('charlie_up_neutral', 'Neutral, upright'), ('charlie_up_proud', 'Proud, upright'),
           ('charlie_up_pockets', 'Hands in pockets (real) + plain run')],
  'jumps': BENCH_JUMPS,
  'opts': [('Hands in pockets (real) walk + plain run', True), ('Neutral', False), ('Proud', False), ('None yet (notes)', False)]},
 {'id': nat['id'], 'time': nat['time'], 'title': "The drop's first stretch, 86.4-88.033: current vs A walk-in vs B brisk-in",
  'ctx': nat['ctx'] + ' (Charlie here already uses the upright calibration above, with the Neutral set.)',
  'vids': [tuple(v) for v in nat['vids']], 'jumps': [tuple(j) for j in nat['jumps']],
  'opts': [('A: walk in, stop, look up at the slab', False), ('B: brisker arrival, same idea (closest to the current energy)', True),
           ('Keep the current motion', False), ('Neither (notes)', False)]},
 {'id': 'pushoff', 'time': '87.3-88.05', 'title': 'Max and Charlie leaving for the amp / the lip: when do they push off?',
  'ctx': 'In the new drop versions they leave at about 0.9 m/s and keep accelerating into the A2 shot (88.05). The alternative is an earlier, '
         'clearer push-off around 87.3. If the cut to A2 hides the acceleration, accelerating into A2 looks the most natural.',
  'opts': [('Accelerate into A2 (the cut hides it)', True), ('Push off earlier, around 87.3', False)]},
 {'id': 'tempo2', 'time': 'walk tempo', 'title': 'Walk tempo: one locked step per bar, natural steps in between?',
  'ctx': 'A step on every 2nd beat looks like slow motion (Elated has to play at 0.71x to fit). Alternative: lock one heel strike per bar to the '
         'music and let the steps in between fall at the walk\'s natural pace, so it reads real-time but still lands on the bar.',
  'opts': [('Yes: one locked strike per bar, natural steps between', True), ('No: keep a strike every 2 beats', False)]},
]
SRC = {
 'drop_before': f'{VS}/docs/pages/godot_drop_local/media/godot_drop3.mp4', 'drop_after': f'{B}/godot_native/out/cf_jade1/act3.mp4',
 'je_before': f'{R}/out/r_jade_elated/bench.mp4', 'je_after': f'{R}/out/r_jade_elated_fix/bench.mp4',
 'je_before_close': f'{R}/out/r_jade_elated_hands/hands.mp4', 'je_after_close': f'{R}/out/r_jade_elated_fix/hands.mp4',
 'charlie_rec': f'{R}/out/r_charlie_rec/bench.mp4', 'charlie_up_neutral': f'{R}/out/r_charlie_up_neutral/bench.mp4',
 'charlie_up_proud': f'{R}/out/r_charlie_up_proud/bench.mp4', 'charlie_up_pockets': f'{R}/out/r_charlie_up_pockets/bench.mp4',
 'img_hands': f'{CF}/page_img/hands.jpg', 'img_grip': f'{CF}/page_img/grip.jpg', 'img_cuff': f'{CF}/page_img/cuff.jpg', 'img_eyes': f'{CF}/page_img/eyes.jpg',
}
for k, p in nat['media'].items(): SRC[k] = f'{NAT}/{p}'
if MAXC: SRC.update(MAXC.pop('_src'))
missing = []
for k, s in SRC.items():
    d = f'{MED}/{k}_{V}{os.path.splitext(s)[1]}'
    if not os.path.exists(s): missing.append(k); continue
    if os.path.exists(d): os.remove(d)
    try: os.link(s, d)
    except OSError: shutil.copy(s, d)
e = html.escape
cards = []
for c in CARDS:
    h = [f'<div class="card" id="{c["id"]}"><h3><span class="t">{e(c["time"])}</span> {e(c["title"])}</h3><p class="ctx">{e(c["ctx"])}</p>']
    if c.get('vids'):
        h.append('<div class="bar"><span class="lbl">version</span>' + ''.join(f'<button data-v="{i}">{e(l)}</button>' for i, (_, l) in enumerate(c['vids'])) + '</div>')
        h.append('<div class="stage"></div><div class="bar"><span class="lbl">jump</span>' + ''.join(f'<button data-j="{t}">{e(l)}</button>' for l, t in c['jumps'])
                 + '<span class="lbl" style="margin-left:14px">speed</span><button data-r="1">1x</button><button data-r="0.5">0.5x</button><button data-r="0.25">0.25x</button></div>')
    for k, l in c.get('imgs', []):
        h.append(f'<p class="note">{e(l)}</p><img class="sheet" src="media/{k}_{V}.jpg?v={V}" alt="{e(l)}" onclick="zoom(this)">')
    h.append('<div class="opts">' + ''.join(f'<label><input type="radio" name="{c["id"]}" value="{i}"> {e(o)}' + ('<span class="rec">suggested</span>' if r else '') + '</label>'
                                         for i, (o, r) in enumerate(c['opts'])) + '</div>')
    h.append(f'<textarea placeholder="Notes (optional)" data-id="{c["id"]}"></textarea></div>')
    cards.append(''.join(h))
Q = {c['id']: {'title': c['title'], 'opts': [o for o, _ in c['opts']], 'vids': [[k, l] for k, l in c.get('vids', [])]} for c in CARDS}
tpl = open(os.path.join(R, 'tools/page_template.html')).read()
DECIDED = '''    <h4>Decided 2026-12-02 (mc1 page)</h4>
    <ul>
      <li>One canonical idle / walk / run set per character, natural gait locked to the beat; dance only where the music is the scene.</li>
      <li>Jade: Elated (her hand "thorns" are fixed above). Max: Proud (right arm + strap fixed above). Charlie: re-offered upright (above).</li>
      <li>Skip dance-walk for Jade's bridge paint run; natural walk elsewhere.</li>
      <li>Drop first stretch: keep the current motion for now, make it more natural (the natural-motion card above).</li>
    </ul>
    <h4>Decided 2026-12-02 (drop3 page)</h4>
    <ul>
      <li>Graphite (pink cap) pencil in her RIGHT hand, blue in her LEFT, no swap; size stays 1.3x; a normal hand in a drummer grip.</li>
      <li>Hair-down model approved (eyes fixed above); sleeves made normal; a spike pass on her whole character.</li>
    </ul>
'''
tpl = tpl.replace('  <details class="done" id="done"><summary>Decided</summary>\n', '  <details class="done" id="done"><summary>Decided</summary>\n' + DECIDED)
tpl = tpl.replace("v.setAttribute('src','media/'+k+'_'+V+'.mp4')", "v.setAttribute('src','media/'+k+'_'+V+'.mp4?v='+V)")
tpl = tpl.replace("const KEY='motion-canon-decisions-v1'", "const KEY='motion-canon-decisions-'+V")
tpl = tpl.replace('</script></body></html>', "function zoom(i){const z=document.getElementById('zoom'); z.querySelector('img').src=i.src; z.style.display='flex';}\n</script>"
                  '<div id="zoom" onclick="this.style.display=\'none\'"><img></div></body></html>')
out = tpl.replace('%%VER%%', V).replace('%%CARDS%%', '\n'.join(cards)).replace('%%Q%%', json.dumps(Q))
open(f'{PAGE}/index.html', 'w').write(out)
print('page', f'{PAGE}/index.html', 'version', V, 'cards', [c['id'] for c in CARDS], 'missing media:', missing or 'none')
