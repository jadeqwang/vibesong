#!/usr/bin/env bash
# natural/tools/make_card.sh: hard-link the card media into page_card/media + write page_card/card.html (same markup as tools/make_page.py)
cd "$(dirname "$0")/.."; mkdir -p page_card/media
for c in cur n1 n2; do
  ln -f out/drop_$c.mp4 page_card/media/nat_drop_$c.mp4; ln -f out/bench_$c/front.mp4 page_card/media/nat_close_$c.mp4
done
python3 - <<'PY'
import json, html
c = json.load(open('page_card/card.json')); e = html.escape
h = [f'<div class="card" id="{c["id"]}"><h3><span class="t">{e(c["time"])}</span> {e(c["title"])}</h3><p class="ctx">{e(c["ctx"])}</p>']
h.append('<div class="bar"><span class="lbl">version</span>' + ''.join(f'<button data-v="{i}">{e(l)}</button>' for i, (_, l) in enumerate(c['vids'])) + '</div>')
h.append('<div class="stage"></div><div class="bar"><span class="lbl">jump</span>' + ''.join(f'<button data-j="{t}">{e(l)}</button>' for l, t in c['jumps'])
         + '<span class="lbl" style="margin-left:14px">speed</span><button data-r="1">1x</button><button data-r="0.5">0.5x</button><button data-r="0.25">0.25x</button></div>')
h.append('<div class="opts">' + ''.join(f'<label><input type="radio" name="{c["id"]}" value="{i}"> {e(o)}' + ('<span class="rec">suggested</span>' if r else '') + '</label>'
                                     for i, (o, r) in enumerate(c['opts'])) + '</div>')
h.append(f'<textarea placeholder="Notes (optional)" data-id="{c["id"]}"></textarea></div>')
open('page_card/card.html', 'w').write(''.join(h) + '\n')
q = {c['id']: {'title': c['title'], 'opts': [o for o, _ in c['opts']], 'vids': c['vids']}}
open('page_card/card_Q.json', 'w').write(json.dumps(q, indent=1))
print('card.html + card_Q.json + media:', sorted(c['media']))
PY
ls -la page_card/media
