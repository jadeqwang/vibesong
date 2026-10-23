# v4.8 brief: critique of v4.7 + acting direction (2026-10-21)

**Status (2026-10-21):** planning only. Nothing has been built, rendered or generated for v4.8 yet, and nothing has been spent.
Jade **agreed with every critique point below** (A1–A11) and added notes on acting, including her own subtext for each singing card (Part B).
Her v4.7 picks (switches in the RESUME v4.7 block) are still to be applied. Do that first, then build v4.8 on top of them.

How the review was done: the full v4.7 cut (`engine/out/review/full_v4.7.mp4`, 540p) was watched as 1 fps contact sheets
(`engine/out/review/full_v4.7_check/sheet_*.jpg` are the same kind of sheet), with 4 fps strips around 0–4, 79–83, 118–122, 137–141 and 172–176 s,
and single frames at 15.2, 46, 95.5 and 155.5 s. There was **no audio**, so every timing claim below needs Jade's ear (she reviews by video:
switchable 540p variants on one page, `docs/pages/p03_timing/` template).

---

## Part A: critique (ranked; Jade agreed to all)

### The big three (most impact per hour)

**A1. The first 3.5 s are almost a still frame.** The pencil leaves the frame by about 1.0 s. From then until about 3.4 s the frame is a quiet
2011 sketch with small dedication text, while the 4-note whistle (0.90 / 1.40 / 1.80 / 2.65) plays over nothing. Those four notes *are*
一笔一画, which is the cleanest way to teach the idea to non-Chinese speakers, and both drops replay that motif.
- Fix: the 2011 page becomes the level. On each whistle note the pencil draws one character in Charlie's graphite, and pixel Jade lands on the 一
  (as in the original script, docs/script.md "COLD OPEN").
- Move the dedication text to the end only. SAVE FILE FOUND 2011 → CONTINUE? already tells the "waited in a drawer" story at 0:07.
  This reverses part of Jade's Pass A decision (dedication on both pages), so confirm with her when it's built (she agreed in principle 2026-10-21).
- Why: Twitter autoplays muted, so the first frame has to move.
- Files: `scenes/act1/cold_open.js` (STRUM_V45 'groove' at :35, the 2011 page), `scenes/act1/paint_run_ship.js`.

**A2. Chorus 1 (0:41–0:55) is the belted hook but the most static stretch.** For about 14 s, three sprites stand in a row in a mostly empty
black frame while a prompt box types. It falls inside the first minute, when retention is decided.
- Make them move: climb the floating pages, run while the prompt types.
- Push the camera in.
- Make "fixtures / functions" at 54.84 a full-frame event, not words on the floor.
- Files: `scenes/act2/chorus.js` (LVL_V45 :278, ENTER_V45 :283). Launch cut 1 (41.0–59.4) uses this section; refresh it afterwards.

**A3. The 画 lock (2:17–2:19) assembles 画 instead of revealing it.** The arc is "we win by changing where we stand," but the camera
stays still and the pieces fly into place. The white trails also already read as the bottom of 画 before the lock.
- Fix: one continuous camera move from a wrong angle into Jade's eye-line, so the chaos snaps into 画 *because of where we stand* on the
  139.70 slam (anamorphic reveal: Felice Varini, Monument Valley). Hide or break up the trails until that angle is reached.
- Beats: band stop 137.47, lone hit 138.905, stop 139.06–139.70, slam 139.70.
- Files: `scenes/act4/main3d.js` (LOCK_V45 :59), `scenes/act4/glyph.js`.

### Performance and emotion

**A4. The two biggest vocal moments get the weakest pictures.**
- Rap verse (1:50–2:03, about 10 syllables/s, Jade's showcase): about half of it is shot from behind Charlie's back and guitar (112–116 s).
  Cut to Jade's face on the four accent hits (111.66 / 114.90 / 118.12 / 121.34), as paper cards or front-facing 3D shots. Files: `scenes/act3/rap.js`, `battle.js`.
- "And everything goes from there," final chorus (from 154.26; the +7-semitone peak): it lands on a still voxel close-up of Jade with a blank face
  (155.5 s, pencil at her ear). The script calls for gang vocals in a wide shot: the heroes, the pink Eraser and the bug-features all singing.
  File: `scenes/act4/main3d.js`.
- Rule for every shot: **voxel figures are for wides and action; paper art is for faces.** Never hold a close-up on a voxel face.

**A5. Let the bridge be quiet.** It's the only stripped section, and right now it plays as a game battle with captions.
- Use BOSS_V47 'coverage', not 'coverage_ui' (`main3d.js` ~:62).
- During the drum dropout (124.5–129.3), stay on one held shot of the color draining away, so the loss registers before the win.

**A6. Tie the Eraser to the drawer.** What keeps projects in drawers is the eraser (self-editing, starting over).
- Put a grey eraser on Charlie's 2011 desk in the opening sketch, and the pink one on the 2026 desk in the outro.
- Age the 2011 page (yellowed paper, a coffee ring, a crossed-out lyric line) so the outro spread reads as "15 years" at a glance.
- Files: `media/act5/tex/page01*` / cold_open page, `scenes/act5/spread.js`, `page11`. Paper edits must stay drawings (nano-banana-pro edit,
  then check canon on any Jade pixels).

### Subtract pass

**A7. Strip the gags and UI.** Seven rounds of notes only ever added things; about 20 kinds of gag or UI text are in the cut now. Candidates to cut:
- the REALITY LV2→LV3 / 100% LOADING HUD over the pencil close-up and the 一笔一画 slam (172–174.4), the setup for the loudest moment
  (`scenes/act4/hud2d.js`, `scenes/act5/hud5.js`);
- the doubled BUG→FEATURE tag at about 118.3;
- "NOT VERY EFFECTIVE..." (0:18);
- one of SHING! / BOING! / SQUEAK.

Keep the gags that pay off later (TIP: COLOR IS HARD TO ERASE pays off on the Eraser's rainbow cheek).
Re-run the v4 UI budget (docs/v4_brief.md "Verification"): no UI during choruses, drops, the flood or the 画 slam.

**A8. Use one subtitle style.** There are still about five: pixel, dark box with a highlighted word, tiny floating lowercase (1:34–1:39,
`verse2_r5.js`, which disappears on a phone), serif on the bridge split-screen, and small handwritten text next to the cards.
Pick the dark box for every sung line, and keep the pixel style only inside CARTRIDGE if Jade prefers it.

### Smaller craft notes

**A9. Flood (1:59.5–2:00.5):** the paint wave reads as a rainbow donut, an object rather than a wave. One high wide shot where grey turns
to color across the whole frame would sell "everything at once" (k09 keyframe). File: `scenes/act3/flood_wave.js`.

**A10. Drop-2 pencil (2:53):** the pink-striped surface reads as a tablecloth. If it's the redeemed Eraser, show that (one establishing frame).

**A11. Eraser looks:** grey in 2D, tan in the 3D boss fight (dusk light?), and in the 2:23 paper card a grey block with realistic eye bags.
Those eye bags are the most AI-uncanny thing left in the video; give the paper Eraser the 2D Eraser's cartoon eyes. Thumbnail: pick **B (terraces)**
over A, because at thumbnail size the voxel figures read as Roblox (`engine/out/launch/`, checkpoint `engine/checkpoints/launch.md`).

### New from Jade (2026-10-21)

**A12. 1:23 walk: more joy.** "The walking is no longer glitchy, which is good, but like, maybe it can be more joyful, like dance moves maybe?"
- Shot: 81.6–86.4 (whistle hook 81.87–86.15), `scenes/act3/turn.js` WALK_V44 'orbit' :115, beat-locked footfalls (track.js follow beats).
- Idea: a dance-walk on the whistle notes. A bounce in every step, Jade's spin or skip on a whistle note, Charlie tipping his hat, Ricky swinging
  the guitar neck up on the accent pair 82.30/83.12 and 85.59/86.41, and someone pulling the others along. Keep the orbit camera.
- Source CC0 dance or strut clips (earlier motion spike used CC0 Quaternius mocap; check licences) or keyframe it. Watch the guitar-hand fix
  (HANDS_V47 'grip') and the hair/pencil rule on Jade.

---

## Part B: acting direction for the singing cards

Jade (2026-10-21): "something about the singing clips feel like a model gave very specific instructions about body movements as opposed to
the way an actor or singer would naturally convey emotion."

### Why the cards feel directed (diagnosis)
1. **The gestures act out the words.** The card 03 prompt (`tools/cutscenes/pb_specs47.py` CARDS['03']) says: "on 'imagination' she lifts one hand
   and taps her temple… on 'is linked' both hands open outward… on 'everyday' she turns back to the camera with a big grin and a nod". The take does exactly that
   (finger up = idea, temple tap = imagination, palms up = linked). That's charades. Real singers don't mime the nouns; the body follows breath and
   music, and the meaning shows in the face.
2. **Too much choreography for the length:** four or five timed moves in 3.6 s. A real take has one intention and at most one change of thought.
3. **The prompt is a checklist** of about 250 words (lip sync, acting beats, face, hair, outfit, camera), and the model works through it item by item.
   Rare-earth's singing prompts (`~/Documents/1-music-shipped/rare-earth-techno-remix/pipeline/seedance_shots.py`) are about 40 words:
   framing + where she looks + one feeling + the setting, e.g. sd02 "she looks up and off to the left at the stars, singing with longing… Slow push-in."
4. **Nobody to sing to.** The outro (3:07) works because she sings *to her friends*: she turns to Charlie, closes her eyes, smiles, turns to Ricky.
   The gestures come from the relationship, not the lyric.
5. **Coordinator's mistake:** the rare-earth lesson "one motivated gesture per phrase" turned into one gesture per word in the v4.7 prompts,
   and `tools/cutscenes/pb_cards47_eval.py` ranked takes partly by "gesture energy" (90th-percentile block flow), which favours the busiest take.

### Principles for v4.8 prompts
- **Situation + objective, not moves.** Who is she singing to, and what does she want from them? Use playable verbs: confide, tease, win over, reassure.
- **One line of subtext per card,** taken from Jade's own subtext below.
- **One shift per shot at most,** usually in the eyes. Name where she looks and the one moment it changes.
- **Let the music drive the body.** A breath before the phrase, shoulders loose with the groove, the biggest moment on the held note, not on a keyword.
- **Allow stillness.** In a close-up, small reads as real.
- **Leave hands unscripted** ("hands relaxed and natural"). Keep only canon guards that have failed before: on card 06, Seedance drops the pencil whenever a
  hand goes to her chest unless told the pencil stays in that hand.
- **Short prompts** (target 60–90 words plus the style and canon lines). Canon comes mostly from the first frame.
- **Lip sync:** one sentence ("She sings the words of the reference audio with precise lip sync"). Drop the per-phoneme lip instructions; keep
  measuring lag with `pb_mouthplot47.py` / `pb_tmplsync.py` only to set the offset.
- **Choose takes by eye, not metrics.** Stop using gesture energy as a score. Jade picks from switchable 540p takes on one page.
- No real photos or video of Jade go to any model (project rule); her subtext in words is the direction input.

### Jade's subtext (verbatim, 2026-10-21) and the direction it gives

**Card 03 · 0:20 "because my imagination is linked to my everyday life"** (paper.p03, 20.1667–23.7667, `paper_inserts.js` CARDS_V47.p03)
> "I'm telling a friend this like we have a shared secret / I'm letting you in on a secret: this whole damn song and video is vibecoded, can you
> believe it? We had a 40-ish second recording with the main ideas and chords in 2011, and Claude helped me write the Chinese lyrics with me doing
> mild editing, and Claude wrote the Suno prompts, and coordinated an entire fleet of models with a Cloudflare API key. I've been shipping one
> professional quality music video per week, the kind of projects that would take a team of humans 3-6 months at a minimum, but it's just me and
> my fleet of robot friends. what the actual heck."
- Partner: the viewer (the lens) as a close friend. Objective: let them in on it. Feeling: conspiratorial delight, barely contained disbelief.
- One shift: a quick sideways glance (is anyone listening?) → back to the lens, and a grin breaks through ("what the actual heck").
- Draft prompt (bun + crossed pencils still; first frame c03/ff03_cur.jpg):
  > A colored-pencil drawing on cream paper comes to life, hand-drawn in every frame. Close-up of the young woman from the first frame, singing straight
  > to the camera as if to a close friend. She's letting you in on a secret she can hardly believe herself: conspiratorial, delighted, leaning in a
  > little as if lowering her voice. Midway she glances to the side, as if checking no one is listening, then back to you, and a disbelieving grin
  > breaks through. Hands relaxed and natural. Slow push-in. One continuous shot, no text. + SING + short canon (bun, X pencils caps up, headphones on neck, patch)

**Card 04 · 0:48 "I just ask myself"** (paper.p04, 48.5667–50.6667, only 2.1 s)
> "I mean, given the context of the video so far, if we were living in a simulation, I'm pretty confident we and our fleet of robot friends could
> vibecode ourselves what we need to test the limits of our reality, right?"
- Not inward searching but a sly, confident dare. Objective: recruit the viewer into the hack. Feeling: playful certainty.
- One shift: considering (eyes on the glowing screen) → to the lens with one eyebrow up and a half-smile: "…right?"
- Draft prompt:
  > …Close-up of the young woman from the first frame, singing, lit by the cool glow of the code screen beside her. She's just realised she and her
  > friends could hack the rules of their own world, and she's pretty sure of it. She glances at the screen, then turns to the camera with one eyebrow
  > raised and a sly half-smile, daring you to agree. Small and confident, mostly in the eyes. Hands relaxed. Slow push-in. One continuous shot, no text.

**Card 05 · 1:47 "世界 是我的舞台 / the world is my stage"** (trio on stage, `scenes/act3/card05.js` CARD05_V47)
> "the surprising effect of success after the first couple videos went viral, and being featured by the XPrize (Rare Earth), and the Blanton Art
> Museum (Orbital Sunrise), the joy of recognition of good art coming so easily, joy and also surprise?"
- Situation: the spotlights come up and the three realise the crowd is cheering *for them*. Feeling: joy with surprise in it, "wait, really?"
- One shift: surprise (eyes out to the lights, a disbelieving laugh, a look to each other) → they sing and play out to the crowd, chins up.
- Draft prompt:
  > …The three friends on a small stage as the spotlights hit them; they realise the crowd out there is cheering for them. Jade sings, surprised and
  > overjoyed, a disbelieving laugh in her eyes; Charlie and Ricky trade a look of "is this really happening?" and grin, still playing. Then all three
  > turn out to the crowd, chins up, riding the music. Hands stay on their guitars. One continuous shot, no text.

**Bridge card · 2:05** (Jade holding the drawing, "一笔一画 都是我的回答 / every stroke is my answer"; `scenes/act4/paper.js` JADE_SING_V47 '+3')
> "yes, intimacy but also like I'm letting the audience in on a mischievous secret"
- Rhymes with card 03: in verse 1 she promised a secret; here, after "it's a painting, and it's also code," she shows it. Build it as the payoff of 0:20.
- Sung softly, almost under her breath, to the drawing in her hands; one shift: she looks up at the lens through her lashes with a knowing little smile
  ("you know what this really is, right?").
- Draft prompt:
  > …Close-up of the young woman from the first frame, singing softly, almost to herself, to the drawing she holds. Intimate and a little mischievous:
  > near the end she looks up at the camera from under her lashes with a knowing smile, as if you two share a secret. Very small movements. Slow push-in.
  > One continuous shot, no text.

**Card 06 · 2:23 "I just ask myself what it is that I need?"** (befriending the Eraser; paper.p06, 143.40–146.197). Jade: "I like your commentary here."
- Situation: talking to a friend who's been having a hard time. Subtext: "you're not in trouble; I'm sorry you were lonely."
- One shift belongs to the Eraser: he can't hold her gaze → looks back at her. Jade does one gesture at most.
- Draft prompt (hair loose, ONE pencil in hand: "the yellow pencil stays in the same hand in every frame, lowered"):
  > …Jade and the big grey eraser creature beside her. She sings to him gently, like to a friend who's been having a hard time: not afraid of him, sorry
  > he's been lonely. Her pencil hangs lowered in one hand the whole time. He can't meet her eyes at first, then slowly looks back at her. Small,
  > warm, unhurried. Slow drift toward the two of them. One continuous shot, no text.
- Also apply A11 here: the Eraser should have cartoon eyes (the 2D design), not the realistic eye bags.

**Outro (3:07):** already works; keep it. It's the reference for what "natural" looks like in this project.

### Process and cost
1. Test on **card 03** first, since the miming is clearest there: 2 directions × 3 takes, Seedance 2.5 480p 5 s (~$0.51 each, ~$3) with the
   current first frame + vocal stem (`media/cutscenes/_work/v47/c03/ff03_cur.jpg`, `voc03_19.60_5s.mp3`, S0 19.60).
   New spec builder `tools/cutscenes/pb_specs48.py` (copy pb_specs47's build(); new short prompt shape).
2. Canon check every take (crop 2–4×, memory jade-character-rules), then lag-measure only to set the offset.
3. Review page: current take vs the new takes, 540p with audio, switchable, keeping the playhead (template docs/pages/p03_timing/).
4. If Jade likes the direction: roll out to 04, 05, bridge, 06 (~$15–20 incl. upscales), same page format.
5. Card 03 keeps its v4.4 timing structure (+0 on "because", +6 after) only if the new take still needs it; re-test offsets by ear.

---

## Part C: suggested order
1. Apply Jade's v4.7 picks (RESUME v4.7 block) and stitch.
2. Acting test on card 03 (B), in parallel with the cheap subtract pass (A7, A8, A5 switch) and A12 walk scoping.
3. A1 cold open, A2 chorus 1, A4 rap + gang vocals: the retention fixes.
4. A3 画 lock camera move, A6 eraser-on-desk + aged page, A9–A11.
5. Full 540p stitch → review page → 1080p master → refresh launch cuts + thumbnail B (A11).

Rules that still apply: no real photos of anyone; title "The Vibe Coding Song (一笔一画)"; end-card wording fixed; canon audit on every Jade frame;
timing calls go to Jade as switchable videos; log every paid gen in media/genlog.jsonl. Disk was ~2.7 GB free on 10-20, so check before rendering.

---

## Part D: acting results (2026-10-21)
- Card 03: Jade picked **A1 at +0** (live, CARDS_V47.p03 = 'v48').
- Roll-out picks: **04 = t2** (excited, open; I had ranked it last), **05 = current (v4.7)**, **bridge = t2** (calm, eyes on you; I had ranked it last), **06 = current (v4.7)**.
  04 t2 and bridge t2 are being finished (upscale, timing variants, switches). Trust her ear over my rankings.
- Jade on 05: "I think the original acting direction is better than the new takes, the surprise doesn't really work. maybe we can try some alternate takes
  where they're getting the crowd pumped up?" Lesson: on a stage, performing IS natural, so the more physical v4.7 direction suits it.
  New takes: the band hyping the crowd (Jade's arm up, mic out to them; Charlie and Ricky step into the light and rock out).
- Jade on 06: "the current is still better than the others, and I'm not quite sure why, even though her body language feels more self centered.
  something about it needs to feel like love, forgiveness, understanding."
  My read: the new takes kept the pencil raised or pointed at him (it reads as a wand or weapon) and she performs at him; the current one is sincere and
  vulnerable (hand and pencil on her chest, eyes closed), which reads as honest even though it's about her.
  New subtext: the Eraser is her own inner critic, the voice that kept projects in a drawer; she makes peace with it: "I know you were only trying to
  protect me. It's okay." Directions: A "it's okay" (tender look, forgiving smile, leans in; he closes his eyes, relieved), B "touch" (her free hand
  rests on his side like comforting an old friend; he leans into it). Sung to him, never to camera; pencil lowered in the same hand every frame.
  This also sets up A6 (the eraser on the desk).

## Part E: v4.7 review results (2026-10-21)
Intros = plate, 1:27 stops = drift, guitar hands = Good, 3:08 jacket = Good (all already live). Cards, 2:07 timing and the boss were unmarked (superseded by v4.8 acting picks and A5).
**A13 (new): Jade dances while Charlie and Ricky play.** Jade: "guitar hands fix is good. just wondering if her choreography while they're playing could be better, like dance moves as good as the shots in rare earth techno remix."
Reference: rare-earth sd12/sd14/sd17/sd18 (sharp K-pop moves that hit every beat, head snaps, point moves, a strong finishing pose). v48_walk builds a beat-locked dance library for 3D Jade + the list of playing shots; the coordinator wires it into act4/act3 shots after the wave (file owners).
