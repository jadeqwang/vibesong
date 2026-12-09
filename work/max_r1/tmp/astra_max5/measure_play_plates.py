"""Build two counterbalanced reader decks at figure and hand scale."""
from pathlib import Path
import json

from PIL import Image, ImageDraw
from am_review import guitar, bg, font, R

def panels(tag):
    root = Path('audit') / tag / 'match'
    by_size = {}
    for view, (art, model) in guitar(root, 'full').items():
        by_size[view + ' figure'] = tuple(im.resize((280,520), R) for im in (art, model))
    for view, (art, _) in guitar(root, 'torso').items():
        native = Image.open(root / ('mt_front.png' if view == 'Front' else 'mt_m16.png'))
        assert native.size == (1000,940)
        boxes = [(5,203,197,350), (231,142,423,289)]
        pair = []
        for im, scale in [(art, 1), (native, 2)]:
            panel = Image.new('RGB', (384,596), bg)
            for i,box in enumerate(boxes):
                crop = im.crop(tuple(z*scale for z in box)).resize((384,294), R)
                panel.paste(crop, (0,i*302))
            pair.append(panel)
        by_size[view + ' hands'] = pair
    return by_size

def build(tag):
    ref = panels('am59')
    new = panels(tag)
    tests = [('Front figure', False, False), ('Three-quarter hands', True, False),
             ('Three-quarter figure', True, True), ('Front hands', False, False),
             ('Three-quarter figure', True, False), ('Front hands', False, True)]
    key = {}
    for n,deck in enumerate(['mica', 'reed']):
        path = Path('blind') / ('measure_play_'+deck)
        path.mkdir(exist_ok=True)
        key[deck] = {}
        for j,(name, flip, same) in enumerate(tests, 1):
            drawing, old = ref[name]
            _, after = new[name]
            a,b = (after,old) if flip != bool(n) else (old,after)
            if same:
                a=b=old if j==3 else after
            choices = [a,drawing,b]
            w,h = drawing.size
            out = Image.new('RGB',(3*w+20,h+28),bg)
            pen = ImageDraw.Draw(out)
            for col, (im, title) in enumerate(zip(choices,('A','Drawing','B'))):
                x = col*(w+10)
                out.paste(im, (x,28))
                pen.text((x+w//2,14), title, font=font(16,True),fill='#293c3c',anchor='mm')
            fn=f'{j:02d}.png'
            out.save(path/fn)
            key[deck][fn] = {'view':name,'new': 'tie' if same else ('A' if flip != bool(n) else 'B')}
    Path('audit/measure_play_key.json').write_text(json.dumps(key,indent=2)+'\n')
if __name__=='__main__':
    import sys
    build(sys.argv[1])
