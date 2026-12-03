# motion_canon review page (open decisions, proof decisions.html pattern, abswitch per card) -> docs/pages/motion_canon_local/
#   .venv/bin/python tools/make_page.py [version]
# Media are HARD LINKS (gitignored) named <key>_<version>.mp4; sources stay in bakeoff/motion_canon/out (do not delete while the page needs them).
import os, sys, json, html
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); V = sys.argv[1] if len(sys.argv) > 1 else 'mc1-2026-12-02'
PAGE = os.path.join(R, '../../docs/pages/motion_canon_local'); MED = os.path.join(PAGE, 'media'); os.makedirs(MED, exist_ok=True)
BENCH_JUMPS = [('idle', 0.0), ('walk', 1.9), ('run', 5.3), ('walk again', 8.4), ('stop', 9.6)]
CARDS = [
 {'id': 'canon', 'time': 'act 3', 'title': 'The approach: one canonical walk/run/idle per character, natural gait locked to the beat',
  'ctx': 'Like a game character, each of you gets ONE locomotion set (idle, walk, run) used in every scene and in future game-style videos. '
         'Personality lives in the set; story actions (slash, throw, plug-in, hat tip, chords) are layered on top. Feet land on the music: '
         'a walk step every 2 beats, a run step on every beat, but the gait itself is real (free 100STYLE mocap, CC BY 4.0). '
         'Dance-walks only where the music IS the scene: the whistle-hook trio walk (already approved), the stage entrance (107-110) and the '
         'victory / recruit (119-123). The cards below pick each set. Plan: docs/motion_canon_act3.md.',
  'opts': [('Yes: canonical sets, natural gait on the beat, dance only on the stage and at the victory', True),
           ('More dance: dance-walks in the puzzle rooms too', False), ('Less: no beat-locking, just natural walking', False)]},
 {'id': 'jade', 'time': 'canon', 'title': "Jade's canonical idle / walk / run",
  'ctx': 'Same camera, same music (verse 2 from 94.2), same sequence for every option: idle 1 bar, walk 2 bars (a step every 2 beats), run 2 bars '
         '(a step on every beat), walk, stop. Ignore the bun and the empty hands (hair down + pencils in hand are being built separately).',
  'vids': [('jade_strutting', 'Strutting (swagger, leaned back)'), ('jade_elated', 'Elated (springy, big arms)'), ('jade_neutral', 'Neutral (plain)')],
  'opts': [('Strutting', True), ('Elated', False), ('Neutral', False)], 'jumps': BENCH_JUMPS},
 {'id': 'max', 'time': 'canon', 'title': "Max's canonical idle / walk / run",
  'ctx': 'Right hand resting on the strat body (your call), left arm free. His arms are mostly the guitar\'s, so legs and torso carry the personality. '
         'The wavy black strap is the headless test strap, not the real one.',
  'vids': [('max_proud', 'Proud (straight back, measured)'), ('max_heavyset', 'Heavyset (more weight)'), ('max_neutral', 'Neutral (plain)')],
  'opts': [('Proud', True), ('Heavyset', False), ('Neutral', False)], 'jumps': BENCH_JUMPS},
 {'id': 'charlie', 'time': 'canon', 'title': "Charlie's canonical idle / walk / run",
  'ctx': 'Acoustic slung on his back. Suggested: hands in pockets for idle and walk (his hands come out only to act: hat tip, throw, point, button), '
         'a plain run (nobody runs with hands in pockets). Known: the hands hover in front of his thighs instead of sitting in the pockets; '
         'a small hand-to-pocket fix is planned if you pick it.',
  'vids': [('charlie_rec', 'Hands in pockets + plain run'), ('charlie_handsinpockets', 'Hands in pockets (run too)'), ('charlie_swingshoulders', 'Swing shoulders (swagger)'), ('charlie_neutral', 'Neutral (plain)')],
  'opts': [('Hands in pockets walk + plain run', True), ('Hands in pockets throughout', False), ('Swing shoulders', False), ('Neutral', False)], 'jumps': BENCH_JUMPS},
 {'id': 'tempo', 'time': 'walk tempo', 'title': 'Walk tempo and dance: a step every 2 beats, every beat, or a dance-walk?',
  'ctx': 'Jade, Strutting. At ~146 BPM a natural walk fits a step every 2 beats (played a little slower than real: an unhurried swagger). '
         'A step on every beat needs the walk 1.6x faster (a quick strut). Skip = a playful skipping dance-walk, e.g. for her paint run across the bridge. '
         'Only the walk part differs (1.9-5.3 s and 8.4-9.6 s).',
  'vids': [('jade_strutting', 'step every 2 beats'), ('jade_strutting_onbeat', 'step on every beat'), ('jade_skip', 'Skip (dance-walk)')],
  'opts': [('Every 2 beats', True), ('Every beat', False), ('Skip dance-walk for the bridge paint run', False)], 'jumps': BENCH_JUMPS},
 {'id': 'drop', 'time': '86.385-88.033', 'title': 'The drop\'s first stretch: current motion vs the canonical sets',
  'ctx': 'Current = the blocky figures\' own motion moved onto the smooth bodies (a shuffle in place, then standing). Canonical = they arrive on the '
         'beat (Jade on 86.408, Max and Charlie on the 86.819 cut) and plant; Jade\'s three slashes are kept exactly (upper body) on planted legs; '
         'Max and Charlie push off at 87.85 toward the amp / the lip. Same blocking (they end where the master has them). Two cameras: the real '
         'drop shot, and a close front view on a plain floor so you can see the feet. Washed-out heroes / bun / empty hands: other work in progress.',
  'vids': [('drop_cur', 'drop shot: current'), ('drop_rec', 'drop shot: canonical'), ('rb_drop_cur', 'close: current'), ('rb_drop_rec', 'close: canonical')],
  'opts': [('Canonical sets (arrive on the beat, planted slash)', True), ('Keep the current motion', False)], 'jumps': [('86.4', 0.0), ('86.8 cut', 0.42), ('87.5', 1.1)]},
]
SRC = {k: f'{R}/out/r_{k}/bench.mp4' for c in CARDS for k, _ in c.get('vids', [])}
SRC.update({'drop_cur': f'{R}/out/drop_cur.mp4', 'drop_rec': f'{R}/out/drop_rec.mp4', 'rb_drop_cur': f'{R}/out/rb2_drop_cur/front.mp4', 'rb_drop_rec': f'{R}/out/rb2_drop_rec/front.mp4'})
missing = []
for k, s in SRC.items():
    d = f'{MED}/{k}_{V}.mp4'
    if not os.path.exists(s): missing.append(k); continue
    if os.path.exists(d): os.remove(d)
    try: os.link(s, d)
    except OSError: import shutil; shutil.copy(s, d)
e = html.escape
cards = []
for c in CARDS:
    h = [f'<div class="card" id="{c["id"]}"><h3><span class="t">{e(c["time"])}</span> {e(c["title"])}</h3><p class="ctx">{e(c["ctx"])}</p>']
    if c.get('vids'):
        h.append('<div class="bar"><span class="lbl">version</span>' + ''.join(f'<button data-v="{i}">{e(l)}</button>' for i, (_, l) in enumerate(c['vids'])) + '</div>')
        h.append('<div class="stage"></div><div class="bar"><span class="lbl">jump</span>' + ''.join(f'<button data-j="{t}">{e(l)}</button>' for l, t in c['jumps'])
                 + '<span class="lbl" style="margin-left:14px">speed</span><button data-r="1">1x</button><button data-r="0.5">0.5x</button><button data-r="0.25">0.25x</button></div>')
    h.append('<div class="opts">' + ''.join(f'<label><input type="radio" name="{c["id"]}" value="{i}"> {e(o)}' + ('<span class="rec">suggested</span>' if r else '') + '</label>'
                                         for i, (o, r) in enumerate(c['opts'])) + '</div>')
    h.append(f'<textarea placeholder="Notes (optional)" data-id="{c["id"]}"></textarea></div>')
    cards.append(''.join(h))
Q = {c['id']: {'title': c['title'], 'opts': [o for o, _ in c['opts']], 'vids': [[k, l] for k, l in c.get('vids', [])]} for c in CARDS}
tpl = open(os.path.join(R, 'tools/page_template.html')).read()
out = tpl.replace('%%VER%%', V).replace('%%CARDS%%', '\n'.join(cards)).replace('%%Q%%', json.dumps(Q))
open(f'{PAGE}/index.html', 'w').write(out)
print('page', f'{PAGE}/index.html', 'version', V, 'missing media:', missing or 'none')
