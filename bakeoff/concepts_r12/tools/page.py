#!/usr/bin/env python3
"""concepts r12 build: new version of docs/pages/concepts_half2_local (open decisions only, newest first).
Media are hard-linked (or encoded) into the page's media/ dir with an r3_ prefix; the r2 page is kept as index_r2.html.
  .venv/bin/python bakeoff/concepts_r12/tools/page.py
"""
import json, os, re, shutil, subprocess
VS = '/home/jade/Documents/vibesong'; P = f'{VS}/docs/pages/concepts_half2_local/'; M = P + 'media/'
V = 'concepts-r3-build-2026-12-04'
GN = f'{VS}/bakeoff/godot_native/out/drawn'; SET = f'{VS}/bakeoff/concepts_r12/godot/out'
ST = f'{VS}/bakeoff/common/bugs/stationery/out'; DK = f'{VS}/bakeoff/common/desk/out'


def run(c): subprocess.run(c, check=True)


def link(src, dst):
    d = M + dst
    if os.path.exists(d): os.remove(d)
    try: os.link(src, d)
    except OSError: shutil.copy(src, d)


def jpg(src, dst, w=None):
    run(['ffmpeg', '-loglevel', 'error', '-y', '-i', src] + (['-vf', f'scale={w}:-2'] if w else []) + ['-q:v', '3', M + dst])


def vid(src, dst):   # 540p h264 for the page
    run(['ffmpeg', '-loglevel', 'error', '-y', '-i', src, '-vf', 'scale=960:540:force_original_aspect_ratio=decrease,pad=960:540:(ow-iw)/2:(oh-ih)/2',
         '-c:v', 'libx264', '-crf', '20', '-pix_fmt', 'yuv420p', '-c:a', 'aac', M + dst])


def hstack(a, b, dst):
    run(['ffmpeg', '-loglevel', 'error', '-y', '-i', a, '-i', b, '-filter_complex', '[0:v]scale=480:270[a];[1:v]scale=480:270[b];[a][b]hstack,pad=960:540:0:135',
         '-map', '1:a?', '-c:v', 'libx264', '-crf', '20', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-shortest', M + dst])


def media():
    os.makedirs(M, exist_ok=True)
    if not os.path.exists(P + 'index_r2.html'): shutil.copy(P + 'index.html', P + 'index_r2.html')
    # battle set
    link(f'{SET}/r12b/r12b.mp4', 'r3_set.mp4')
    for f in ['er/unison_118.0.png', 'er2/unison_118.0.png']:
        if os.path.exists(f'{SET}/{f}'): jpg(f'{SET}/{f}', 'r3_set_eraser_%s.jpg' % ('grimy' if f.startswith('er/') else 'clean'))
    for name, t in [('111.0', 0.85), ('114.8', 4.65), ('116.0', 5.85), ('117.6', 7.45)]:   # frames from the final clip
        run(['ffmpeg', '-loglevel', 'error', '-y', '-ss', str(t), '-i', f'{SET}/r12b/r12b.mp4', '-frames:v', '1', '-q:v', '3', M + f'r3_set_{name}.jpg'])
    # stationery
    jpg(f'{ST}/stationery_sheet.jpg', 'r3_bugs_sheet.jpg', 1600)
    for k in ['lineup_friend_34', 'lineup_drawer_34']: jpg(f'{ST}/render/{k}.png', f'r3_bugs_{k}.jpg')
    for b in ['pin', 'clip', 'nib', 'link', 'bulb']: jpg(f'{ST}/render/close_{b}.png', f'r3_bugs_close_{b}.jpg')
    vid(f'{ST}/render/turntable_lineup.mp4', 'r3_bugs_turn.mp4')
    # eraser + desk
    jpg(f'{DK}/desk_contact_sheet.jpg', 'r3_desk_sheet.jpg', 1600)
    for k in ['final_eraser_grimy_q34', 'final_eraser_clean_q34', 'final_eraser_grimy_close', 'final_stage_close', 'final_books']:
        jpg(f'{DK}/{k}.png', f'r3_{k[6:]}.jpg')
    vid(f'{DK}/eraser_turntable.mp4', 'r3_eraser_turn.mp4')
    # room A
    link(f'{GN}/d1/room.mp4', 'r3_roomA_v1.mp4'); link(f'{GN}/r12/room.mp4', 'r3_roomA_v2.mp4')
    hstack(M + 'r3_roomA_v1.mp4', M + 'r3_roomA_v2.mp4', 'r3_roomA_sbs.mp4')
    for k in [190, 224, 262, 280, 330, 383]:
        f = f'{GN}/r12/act3/f{k:04d}.png'
        if os.path.exists(f): jpg(f, f'r3_roomA_{k}.jpg')


def opts(name, lst, rec=0):
    return '<div class="opts">' + ''.join(f'<label><input type="radio" name="{name}" value="{i}"> {o}' + ('<span class="rec">suggested</span>' if i == rec else '') + '</label>'
                                          for i, o in enumerate(lst)) + f'</div><textarea placeholder="Notes (optional)" data-id="{name}"></textarea>'


def imgs(names, alt=''):
    return ''.join(f'<img class="sheet" src="media/{n}?v={V}" alt="{alt or n}">' for n in names if os.path.exists(M + n))


Q = {
 "set": {"title": "Battle set lookdev: stationery bugs, string-light crowd, tape-roll stage, books at the edges, dance colours",
   "opts": ["Right direction: build it into the real battle (110.4-123.2) next",
            "Right direction, but change things first (say what in the note)",
            "Not yet: rethink the stage / crowd / desk edges"],
   "vids": [["r3_set", "battle set lookdev (Godot)"]], "off": 110.15},
 "bugs": {"title": "The five stationery bugs as built (befriended + drawer state, faults)",
   "opts": ["Yes: these are the bugs", "Yes, with fixes (say which bug and what)", "Redo a bug (say which)"],
   "vids": [["r3_bugs_turn", "lineup turntable (Blender)"]], "off": 0},
 "eraser": {"title": "The Eraser as built (grimy / clean, flat drawn face, sleeve)",
   "opts": ["Yes: this is the Eraser", "Yes, with fixes (say what)", "Redo it (say what)"],
   "vids": [["r3_eraser_turn", "grimy turntable (Blender)"]], "off": 0},
 "roomA": {"title": "Room A with the three rules: puzzles raise, music cleans, dance colours",
   "opts": ["Reads: keep these rules and this tuning", "Rules read, but push the raise wave harder (more pieces in shot)",
            "Too subtle: make each rule bigger", "Something else (note)"],
   "vids": [["r3_roomA_v1", "r1 (before)"], ["r3_roomA_v2", "r3 rules build"], ["r3_roomA_sbs", "side by side: r1 | r3"]], "off": 86.4},
}


def cards():
    c = []
    c.append(f'''
  <div class="card" id="set" data-off="110.15" data-start="0">
    <h3><span class="t">110.15-119.0</span> The dance battle on a test stage, with everything you approved on concepts r2</h3>
    <p class="ctx">A standalone Godot set (not the production battle world yet) on the playthru runner, with the db1 battle motion.
    <b>Bugs:</b> the five stationery bugs, real materials, no pencil lines on them, dancing the same retargeted takes as the proxies (identical skeleton).
    Each starts in its <b>drawer state</b> (graphite dust + its stuck fault) and swaps to <b>befriended</b> the moment it locks onto the beat
    (113.7-116.3, one by one: Bulb, Clip, Nib, Pin, Link), with a burst of its colour at its feet.
    <b>Crowd:</b> the rest of the string of lights draped along the rows (766 bulbs): flaky random flicker, then more and more of them pulse
    on 2 and 4 as the bugs lock in. <b>Desk at the edges only:</b> the stage is a giant masking-tape roll (deck = paper); the SYNTAX and MANUAL
    books stand at the ends of the cavea (first shot). <b>Dance colours:</b> every foot that lands on a beat leaves a coloured-pencil print
    (band from the start, each bug once it is in time); at the unison (116.9) one colour wave goes out over the set.
    Lighting is a late-afternoon stand-in, not the blue-hour colour script yet.</p>
    <div class="bar"><span class="lbl">version</span><button data-v="0">battle set lookdev</button></div>
    <div class="stage"></div>
    <div class="bar"><span class="lbl">jump</span><button data-t="110.2">110.2 the set</button><button data-t="112.07">112.07 bugs' round</button><button data-t="113.68">113.68 locking in</button><button data-t="115.3">115.3 the lights</button><button data-t="116.9">116.9 unison wave</button>
      <span class="lbl" style="margin-left:14px">speed</span><button data-r="1">1x</button><button data-r="0.5">0.5x</button><button data-r="0.25">0.25x</button></div>
    {imgs(['r3_set_111.0.jpg', 'r3_set_114.8.jpg', 'r3_set_117.6.jpg', 'r3_set_eraser_grimy.jpg', 'r3_set_eraser_clean.jpg'])}
    {opts('set', Q['set']['opts'])}
    <details class="more"><summary>Known issues</summary><ul>
      <li>This is a lookdev set: the real battle world (world_bt) is not drawn yet and still has the proxies; porting = swap the cast configs + add the crowd / desk pieces there.</li>
      <li>Bugs: arms raised above the shoulder pass through Pin's and Clip's bodies (shared skeleton's shoulder sits inside the body); their head motion is dropped (no neck).</li>
      <li>Drawer to befriended is a cut swap, not yet the "clean from the feet up" wipe.</li>
      <li>Bugs mostly stand in place in these takes, so their prints are few; most colour comes from the band and the unison wave.</li>
    </ul></details>
  </div>''')
    c.append(f'''
  <div class="card" id="bugs" data-off="0" data-start="0">
    <h3><span class="t">cast</span> Pin, Clip, Nib, Link, Bulb: built</h3>
    <p class="ctx">Hand-modelled at real stationery proportions (library candidates were rejected: their textures print brand text). Shared kit:
    vinyl-wire limbs, map-pin hands, pink pencil-cap eraser shoes, googly eyes with loose pupils. Drawer faults, no labels:
    <b>Pin</b> (off-by-one) a dot slid one place over + a reinforcement ring stuck one hole off; <b>Clip</b> (infinite loop) handles jammed crossed
    in a rubber band; <b>Nib</b> (null pointer) snapped point, lead fragment stuck in the splinters; <b>Link</b> (overflow) extra steel clips tangled
    round its legs; <b>Bulb</b> (flaky) loose tilted bulb, frayed cut cable, dark. Befriended: clean colour, each Link follower its own colour, Bulb lit.</p>
    <div class="bar"><span class="lbl">version</span><button data-v="0">turntable</button></div>
    <div class="stage"></div>
    {imgs(['r3_bugs_lineup_friend_34.jpg', 'r3_bugs_lineup_drawer_34.jpg'] + [f'r3_bugs_close_{b}.jpg' for b in ['pin', 'clip', 'nib', 'link', 'bulb']])}
    {opts('bugs', Q['bugs']['opts'])}
    <details class="more"><summary>Known issues</summary><ul>
      <li>Pin's slid dot reads mainly from the front; the reinforcement ring is the stronger cue.</li>
      <li>Link's tangle clip stretches when its legs split wide. Clip's sides are open like a real binder clip.</li>
      <li>A small smiling mouth was added on each (as in the concept stills); easy to remove.</li>
    </ul></details>
  </div>''')
    c.append(f'''
  <div class="card" id="eraser" data-off="0" data-start="0">
    <h3><span class="t">cast</span> The Eraser: built</h3>
    <p class="ctx">A vinyl block 1.6x taller than wide (1.30 m: chest-high on the band), real rubber, a cream paper sleeve under half its height
    with one blue band and a pencil star, two torn flaps on bones. The face is a flat graphite drawing (sleepy-grumpy in the drawer, awake once
    befriended; swappable decals). The grime is a separate layer that can be wiped: graphite smears with ghost drawings all over (level tiles,
    staircases, columns, a round stage, letter shapes, no readable words). No lettering or date anywhere. Shape keys: squash, wear.</p>
    <div class="bar"><span class="lbl">version</span><button data-v="0">turntable</button></div>
    <div class="stage"></div>
    {imgs(['r3_eraser_grimy_q34.jpg', 'r3_eraser_clean_q34.jpg', 'r3_eraser_grimy_close.jpg', 'r3_desk_sheet.jpg'])}
    {opts('eraser', Q['eraser']['opts'])}
    <details class="more"><summary>Known issues</summary><ul>
      <li>The grime reads a little mauve over the pink (greyer in the concept). Flaps hang straighter than in the concept (pose them).</li>
      <li>Not built yet: the face smudge, the grime wipe animation, rubber translucency.</li>
    </ul></details>
  </div>''')
    c.append(f'''
  <div class="card" id="roomA" data-off="86.4" data-start="1">
    <h3><span class="t">86.4-94.2</span> Room A rebuilt on the three rules</h3>
    <p class="ctx"><b>Puzzles raise:</b> everything 19-160 m from the band now lies flat on the page (BLANK) until the receiver solve (89.68) sends
    a wave that hinges the pieces upright with a spring (watch the far ruins and the island on the sea). <b>Music cleans:</b> unchanged, Max's chord
    ring (89.95) snaps the loose sketch lines clean. <b>Dance colours:</b> the bridge colour now comes only from on-beat footfalls (Jade's steps
    at 92.57 / 92.98 / 94.2), not from her walking path. Same render flags as r1 (<code>--look drawn</code>).</p>
    <div class="bar"><span class="lbl">version</span><button data-v="0">r1 (before)</button><button data-v="1">r3 rules build</button><button data-v="2">side by side</button></div>
    <div class="stage"></div>
    <div class="bar"><span class="lbl">jump</span><button data-t="86.4">86.4 room flat beyond 19 m</button><button data-t="89.6">89.68 raise wave</button><button data-t="89.9">89.95 chord cleans</button><button data-t="92.5">92.56 on-beat steps</button>
      <span class="lbl" style="margin-left:14px">speed</span><button data-r="1">1x</button><button data-r="0.5">0.5x</button><button data-r="0.25">0.25x</button></div>
    {imgs(['r3_roomA_190.jpg', 'r3_roomA_262.jpg', 'r3_roomA_330.jpg'])}
    {opts('roomA', Q['roomA']['opts'])}
    <details class="more"><summary>Known issues (from r1, not fixed this round)</summary><ul>
      <li>Grassy ground still reads as heavy stipple; near walls blurred by depth of field read as blank paper.</li>
      <li>Room A has little dancing, so dance colour here is three prints; the battle set shows the rule at scale.</li>
    </ul></details>
  </div>''')
    return ''.join(c)


def main():
    media()
    old = open(P + 'index_r2.html').read()
    head = old[:old.index('<header>')]
    head = re.sub(r'<title>.*?</title>', '<title>Half 2 concepts, round 3: the build (stationery bugs, Eraser, battle set, Room A rules)</title>', head)
    head = head.replace('</style>', '  details.more { margin-top:8px; color:var(--mute); font-size:14px; }\n</style>')
    tail_src = open(f'{VS}/docs/pages/drawn_look_local/index.html').read()
    tail = tail_src[tail_src.index('\n</main>') + len('\n</main>'):]
    tail = tail.replace('drawn-r1-2026-12-03', V).replace('docs/pages/drawn_look_local', 'docs/pages/concepts_half2_local')
    tail = re.sub(r'const Q=\{.*?\};\n', 'const Q=' + json.dumps(Q) + ';\n', tail, count=1, flags=re.S)
    tail = tail.replace("v.setAttribute('src','media/'+k+'.mp4?v='+V)", "v.setAttribute('src','media/'+k+'.mp4?v='+V)")
    body = f'''<header>
  <h1>Half 2 concepts, round 3: the build</h1>
  <span class="ver">page {V}</span>
  <span class="count" id="count"></span>
  <button class="primary" onclick="exportAnswers()">Copy my answers</button>
</header>
<main>
  <p class="note">2026-12-04. Everything you said yes to on concepts r2, built: the stationery bugs and the Eraser as real 3D models, the battle on a
  test stage with the string-light crowd and the desk at the edges, and Room A rebuilt on the three rules. Open questions only, newest first.
  Click a video, then <b>V</b> = next version, <b>space</b> = play/pause. Pick an option or write a note, then "Copy my answers" and paste into the
  chat. Local page; the r2 page is kept as index_r2.html.</p>
''' + cards() + '\n</main>'
    open(P + 'index.html', 'w').write(head + body + tail)
    print('ok', P + 'index.html', V)


if __name__ == '__main__':
    main()
