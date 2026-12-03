"""make_page.py -- builds docs/pages/face_quality_local/index.html (open decision cards only; abswitch for the turntables;
?v= cache-busters; versioned media names; version label). Style copied from docs/pages/motion_canon_local."""
import json, re, html, pathlib
ROOT = pathlib.Path('/home/jade/Documents/vibesong'); PAGE = ROOT / 'docs/pages/face_quality_local'
V = 'face-r1-2026-12-03'
style = re.search(r'<style>.*?</style>', (ROOT / 'docs/pages/motion_canon_local/index.html').read_text(), re.S).group(0)
style = style.replace('.stage { width:960px; max-width:100%; aspect-ratio:16/9;', '.stage { width:540px; max-width:100%; aspect-ratio:1/1;')
Q = {
 'route': {'title': 'Which route to a clean game-character face?',
   'ctx': 'Why the faces look "made from a drawing": the eyes, lids and lashes are paint on one scanned skin surface (no eyeballs, '
          'no lids), the texture has the drawing\'s lighting painted in (eye shine, a hair-lock shadow on the cheek, tear-like drips), the face '
          'gets only about 355 px of the 4096 texture, split over hundreds of small pieces, and the head is uneven decimated triangles with '
          'no face rig at all (0 blend shapes, no jaw/eye/lid bones), so she cannot blink, look or sing. Max and Charlie are built the same '
          'way. Turntable: current face vs a $0 prototype of route A (same mesh, brows and lash line; real eyeballs behind the painted '
          'lash line, lids that blink, eyes that follow the camera). Prototype flaws that the real build fixes: the shut lid bulges a little, '
          'a dark gap at the near eye in 3/4, tear drips and cheek shadow still in the texture. Full write-up: docs/face_quality_r1.md.',
   'vids': [['turn_cur', 'current face'], ['turn_pd', 'prototype A: real eyes']],
   'imgs': [['proto_eyes_row_r1', 'Prototype A: front, 3/4, side (same lighting as the diagnosis renders)'],
            ['proto_eyes_expr_r1', 'Prototype A eyes: neutral, half-lid, blink, look left, look up'],
            ['diag_crops_r1', 'Diagnosis close-ups of the current face (albedo = texture only, no lighting)']],
   'more': [['diag_albedo_r1', 'Current face, texture only (no lighting): the baked lighting shows'],
            ['diag_wire_r1', 'Current face wireframe: decimated triangle soup, no loops round the eyes or mouth'],
            ['diag_atlas_r1', 'The face triangles (red) on the 4096 texture: about 0.75 % of it, in many small pieces'],
            ['proto_mpfb_row_r1', 'Why not a MakeHuman base head (route D): it is a realistic base face, so wrapping it to her anime proportions went uncanny'],
            ['proto_mpfb_expr_r1', '... though its free CC0 expression shapes do work (blink, ah, oo, smile); route A borrows parts from it']],
   'opts': ['A: upgrade in place: real eyes + lids, clean face texture, mouth/jaw shapes for singing (about 4-5 agent-days, $0)',
            'B: rebuild the head as a clean retopologised game head with full face shapes (8-12 days, $0; most "made in a 3D modeler", some risk of face-shape drift)',
            'A now, then B later if the singing shots need more',
            'C: toon shading + flipbook face (eye/mouth frames painted from the paper expression sheet, swapped in Godot; 3 days)',
            'Not now: the eyes are good enough, revisit later'],
   'rec': 2},
 'scope': {'title': 'Who gets it, and in what order?',
   'ctx': 'Max and Charlie have the same scan-made faces (painted eyes, baked lighting, no face rig). The tool is written per character '
          'config, so after Jade each one costs about 1.5 extra agent-days on route A.',
   'vids': [], 'imgs': [], 'more': [],
   'opts': ['Jade first; Max and Charlie after she approves hers', 'All three together', 'Jade only (she is the one singing)'],
   'rec': 0},
}
def card(cid, q):
    o = [f'<div class="card" id="{cid}"><h3><span class="t">face r1</span> {html.escape(q["title"])}</h3><p class="ctx">{html.escape(q["ctx"])}</p>']
    if q['vids']:
        o.append('<div class="bar"><span class="lbl">version</span>' + ''.join(f'<button data-v="{i}">{html.escape(l)}</button>' for i, (_, l) in enumerate(q['vids'])) + '</div>')
        o.append('<div class="stage"></div><div class="bar"><span class="lbl">speed</span><button data-r="1">1x</button><button data-r="0.5">0.5x</button><button data-r="0.25">0.25x</button>'
                 '<span class="note" style="margin-left:10px">the blink is at about 40 % of the loop</span></div>')
    for k, cap in q['imgs']:
        o.append(f'<p class="note">{html.escape(cap)}</p><img class="sheet" src="media/{k}.jpg?v={V}" alt="{html.escape(cap)}" onclick="zoom(this)">')
    if q['more']:
        o.append('<details class="more"><summary>More pictures (texture only, wireframe, texture layout, the MakeHuman test)</summary>')
        for k, cap in q['more']:
            o.append(f'<p class="note">{html.escape(cap)}</p><img class="sheet" src="media/{k}.jpg?v={V}" alt="{html.escape(cap)}" onclick="zoom(this)">')
        o.append('</details>')
    o.append('<div class="opts">' + ''.join(f'<label><input type="radio" name="{cid}" value="{i}"> {html.escape(t)}' + ('<span class="rec">suggested</span>' if i == q['rec'] else '') + '</label>' for i, t in enumerate(q['opts'])) + '</div>')
    o.append(f'<textarea placeholder="Notes (optional)" data-id="{cid}"></textarea></div>')
    return ''.join(o)
QJ = {k: {'title': q['title'], 'opts': q['opts'], 'vids': q['vids']} for k, q in Q.items()}
js = (ROOT / 'docs/pages/motion_canon_local/index.html').read_text()
js = js[js.index('let active=null;'):js.index('</script><div id="zoom"')]
js = js.replace("'motion-canon-decisions-'", "'face-quality-decisions-'").replace('docs/pages/motion_canon_local', 'docs/pages/face_quality_local')
doc = f'''<!DOCTYPE html><html><head><meta charset="utf-8"><title>Face quality r1: decisions</title>
{style}</head><body>
<header>
  <h1>Faces: from "made from a drawing" to a clean game character</h1>
  <span class="ver">page {V}</span>
  <span class="count" id="count"></span>
  <button class="primary" onclick="exportAnswers()">Copy my answers</button>
</header>
<main>
  <p class="note">2026-12-03. Open questions only. Click the video, then <b>V</b> = other version, <b>space</b> = play/pause; it keeps the
  playhead. Pick an option or write a note, then "Copy my answers" and paste into the chat. Local page, nothing published. Spent $0.</p>
{''.join(card(k, q) for k, q in Q.items())}
<div id="out"><b>Paste this into the chat:</b><textarea id="outText" readonly></textarea><div><button class="primary" onclick="copyOut()">Copy to clipboard</button> <button onclick="document.getElementById('out').style.display='none'">Close</button> <span id="copied" class="note"></span></div></div>
</main>
<script src="../_lib/abswitch.js"></script>
<script>
const V='{V}'; const Q={json.dumps(QJ)};
{js}</script><div id="zoom" onclick="this.style.display='none'"><img></div></body></html>
'''
(PAGE / 'index.html').write_text(doc); print('wrote', PAGE / 'index.html')
