# Extract the Make Me a Hanzi lines used by props_w (engine/data/graphics.txt, same lookup as engine/render.js hanziLine:
# the LAST line whose "character" matches wins) into builders/act3/props_hanzi.json {char: raw json line}.
#   python3 tools/props_hanzi.py
import json, re, os
ROOT = os.path.dirname(os.path.abspath(__file__)) + '/..'
CHARS = '出发一笔画'
idx = {}
for line in open(ROOT + '/../../engine/data/graphics.txt', encoding='utf8').read().split('\n'):
    m = re.match(r'^\{"character":"(.+?)"', line)
    if m and m.group(1) in CHARS: idx[m.group(1)] = line
assert all(c in idx for c in CHARS), idx.keys()
json.dump(idx, open(ROOT + '/builders/act3/props_hanzi.json', 'w', encoding='utf8'), ensure_ascii=False)
print('wrote', {c: len(l) for c, l in idx.items()})
