# motion swap review page docs/pages/motion_swap_local/ (proof decisions.html pattern: OPEN decisions only, decided behind a toggle;
# abswitch per card, ?v= cache-busters, versioned media names = hard links, gitignored).
#   .venv/bin/python bakeoff/motion_swap/tools/make_page.py <version>        (cards: bakeoff/motion_swap/page/cards.json)
# cards.json: {"date": str, "decided_html": str, "cards": [{"id", "time", "title", "ctx", "vids": [[key, label]], "jumps": [[label, s]],
#   "imgs": [[key, label]], "table_html": str, "opts": [[text, recommended]]}], "src": {key: absolute media path}}
import os, sys, json, html, shutil
H = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); VS = os.path.normpath(f'{H}/../..'); V = sys.argv[1]
PAGE = f'{VS}/docs/pages/motion_swap_local'; MED = f'{PAGE}/media'; os.makedirs(MED, exist_ok=True)
C = json.load(open(f'{H}/page/cards.json')); e = html.escape
missing = []
for k, s in C['src'].items():
    d = f'{MED}/{k}_{V}{os.path.splitext(s)[1]}'
    if not os.path.exists(s): missing.append(k); continue
    if os.path.exists(d): os.remove(d)
    try: os.link(s, d)
    except OSError: shutil.copy(s, d)
cards = []
for c in C['cards']:
    h = [f'<div class="card" id="{c["id"]}"><h3><span class="t">{e(c["time"])}</span> {e(c["title"])}</h3><p class="ctx">{e(c["ctx"])}</p>']
    if c.get('vids'):
        h.append('<div class="bar"><span class="lbl">version</span>' + ''.join(f'<button data-v="{i}">{e(l)}</button>' for i, (_, l) in enumerate(c['vids'])) + '</div>')
        h.append('<div class="stage"></div><div class="bar"><span class="lbl">jump</span>' + ''.join(f'<button data-j="{t}">{e(l)}</button>' for l, t in c.get('jumps', []))
                 + '<span class="lbl" style="margin-left:14px">speed</span><button data-r="1">1x</button><button data-r="0.5">0.5x</button><button data-r="0.25">0.25x</button></div>')
    for k, l in c.get('imgs', []):
        h.append(f'<p class="note">{e(l)}</p><img class="sheet" src="media/{k}_{V}.jpg?v={V}" alt="{e(l)}" onclick="zoom(this)">')
    if c.get('table_html'): h.append(f'<details class="more"><summary>numbers (QA)</summary>{c["table_html"]}</details>')
    h.append('<div class="opts">' + ''.join(f'<label><input type="radio" name="{c["id"]}" value="{i}"> {e(o)}' + ('<span class="rec">suggested</span>' if r else '') + '</label>'
                                         for i, (o, r) in enumerate(c['opts'])) + '</div>')
    h.append(f'<textarea placeholder="Notes (optional)" data-id="{c["id"]}"></textarea></div>')
    cards.append(''.join(h))
Q = {c['id']: {'title': c['title'], 'opts': [o for o, _ in c['opts']], 'vids': [[k, l] for k, l in c.get('vids', [])]} for c in C['cards']}
tpl = open(f'{H}/tools/page_template.html').read()
out = (tpl.replace('%%VER%%', V).replace('%%DATE%%', e(C['date'])).replace('%%CARDS%%', '\n'.join(cards)).replace('%%Q%%', json.dumps(Q))
       .replace('%%DECIDED%%', C['decided_html']))
open(f'{PAGE}/index.html', 'w').write(out)
print('page', f'{PAGE}/index.html', 'version', V, 'cards', [c['id'] for c in C['cards']], 'missing media:', missing or 'none')
