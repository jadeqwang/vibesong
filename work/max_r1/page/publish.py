#!/usr/bin/env python
"""Build the Max face-match review page (round 1), adapted from the Jade r15 generator.

  work/max_r1/.venv/bin/python work/max_r1/page/publish.py TAG [VERSION_LABEL] [--base BASE_TAG]

Reads  work/max_r1/metric/out/TAG/  (renders + scores.json; optional judge/result.json, expression renders, region/ zooms)
       work/max_r1/metric/out/BASE_TAG/ (optional baseline, third flip side "baseline"; none unless --base is given)
       work/max_r1/metric/ref/calib.json and floor.json (optional), assets/concepts/max_turn_r1/,
       work/max_r1/page/notes.json (text: changed / open / experiment lists, optional verdict, regions_note, region_judges).
Writes docs/pages/max_char_r1_local/index.html and media/ (media is wiped and rebuilt each run).
No GPU, no network. Safe to re-run. Missing optional inputs show "not run yet".
"""
import sys, json, html, subprocess, time
from pathlib import Path
import cv2, numpy as np

ROOT = Path(__file__).resolve().parents[3]
R15 = ROOT / 'work/max_r1'
REF = ROOT / 'assets/concepts/max_turn_r1'
PAGE = ROOT / 'docs/pages/max_char_r1_local'
MEDIA = PAGE / 'media'
BASE_TAG = None   # set by --base
MODEL_LABEL = 'r1'  # what a person sees for the current build
ROUND = MODEL_LABEL[1:] if MODEL_LABEL[:1] == 'r' and MODEL_LABEL[1:].isdigit() else MODEL_LABEL
VERSION = 'max-char-r1-2026-12-04a'
SIZE = 720          # px of every exported square
PAD = 0.25          # crop padding, share of the crop side, each side

VIEWS = [  # (name, label, primary)
    ('head_front', 'Front', True), ('head_q34_l', '3/4 left', True), ('head_q34_r', '3/4 right', True),
    ('head_profile_l', 'Profile left', False), ('head_profile_r', 'Profile right', False),
    ('head_q34_high', '3/4 from above', False), ('head_q34_low', '3/4 from below', False),
    ('head_high_front', 'Front from above', False)]
EXPRS = [('head_front_smile', 'Smile'), ('head_front_sing', 'Sing'),
         ('head_front_blink', 'Blink'), ('head_q34_smile', '3/4 smile'), ('head_q34_sing', '3/4 sing')]

# PASS BAR, engine/checkpoints/jade_char_r15.md (12-04 19:15), same numbers for Max. Do not move.
# key -> (label, unit/help, direction, threshold for primary, overrides {view or 'secondary': threshold}, decimals)
BAR = {
    'iou':          ('Outline', 'silhouette overlap, 1 = identical', '>=', 0.97, {'head_profile_l': 0.96, 'head_profile_r': 0.96}, 3),
    'lm':           ('Landmarks', 'feature positions, % of face height', '<=', 1.5, {}, 2),
    'contour':      ('Dark lines', 'lids, iris, brows, nostrils: distance, % of face height', '<=', 1.0, {}, 2),
    'lips_contour': ('Lip line', 'lip outline distance, % of face height', '<=', 1.0, {}, 2),
    'lpips':        ('Look', 'perceptual difference (LPIPS), 0 = identical', '<=', 0.06, {'secondary': 0.10}, 3),
    'dE.skin':      ('Skin', 'mean colour difference (dE2000)', '<=', 2.0, {}, 1),
    'dE.cheeks':    ('Cheeks', 'mean colour difference (dE2000)', '<=', 2.0, {}, 1),
    'dE.lips':      ('Lips', 'mean colour difference (dE2000)', '<=', 3.0, {}, 1),
    'dE.iris':      ('Iris', 'mean colour difference (dE2000)', '<=', 5.0, {}, 1),
    'dE.brows':     ('Brows', 'mean colour difference (dE2000)', '<=', 5.0, {}, 1),
    'dE.sclera':    ('Eye white', 'mean colour difference (dE2000)', '<=', 8.0, {}, 1),
    'dE_skin_px':   ('Skin px', 'median per-pixel skin colour difference', '<=', 2.5, {}, 1),
    'cover':        ('Compared', 'share of the reference face actually compared', '>=', 0.85, {}, 2),
}
# reported only: extra score-table columns with no bar and no pass/fail colouring. key -> (label, help, decimals)
REPORTED = {
    'iou_head':     ('whole-head IoU', 'whole-head silhouette overlap (hair, face, ears, neck, clothes vs the drawing, above the collar), 1 = identical; reported only, no bar', 3),
}
JUDGE_MAX_CORRECT = 0.65
JUDGE_MIN_TRIALS = 24

# zoomed regions (work/max_r1/metric/out/TAG/region/): display order and names
REGION_ORDER = ['pjaw', 'jaw', 'eye', 'eye2', 'peye', 'pface', 'pear', 'ear', 'ear2', 'hairline', 'hairline2', 'chin', 'nose']
REGION_NAMES = {'eye': 'Right eye', 'eye2': 'Left eye', 'peye': 'Profile eye', 'pface': 'Profile nose, lips, chin',
                'pear': 'Profile ear and temple', 'ear': 'Right ear', 'ear2': 'Left ear', 'hairline': 'Hairline right',
                'hairline2': 'Hairline left', 'chin': 'Chin and jaw', 'nose': 'Nose',
                'pjaw': 'Profile chin, jaw and neck (r4)', 'jaw': 'Chin, jaw and neck (r4, 3x zoom)'}
REGION_VIEW_NAMES = {'head_front': 'front', 'head_q34_l': '3/4 left', 'head_q34_r': '3/4 right',
                     'head_profile_l': 'profile left', 'head_profile_r': 'profile right',
                     'head_q34_high': '3/4 high', 'head_q34_low': '3/4 low', 'head_high_front': 'high front'}


def thr(key, view, primary):
    b = BAR[key]
    if view in b[4]:
        return b[4][view]
    if not primary and 'secondary' in b[4]:
        return b[4]['secondary']
    return b[3]


def get(d, key):
    if d is None:
        return None
    for k in key.split('.'):
        d = d.get(k) if isinstance(d, dict) else None
        if d is None:
            return None
    return d if isinstance(d, (int, float)) and d == d else None


def passes(key, v, t):
    if v is None:
        return None
    return v >= t if BAR[key][2] == '>=' else v <= t


def fmt(v, nd):
    if v is None:
        return '&ndash;'
    s = f'{v:.{nd}f}'
    return s[1:] if s.startswith('0.') and nd >= 2 else s


def load_json(p):
    try:
        return json.loads(Path(p).read_text())
    except (OSError, ValueError):
        return None


def read_img(p):
    """BGR uint8 1024-ish image; alpha composited on mid grey."""
    if not Path(p).is_file():
        return None
    im = cv2.imread(str(p), cv2.IMREAD_UNCHANGED)
    if im is None:
        return None
    if im.dtype != np.uint8:
        im = (im / 257).astype(np.uint8)
    if im.ndim == 2:
        im = cv2.cvtColor(im, cv2.COLOR_GRAY2BGR)
    if im.shape[2] == 4:
        a = im[:, :, 3:4].astype(np.float32) / 255
        im = (im[:, :, :3] * a + 213 * (1 - a)).round().astype(np.uint8)
    return im


def padded_crop(crop, w, h):
    """scores.json crop [x0,y0,x1,y1] -> square padded by PAD each side, shifted/shrunk to stay inside the image."""
    x0, y0, x1, y1 = crop
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    side = min(max(x1 - x0, y1 - y0) * (1 + 2 * PAD), w, h)
    side = int(round(side))
    ax = int(round(min(max(cx - side / 2, 0), w - side)))
    ay = int(round(min(max(cy - side / 2, 0), h - side)))
    return ax, ay, side


def cut(im, box):
    ax, ay, side = box
    h, w = im.shape[:2]
    if (w, h) != (1024, 1024):  # crops are in 1024 px coordinates
        im = cv2.resize(im, (1024, 1024), interpolation=cv2.INTER_AREA)
    c = im[ay:ay + side, ax:ax + side]
    return cv2.resize(c, (SIZE, SIZE), interpolation=cv2.INTER_LANCZOS4 if side < SIZE else cv2.INTER_AREA)


def write_clip(im, dst):
    """One still as a 1 s h264 clip (what ../_lib/abswitch.js switches between)."""
    tmp = dst.with_suffix('.tmp.png')
    cv2.imwrite(str(tmp), im)
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-loop', '1', '-framerate', '10', '-i', str(tmp), '-t', '1',
                    '-vf', 'scale=in_range=pc:out_range=tv:out_color_matrix=bt709,format=yuv420p',
                    '-c:v', 'libx264', '-crf', '10', '-preset', 'slow', '-tune', 'stillimage',
                    '-color_primaries', 'bt709', '-color_trc', 'bt709', '-colorspace', 'bt709', '-color_range', 'tv',
                    '-movflags', '+faststart', '-an', str(dst)], check=True)
    tmp.unlink()


def side_by_side(cells, dst):
    out = []
    for im, label in cells:
        if im is None:
            im = np.full((SIZE, SIZE, 3), 213, np.uint8)
            label += ' (missing)'
        im = im.copy()
        cv2.rectangle(im, (0, 0), (len(label) * 15 + 20, 38), (48, 194, 242), -1)
        cv2.putText(im, label, (10, 27), cv2.FONT_HERSHEY_SIMPLEX, 0.75, (10, 19, 22), 2, cv2.LINE_AA)
        out.append(im)
    cv2.imwrite(str(dst), np.hstack(out), [cv2.IMWRITE_JPEG_QUALITY, 90])


def build_media(tag, scores):
    MEDIA.mkdir(parents=True, exist_ok=True)
    for f in MEDIA.iterdir():  # this folder holds only this script's output
        if f.is_file():
            f.unlink()
    out = R15 / 'metric/out' / tag
    base = R15 / 'metric/out' / BASE_TAG if BASE_TAG else None
    views, exprs, missing = [], [], []
    for name, label, primary in VIEWS:
        ref, ren = read_img(REF / f'{name}.png'), read_img(out / f'{name}.png')
        old = read_img(base / f'{name}.png') if base else None
        crop = (scores.get(name) or {}).get('crop')
        if ref is None or ren is None or not crop:
            missing.append(name)
            continue
        box = padded_crop(crop, 1024, 1024)
        short = name[5:]
        sides = [('ref', ref), ('new', ren)] + ([('base', old)] if old is not None else [])
        cuts = {k: cut(im, box) for k, im in sides}
        for k, im in cuts.items():
            write_clip(im, MEDIA / f'{short}_{k}.mp4')
        side_by_side([(cuts['ref'], 'reference'), (cuts['new'], MODEL_LABEL)] + ([(cuts['base'], 'baseline')] if 'base' in cuts else []), MEDIA / f'{short}_sbs.jpg')
        views.append({'n': short, 'l': label, 'p': primary, 'sides': list(cuts)})
    fb = (scores.get('head_front') or {}).get('crop')
    for name, label in EXPRS:
        ref, ren = read_img(REF / f'{name}.png'), read_img(out / f'{name}.png')
        crop = (scores.get(name) or {}).get('crop') or fb
        if ref is None or ren is None or not crop:
            continue
        box = padded_crop(crop, 1024, 1024)
        short = name[5:]
        cuts = {'ref': cut(ref, box), 'new': cut(ren, box)}
        for k, im in cuts.items():
            write_clip(im, MEDIA / f'{short}_{k}.mp4')
        side_by_side([(cuts['ref'], 'reference'), (cuts['new'], MODEL_LABEL)], MEDIA / f'{short}_sbs.jpg')
        exprs.append({'n': short, 'l': label, 'sides': ['ref', 'new']})
    return views, exprs, missing


def region_sort(region):
    return (REGION_ORDER.index(region) if region in REGION_ORDER else len(REGION_ORDER), region)


def build_regions(tag):
    """4x zoom flips, one entry per region per view. Call after build_media (which wipes MEDIA). [] if none."""
    rdir = R15 / 'metric/out' / tag / 'region'
    if not rdir.is_dir():
        return []
    view_order = [v[0] for v in VIEWS]
    found = []
    for f in rdir.glob('*_ref.png'):
        region, sep, rest = f.name[:-len('_ref.png')].partition('_head_')
        if not sep or not region or not rest:
            continue
        found.append((region, 'head_' + rest))
    found.sort(key=lambda rv: (region_sort(rv[0]), view_order.index(rv[1]) if rv[1] in view_order else len(view_order), rv[1]))
    zooms, score_cache = [], {}
    for region, view in found:
        ref, ren = read_img(rdir / f'{region}_{view}_ref.png'), read_img(rdir / f'{region}_{view}.png')
        if ref is None or ren is None:
            continue
        if region not in score_cache:
            score_cache[region] = load_json(rdir / f'{region}_scores.json') or {}
        v = get(score_cache[region], f'{view}.lpips')
        cuts = {'ref': ref, 'new': ren}
        for k, im in cuts.items():
            if im.shape[:2] != (SIZE, SIZE):
                cuts[k] = cv2.resize(im, (SIZE, SIZE), interpolation=cv2.INTER_AREA)
        n = f'z_{region}_{view[5:]}'
        for k, im in cuts.items():
            write_clip(im, MEDIA / f'{n}_{k}.mp4')
        side_by_side([(cuts['ref'], 'reference'), (cuts['new'], MODEL_LABEL)], MEDIA / f'{n}_sbs.jpg')
        label = f'{REGION_NAMES.get(region, region)}, {REGION_VIEW_NAMES.get(view, view[5:].replace("_", " "))}'
        zooms.append({'n': n, 'l': label, 'sides': ['ref', 'new'], 'r': region,
                      'c': '' if v is None else f'region LPIPS {v:.3f}'})
    return zooms


def region_judges_html(notes):
    """notes.json region_judges {region: text} as a short list; '' if absent. Text is shown as written."""
    rj = notes.get('region_judges')
    if not isinstance(rj, dict) or not rj:
        return ''
    e = html.escape
    items = ''.join(f'<li><b>{e(REGION_NAMES.get(r, str(r)))}:</b> {e(str(rj[r]))}</li>' for r in sorted(rj, key=region_sort))
    return f'<p class="note">Blind judge per region:</p><ul>{items}</ul>'


def table(scores, base, calib):
    e = html.escape
    keys = list(BAR)
    h = ['<table class="sc"><thead><tr><th class="v">View</th>']
    h += [f'<th title="{e(BAR[k][1])}">{e(BAR[k][0])}</th>' for k in keys]
    h += [f'<th title="{e(REPORTED[k][1])}">{e(REPORTED[k][0])}</th>' for k in REPORTED]
    h.append('</tr><tr class="barrow"><th class="v">Bar</th>')
    for k in keys:
        b = BAR[k]
        sym = '&ge;' if b[2] == '>=' else '&le;'
        extra = ''
        if 'secondary' in b[4]:
            extra = f'<br><span class="m">others {sym} {fmt(b[4]["secondary"], 2)}</span>'
        elif b[4]:
            extra = f'<br><span class="m">profiles {sym} {fmt(next(iter(b[4].values())), 2)}</span>'
        h.append(f'<th>{sym} {fmt(b[3], 2)}{extra}</th>')
    h += ['<th><span class="m">no bar</span></th>' for k in REPORTED]
    h.append('</tr></thead><tbody>')
    n_ok = n_all = 0
    for name, label, primary in VIEWS:
        s, o = scores.get(name), base.get(name)
        if s is None:
            continue
        h.append(f'<tr class="{"pri" if primary else "sec"}"><th class="v">{e(label)}'
                 f'<br><span class="m">{"primary" if primary else "secondary"}</span></th>')
        for k in keys:
            t, nd = thr(k, name, primary), BAR[k][5]
            v, ov = get(s, k), get(o, k)
            ok, ook = passes(k, v, t), passes(k, ov, t)
            if primary and ok is not None:
                n_all += 1
                n_ok += bool(ok)
            cls = 'na' if ok is None else ('ok' if ok else 'no')
            ocls = '' if ook is None else ('ook' if ook else 'ono')
            word = '' if ok is None else (' pass' if ok else ' fail')
            h.append(f'<td class="{cls}" title="{e(BAR[k][0])}, {e(label)}: bar {BAR[k][2]} {t}">' +
                     (f'<span class="o {ocls}">{fmt(ov, nd)}</span> &rarr; ' if base else '') + f'<b>{fmt(v, nd)}</b><span class="w">{word}</span></td>')
        for k, (rl, _, nd) in REPORTED.items():
            h.append(f'<td title="{e(rl)}, {e(label)}: reported only, no bar">' +
                     (f'<span class="o">{fmt(get(o, k), nd)}</span> &rarr; ' if base else '') + f'<b>{fmt(get(s, k), nd)}</b></td>')
        h.append('</tr>')
        rd, sh = (calib.get('redraw') or {}).get(name), (calib.get('shift') or {}).get(name)
        if rd or sh:
            h.append('<tr class="fl"><th class="v">noise floor</th>')
            for k in keys:
                nd = BAR[k][5]
                h.append(f'<td>{fmt(get(rd, k), nd)} / {fmt(get(sh, k), nd)}</td>')
            for k, (_, _, nd) in REPORTED.items():
                h.append(f'<td>{fmt(get(rd, k), nd)} / {fmt(get(sh, k), nd)}</td>')
            h.append('</tr>')
    h.append('</tbody></table>')
    return ''.join(h), n_ok, n_all


def floor_line(floor):
    """Reference floor: ortho-fit rms of the landmark model to the drawing itself, % of face height, per view."""
    o = (floor or {}).get('ortho') if isinstance(floor, dict) else None
    if not o:
        return '<p class="note">Reference floor: <span class="pend">not run yet</span>.</p>'
    names = {n: l for n, l, _ in VIEWS}
    parts = [f'{html.escape(names.get(n, n))} {get(v, "rms_pct"):.2f}' for n, v in o.items() if get(v, 'rms_pct') is not None]
    fh = get(floor, 'face_height_px')
    return ('<p class="note">Reference floor (landmark fit of an ideal orthographic head to the drawing itself, rms, % of face height'
            + (f'; face height {fh:.1f} px' if fh else '') + f'): {"; ".join(parts)}. Landmark scores near these cannot be told from drawing noise.</p>')


def judge_line(tag):
    j = load_json(R15 / 'metric/out' / tag / 'judge/result.json')
    if not j or not j.get('trials'):
        return '<span class="pend">not run yet</span> for this build.', None
    n, k = int(j['trials']), int(j.get('correct', 0))
    share = k / n
    ok = share <= JUDGE_MAX_CORRECT and n >= JUDGE_MIN_TRIALS
    why = '' if n >= JUDGE_MIN_TRIALS else f' Too few trials (needs {JUDGE_MIN_TRIALS}).'
    s = (f'<b class="{"okt" if ok else "not"}">{"pass" if ok else "fail"}</b>: picked the render correctly in {k} of {n} '
         f'trials ({share * 100:.0f} %). Bar: at most {JUDGE_MAX_CORRECT * 100:.0f} % over at least {JUDGE_MIN_TRIALS} trials; '
         f'50 % is pure guessing.{why}')
    if j.get('notes'):
        s += f'<br><span class="m">Judges noted: {html.escape(str(j["notes"]))}</span>'
    return s, ok


def ul(items):
    if not items:
        return '<p class="pend">not run yet</p>'
    if isinstance(items, str):
        items = [items]
    return '<ul>' + ''.join(f'<li>{html.escape(str(i))}</li>' for i in items) + '</ul>'


CSS = """
:root{--paper:#f6f1e6;--ink:#2b2824;--mute:#6f675c;--gold:#b48a2c;--line:#d9cfbd;--done:#5a7a4a;--bad:#a8432f}
*{box-sizing:border-box}
body{margin:0;background:var(--paper);color:var(--ink);font:16px/1.5 Georgia,"Iowan Old Style",serif}
header{position:sticky;top:0;z-index:60;background:rgba(246,241,230,.96);border-bottom:1px solid var(--line);padding:12px 28px;display:flex;gap:18px;align-items:center;flex-wrap:wrap}
header h1{font-size:20px;margin:0;font-weight:normal;letter-spacing:.02em}
header .ver{color:var(--gold);font:13px ui-monospace,Menlo,monospace}
header button.primary{margin-left:auto}
button{font:inherit;font-size:14px;padding:6px 14px;border:1px solid var(--ink);background:#fffaf0;cursor:pointer;border-radius:3px}
button.primary{background:var(--ink);color:var(--paper)}
button[aria-pressed=true]{background:var(--gold);border-color:var(--gold);color:#fff}
main{max-width:1420px;margin:0 auto;padding:10px 28px 80px}
.card{background:#fffdf7;border:1px solid var(--line);border-left:4px solid var(--gold);margin:16px 0;padding:16px 20px;border-radius:3px}
.card.answered{border-left-color:var(--done)}
.card h3{margin:0 0 6px;font-size:18px;display:flex;gap:10px;align-items:baseline;flex-wrap:wrap}
.card h3 .t{color:var(--gold);font-size:15px;font-family:ui-monospace,Menlo,monospace}
.card h4{margin:18px 0 4px;font-size:15px;font-weight:normal;color:var(--mute);text-transform:uppercase;letter-spacing:.06em}
.card ul{margin:4px 0 8px;padding-left:22px}
.ctx,.note,.m{color:var(--mute)} .ctx{font-size:15px;margin:0 0 10px} .note{font-size:14px} .m{font-size:12px}
.pend{color:var(--mute);font-style:italic}
.bar{margin:8px 0;display:flex;flex-wrap:wrap;gap:6px;align-items:center}
.bar .lbl{color:var(--mute);font-size:13px;margin:0 2px 0 8px} .bar .lbl:first-child{margin-left:0}
.bar button{font-size:13px;padding:4px 10px}
.stage{background:#d5d4d4;aspect-ratio:1;cursor:pointer}
#stage,#zstage{width:min(100%,720px)} #xstage{width:min(100%,420px)} #zcap{min-height:1.5em;margin:4px 0}
.grid{display:grid;gap:6px;margin:6px 0;grid-template-columns:repeat(2,1fr)}
figure{margin:0} figure img{width:100%;display:block;border:1px solid var(--line);cursor:zoom-in}
figcaption{font-size:12.5px;color:var(--mute);text-align:center;padding:2px 0 4px}
.q{margin-top:12px;padding-top:8px;border-top:1px dotted var(--line)} .q .qt{font-weight:bold;margin-bottom:2px}
.opts label{display:block;padding:3px 0;cursor:pointer}
textarea{width:100%;min-height:44px;font:inherit;font-size:14px;padding:6px 8px;border:1px solid var(--line);background:#fff;margin-top:6px}
.tw{overflow-x:auto}
table.sc{border-collapse:collapse;font:12px/1.35 ui-monospace,Menlo,monospace;margin:6px 0;white-space:nowrap}
table.sc th,table.sc td{border:1px solid var(--line);padding:4px 3px;text-align:center;font-weight:normal}
table.sc thead th{background:#fbf3df} table.sc th.v{text-align:left;font-family:Georgia,serif;font-size:14px}
table.sc tr.sec th.v{color:var(--mute)}
table.sc td.ok{background:#e3eeda} table.sc td.no{background:#f6ddd5} table.sc td.na{color:var(--mute)}
table.sc td .o{color:var(--mute)} table.sc td .o.ono{text-decoration:underline dotted var(--bad)}
table.sc td .w{display:block;font-size:10.5px;color:var(--mute);text-transform:uppercase;letter-spacing:.05em}
table.sc tr.fl td,table.sc tr.fl th.v{font-size:11px;color:var(--mute);padding:1px 7px;border-top:none;font-family:ui-monospace,Menlo,monospace}
.okt{color:var(--done)} .not{color:var(--bad)}
.sw{display:inline-block;width:12px;height:12px;border:1px solid var(--line);vertical-align:-1px}
details{margin:16px 0} summary{cursor:pointer;color:var(--mute)}
#zoom{position:fixed;inset:0;background:rgba(20,18,15,.92);display:none;align-items:center;justify-content:center;z-index:70;cursor:zoom-out}
#zoom img{max-width:96vw;max-height:94vh}
#out{position:fixed;inset:15vh 15vw;background:#fffdf7;border:1px solid var(--ink);z-index:71;display:none;padding:16px;flex-direction:column;gap:8px}
#out textarea{flex:1;font-family:ui-monospace,Menlo,monospace;font-size:13px}
footer{margin-top:40px;border-top:1px solid var(--line);padding-top:10px;color:var(--mute);font-size:14px}
code{font:13px ui-monospace,Menlo,monospace}
"""

JS = r"""
const M=n=>'media/'+n+'?v='+encodeURIComponent(BUST);
document.getElementById('ver').textContent='page '+V+' / build '+TAG;
const SIDE={ref:'reference',new:MODEL,base:'baseline'};
function zoom(i){const z=document.getElementById('zoom'); z.firstChild.src=i.src; z.style.display='flex';}
document.querySelectorAll('img[data-m]').forEach(i=>{const n=i.dataset.m; i.onclick=()=>zoom(i); i.src=M(n);});

/* flip stage: one-frame clips stacked by ../_lib/abswitch.js, so every switch is at identical framing.
   opt (optional): {group: word before the entry buttons, cap: id of an element that shows the selected entry's caption (entry.c)} */
function flipStage(stageId,barId,list,sides,keys,opt){
  const stage=document.getElementById(stageId), bar=document.getElementById(barId); if(!stage||!list.length)return;
  opt=opt||{}; const cap=opt.cap?document.getElementById(opt.cap):null;
  const ab=ABSwitch.create({stage:stage,version:BUST}); const els={}, vb=[], sb=[]; let view=list[0].n, side='ref', last='new';
  const l1=document.createElement('span'); l1.className='lbl'; l1.textContent=opt.group||'view'; bar.appendChild(l1);
  list.forEach(o=>{o.sides.forEach(t=>{const v=document.createElement('video'); v.muted=true; v.loop=true; v.setAttribute('playsinline','');
      v.setAttribute('src',M(o.n+'_'+t+'.mp4')); ab.add(v,o.l+' / '+SIDE[t]); els[o.n+'|'+t]=v;});
    const b=document.createElement('button'); b.textContent=o.l+(o.p?' *':''); b.onclick=()=>{view=o.n; go();}; bar.appendChild(b); vb.push([o.n,b]);});
  const l2=document.createElement('span'); l2.className='lbl'; l2.textContent='show'; bar.appendChild(l2);
  sides.forEach(t=>{const b=document.createElement('button'); b.textContent=SIDE[t]; b.onclick=()=>{set(t);}; bar.appendChild(b); sb.push([t,b]);});
  const f=document.createElement('button'); f.className='primary'; f.textContent='Flip'; bar.appendChild(f);
  function set(t){if(t!=='ref')last=t; side=t; go();}
  function flip(){set(side==='ref'?last:'ref');}
  f.onclick=flip;
  function go(){let t=side; if(!els[view+'|'+t])t='ref';
    ab.show(els[view+'|'+t],{keep:false,play:false});
    vb.forEach(([n,b])=>b.setAttribute('aria-pressed',n===view)); sb.forEach(([n,b])=>{b.setAttribute('aria-pressed',n===t); b.disabled=!els[view+'|'+n];});
    if(cap){const o=list.find(o=>o.n===view); cap.textContent=(o&&o.c)||'';}}
  ab.start(els[view+'|'+side]); go();
  stage.addEventListener('click',flip);
  if(keys)window.addEventListener('keydown',e=>{
    if(e.repeat||e.ctrlKey||e.metaKey||e.altKey||/INPUT|TEXTAREA|SELECT/.test((e.target&&e.target.tagName)||''))return;
    const r=stage.getBoundingClientRect(); if(r.bottom<=0||r.top>=innerHeight)return;
    if(e.code==='Space'){e.preventDefault(); flip();}
    else if(e.key>='1'&&e.key<=String(sides.length)){set(sides[+e.key-1]);}
    else if(e.key==='ArrowRight'||e.key==='ArrowLeft'){const i=list.findIndex(o=>o.n===view); view=list[(i+(e.key==='ArrowRight'?1:list.length-1))%list.length].n; go();}
  },true);
}
{const s=document.createElement('script'); s.src='../_lib/abswitch.js?v='+encodeURIComponent(BUST);
 s.onload=()=>{flipStage('zstage','zbar',ZOOMS,['ref','new'],false,{group:'region',cap:'zcap'}); flipStage('stage','sbar',VIEWS,HASBASE?['ref','new','base']:['ref','new'],true); flipStage('xstage','xbar',EXPRS,['ref','new'],false);};
 s.onerror=()=>{document.getElementById('stage').textContent='could not load ../_lib/abswitch.js; use the side-by-side pictures below';}; document.body.appendChild(s);}

/* answer: saved in this browser under the page version, exported as plain text */
const KEY='max-char-r1-decisions-'+V; let state={}; try{state=JSON.parse(localStorage.getItem(KEY)||'{}');}catch(e){}
const q=document.querySelector('.q'), ta=q.querySelector('textarea'), radios=[...q.querySelectorAll('input[type=radio]')];
if(state.pick!=null&&radios[state.pick])radios[state.pick].checked=true; ta.value=state.note||'';
function save(){const i=radios.findIndex(r=>r.checked); state={pick:i<0?null:i,note:ta.value}; try{localStorage.setItem(KEY,JSON.stringify(state));}catch(e){}
  document.getElementById('c_decide').classList.toggle('answered',i>=0);}
radios.forEach(r=>r.onchange=save); ta.oninput=save; save();
function exportAnswers(){const i=radios.findIndex(r=>r.checked);
  const t='Answers, page '+V+' (build '+TAG+')\n- Is the '+MODEL+' face close enough to move on: '+(i<0?'(no answer)':radios[i].parentNode.textContent.trim())+(ta.value.trim()?'\n  Note: '+ta.value.trim():'')+'\n';
  document.getElementById('outText').value=t; document.getElementById('out').style.display='flex';}
function copyOut(){const t=document.getElementById('outText'); t.select(); (navigator.clipboard?navigator.clipboard.writeText(t.value):Promise.reject()).catch(()=>document.execCommand('copy')).finally(()=>{document.getElementById('copied').textContent='copied';});}
"""


def main():
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    global BASE_TAG
    args = sys.argv[1:]
    if '--base' in args:
        i = args.index('--base')
        BASE_TAG = args[i + 1] if i + 1 < len(args) else sys.exit('--base needs a TAG')
        del args[i:i + 2]
    tag = args[0]
    version = args[1] if len(args) > 1 else VERSION
    out = R15 / 'metric/out' / tag
    scores = load_json(out / 'scores.json')
    if scores is None:
        sys.exit(f'no scores.json in {out}')
    base = (load_json(R15 / 'metric/out' / BASE_TAG / 'scores.json') or {}) if BASE_TAG else {}
    floor = load_json(R15 / 'metric/ref/floor.json')
    calib = load_json(R15 / 'metric/ref/calib.json') or {}
    notes = load_json(Path(__file__).with_name('notes.json')) or {}
    views, exprs, missing = build_media(tag, scores)
    zooms = build_regions(tag)
    ML = html.escape(MODEL_LABEL)
    baseword = ' and the baseline blockout-wrap model' if BASE_TAG else ''
    keys_help = f'1, 2, 3 = reference, {ML}, baseline' if BASE_TAG else f'1, 2 = reference, {ML}'
    cellhead = f'baseline ({html.escape(BASE_TAG)}) &rarr; <b>{ML}</b>' if BASE_TAG else f'<b>{ML}</b>'
    dotted = 'a dotted underline marks a baseline value that missed.' if BASE_TAG else ''
    fl = floor_line(floor)
    tbl, n_ok, n_all = table(scores, base, calib)
    judge, judge_ok = judge_line(tag)
    e = html.escape
    bust = f'{version}.{tag}.{int(time.time())}'
    verdict = e(str(notes['verdict'])) if notes.get('verdict') else '<span class="pend">not run yet</span>'
    if n_all:
        tally = (f'Primary views: {n_ok} of {n_all} scored cells meet the bar'
                 + ('.' if n_ok < n_all else ', so the measured part of the bar is met.'))
    else:
        tally = 'No primary view was scored.'
    xcard = ''
    if exprs:
        xcard = ('<h4>Expressions (reported only, not part of the bar)</h4><div class="bar" id="xbar"></div>'
                 '<div class="stage" id="xstage"></div>')
    zcard = fullhead = ''
    if zooms:
        znote = f'<p class="ctx">{e(str(notes["regions_note"]))}</p>' if notes.get('regions_note') else ''
        zcard = (f'<h4>Zoomed regions</h4>{znote}<div class="bar" id="zbar"></div><div class="stage" id="zstage"></div>'
                 f'<p class="note" id="zcap"></p>'
                 f'<p class="note">Each region at 4x zoom. Click the picture to flip reference / {ML}. '
                 f'The score is the perceptual difference inside that region only, 0 = identical.</p>'
                 f'{region_judges_html(notes)}')
        fullhead = '<h4>Full face</h4>'
    sbs = ''.join(f'<figure><img data-m="{v["n"]}_sbs.jpg" alt="{e(v["l"])}: reference, {ML}{", baseline" if "base" in v["sides"] else ""}">'
                  f'<figcaption>{e(v["l"])}{" (4x zoom)" if v in zooms else ""}</figcaption></figure>'
                  for v in views + exprs + zooms)
    miss = f'<p class="note">Not rendered for this build: {e(", ".join(missing))}.</p>' if missing else ''
    page = f"""<!DOCTYPE html><html><head><meta charset="utf-8"><title>Max 3D character: face match, round {e(ROUND)}</title><link rel="icon" href="data:,">
<!-- generated by work/max_r1/page/publish.py {e(tag)}; do not edit by hand -->
<script>const V={json.dumps(version)}, TAG={json.dumps(tag)}, BUST={json.dumps(bust)}, MODEL={json.dumps(MODEL_LABEL)};
const HASBASE={json.dumps(bool(BASE_TAG))};
const VIEWS={json.dumps(views)}, EXPRS={json.dumps(exprs)}, ZOOMS={json.dumps(zooms)};</script>
<style>{CSS}</style></head><body>
<header><h1>Max 3D character: face match, round {e(ROUND)}</h1><span class="ver" id="ver"></span>
<button class="primary" onclick="exportAnswers()">Copy my answer</button></header>
<main>
<p class="note">2026-12-04, round {ML}. One open question. Each 3D render uses the camera solved for that turnaround drawing, so reference and render sit at identical framing. Face only: hair and outfit are not being judged. Local page, nothing published.</p>

<div class="card" id="c_decide"><h3><span class="t">{ML}</span> Is the {ML} face close enough to the turnaround to move on?</h3>
<p class="ctx">Next would be hair, outfit and expressions. Pick a view, then flip between the approved turnaround drawing, the new {ML} model{baseword}.</p>
<p class="ctx"><b>Verdict so far:</b> {verdict}</p>
{zcard}{fullhead}<div class="bar" id="sbar"></div>
<div class="stage" id="stage"></div>
<p class="note">Click the picture or press space to flip reference / render. Keys {keys_help}. Arrow keys change the view. The yellow label names what is showing. * = primary view.</p>
{miss}{xcard}
<div class="q"><div class="qt">Close enough to move on to hair, outfit and expressions?</div><div class="opts">
  <label><input type="radio" name="max" value="0"> Yes, move on</label>
  <label><input type="radio" name="max" value="1"> Not yet: keep working on the face (say what below)</label>
  <label><input type="radio" name="max" value="2"> Something else (say below)</label>
</div><textarea placeholder="Notes (optional)"></textarea></div>

<h4>Scores per view</h4>
<p class="note">Each cell: {cellhead}. <span class="sw" style="background:#e3eeda"></span> {ML} meets the bar, <span class="sw" style="background:#f6ddd5"></span> {ML} misses it; {dotted} The small row under each view is the noise floor, written re-draw / shift: the same score between two drawings of the same view (re-draw) and between the drawing and itself moved slightly (shift). A score at the floor cannot get better. &ndash; = not measurable in that view. Hover a column head for what it measures.</p>
<div class="tw">{tbl}</div>
{fl}
<p class="note">{tally} The bar counts on the three primary views. Scores are taken against the turnaround with its freckles removed (canon: no freckles).</p>

<h4>Blind judge</h4>
<p>{judge}</p>

<h4>What changed</h4>
{ul(notes.get('changed'))}
<h4>Open issues</h4>
{ul(notes.get('open'))}
<h4>Experiment note</h4>
{ul(notes.get('experiment'))}
<p><a href="http://127.0.0.1:8765/jade_char_local/viewer.html">Open the 3D viewer</a> (button "Max r1"; drag to turn the model). The same process on Jade: <a href="../jade_char_r15_local/">Jade r15 page</a>.</p>

<details><summary>Side-by-side pictures (reference, {ML}{', baseline' if BASE_TAG else ''}) if the flip does not work</summary>
<div class="grid">{sbs}</div></details>
</div>

<footer>Rebuild: <code>work/max_r1/.venv/bin/python work/max_r1/page/publish.py TAG [VERSION] [--base m1]</code>. Text comes from <code>work/max_r1/page/notes.json</code>. Bar and log: <code>engine/checkpoints/max_char_r1.md</code> (pass bar numbers as in <code>jade_char_r15.md</code>). The flip clips in <code>media/</code> are not in git.</footer>
<div id="out"><b>Paste this into the chat:</b><textarea id="outText" readonly></textarea><div><button class="primary" onclick="copyOut()">Copy to clipboard</button> <button onclick="document.getElementById('out').style.display='none'">Close</button> <span id="copied" class="note"></span></div></div>
</main>
<div id="zoom" onclick="this.style.display='none'"><img></div>
<script>{JS}</script>
</body></html>
"""
    (PAGE / 'index.html').write_text(page)
    print(f'page: {PAGE / "index.html"}  version {version}  build {tag}')
    print(f'views: {len(views)}  expressions: {len(exprs)}  zoomed regions: {len(zooms)}  missing: {missing or "none"}  '
          f'primary cells passing: {n_ok}/{n_all}  judge: {"pending" if judge_ok is None else ("pass" if judge_ok else "fail")}  '
          f'notes.json: {"yes" if notes else "missing (pending)"}')


if __name__ == '__main__':
    main()
