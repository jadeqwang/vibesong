# Art direction: the second half (the 3D world), with total freedom

Fable 5.2, 2026-12-03, on Jade's ask ("if you were to art-direct the best possible version of the second half, what would you do?").
Order: what I studied, ideas, critique, ranking, then a pointer to the build brief (`docs/art_direction_half2_brief.md`).
Nothing here is built. No money spent, no renders run, no other files touched.

## 0. What I studied, and the limits

- `engine/out/review/full_v4.8.mp4` as contact sheets: every 2 s for the whole song, every 0.5 s for 74-96 s, every 0.8 s for the rap
  (108-124 s), every 2 s for 124-164 s. The Godot clips `godot_drop3`, `godot_v2st1` on `docs/pages/godot_drop_local`, plus two full-size frames.
- Concept keyframes k01-k13 (`keyframes/concepts/contact_sheet.jpg`).
- `docs/bible.md`, `docs/script.md`, the lyrics, `game_design_acts3-5.md`, `game_design_half2_r5.md`, `v47_boss_design.md`,
  `half2_cinematic_pass.md`, `motion_canon_act3.md`, the bottom of `docs/decisions.md`, `handoff_2026-12-03_round10.md`, and the
  character / acting / face memories.
- Limits: I looked at stills, not motion, and did not listen to the audio (timings are from `script.md` and the measured cues in the
  design docs). So my notes on composition, colour, story and legibility are firm; my notes on how the motion feels are second-hand
  from the docs. I did not open the real band photos (not needed for this pass).

## 1. Ideas (everything, freely)

### 1.1 The one sentence the second half should be

**The level ran out because the song was never finished. The 3D world is the unwritten part of Charlie's 2011 notebook, and the three
of them stay up all night finishing it together.**

Everything below hangs on that. It gives the half a place (inside the notebook), a clock (one night, afternoon to sunrise), a villain
with a reason (the Eraser is what keeps drafts in drawers), and a payoff that belongs to the frame story instead of sitting after it.

### 1.2 Three rules that make it one world

1. **Fixtures are 2011, functions are 2026.** Graphite, cream paper and construction lines are Charlie's draft. Colour is what Jade adds.
   The chorus already says it (Fixtures 打底 functions 上色). The viewer never needs it explained, but every design choice follows it:
   the unpainted world is not "ruins" (finished things that decayed), it is a **draft** (things not finished yet).
2. **What you pay attention to resolves.** Colour, detail and life arrive where the heroes look, touch and care. A cypress Jade flicks
   turns green *and* gets finer. A bug that is seen properly stops glitching. "Everything I love about life just blossoms" is the rule
   of the renderer.
3. **Friendship is sync.** Nobody is beaten. A bug is "buggy" because it is out of time with everyone else; it becomes a friend when
   it is in time. The same for the Eraser: it becomes a friend when it is asked to do its real job for someone.

### 1.3 The 2D to 3D turn (79.87 to 83.0)

What the turn should make people feel: "it was flat, and it never had to be."

- **The silence (79.87 to 80.805, 0.935 s).** The three sprites hang at the top of the 出发 ramp. All motion stops. Then the camera does
  the one thing it has never done in 80 seconds: it **slides sideways**. The sprites turn out to be paper-thin cards. The black void
  with its blueprint grid turns out to be a flat black board standing behind them, and warm light leaks round its edge and rakes across
  the sprites. Nothing else moves.
- **The drop (80.805).** The black board **falls backwards like a stage flat** and slams down. That slam is the kick. Where it lands
  it *is* the causeway: the side-view level has become a road seen from above. Sun floods the frame. The camera keeps going round to
  behind the heroes in the same move, and in the air they thicken from card, to voxels, to their smooth bodies in about six frames,
  then land with real weight (mocap landing, dust, hair and cargo straps settling on springs).
- **The world unfolds like a pop-up book (81.4 to 86.4, the whistle hook).** As the trio walk forward, colonnades, stairs and
  cypresses **hinge up out of the flat ground** ahead of them, one structure per whistle note and accent hit. It rhymes with the cold
  open ("the level draws itself under her feet"), now in depth. The rainbow 出发 stays standing behind them as a monument (the current cut
  already does this, keep it).
- Why a falling flat and a pop-up, not the current tile shatter: one object, one motion, readable in a second, and it sets up the
  ending (the book closes, 1.10). The shatter is busy and hides the reveal behind confetti.
- One continuous shot from 79.87 to about 86.4. No cut until FIXTURES. A game engine makes this easy and it is the most rewatched
  eight seconds of the video.
- HUD: the `LV1 → LV2` bar hits 100% on the last hit before the silence, then the HUD itself falls off the screen with the flat.
  Half 2 starts with no UI at all.

### 1.4 World design and art style

- **A draft you can walk in.** Keep the Mediterranean, Talos-like silhouette that is already built and approved (colonnades, terraces,
  sea, cypresses). Change what it is made of: cream paper and plaster, with **graphite construction lines that run past the geometry**
  (perspective guides converging at the horizon, centre lines on columns, a half-drawn temple whose far columns are only lines).
  Margin notes in handwriting where the draft gave up: `verse 2 ??`, `bridge: TBD`, `more here`. Where the world truly ends, the ground
  is blank ruled notebook paper.
- **The only saturated things before the flood**: the sky, the sea, the heroes, and what they have touched. This is k07's palette
  (cobalt sea, amber sun, cream stone) and the current cut does not have it.
- **Puzzle parts are colour-coded by hero** so a room reads in seconds: Max = cyan-blue (his shirt stripes; his beam, receivers,
  anything sound-powered), Charlie = amber-tan (his hat; plates, weights, anything a hat can hold), Jade = orange and rainbow (her
  jacket stripes; strokes, bridges). A lit receiver ring is cyan, a held plate glows amber, the door lamps count 1-2-3 on beats.
- **Voxels are the "unresolved" state, not the house style.** The smooth cast now stands next to chunky voxel cypresses and voxel
  bugs, and it reads as two games. Make that the rule-2 story: far and untouched things are blocky; a touched cypress resolves into a
  smooth stylised tree as it takes colour; a befriended bug resolves into a smooth, cute creature. After the 119 flood nearly
  everything near the heroes is resolved. Drop 2 then takes the last step to photoreal, as already approved.
- **One real place.** Build the half's route as one continuous island so the drop-2 aerial shows the real set: the causeway, the
  amphitheatre, the place where the Eraser skidded. At minimum, drop those landmarks into the existing aerial at the right spots.
- **An audience.** "The world is my stage" needs a crowd. The amphitheatre seats hold a few thousand tiny fireflies (instanced
  points of light with a few hero-quality ones up close). They are the swarm, the audience, the score display and, later, the
  lightsticks (1.7).

### 1.5 Lighting and colour script: one night

| Section | Song time | Light | Palette | Feeling |
|---|---|---|---|---|
| Turn + drop 1 | 80.8-94.2 | Low late-afternoon sun, ahead and to the right, long shadows | Cream paper, graphite, cobalt sea, clear sky; heroes are the only other colour | Wonder |
| Verse 2 (rooms) | 94.2-107.15 | Sun lower, amber | Same, plus hero-coded puzzle colours; touched objects in colour (under a quarter of the frame) | Play |
| Stage | 107.15-110.4 | Sun on the horizon behind the stage: natural rim light, real spot beams in haze | Amber to rose | Arrival |
| Dance battle | 110.4-119.0 | Sunset to blue hour during the battle; light comes from the firefly crowd and the spots | Indigo and violet, with gold points | Swagger |
| Flood | 119.0-123.2 | Blue hour; the colour is **emissive**, a glowing pencil-stroke wave (k09's cresting wave, at dusk) | Every colour at once, for the first time | Release |
| Erasure, bridge | 123.2-135.6 | Night. Blank paper ground, pale under an indigo sky; the fireflies have lifted off and hang overhead like a galaxy; one firefly friend is the key light | Paper white-blue, graphite grey, a few floating colour shards | Intimate, stripped |
| The lock | 135.6-139.4 | First grey light; on the 139.395 slam **the sun breaks the horizon** | 画 ignites in full colour | The key change is the sunrise |
| Final chorus | 139.4-161.7 | Dawn to gold morning | Full colour, warm | Joy, together |
| Build | 161.7-173.4 | Morning, hard clear light | Full colour, high contrast | Speed |
| Drop 2 | 174.4-187 | Morning from the air | Voxel colour, then photoreal, graphite, photoreal (as approved) | Scale |
| Outro | 186.7-207 | Lamp and string lights | Warm paper | Home |

Why a night: the afternoon is the easy part of a jam, the dusk is when it gets good, the small hours are when you nearly throw it
away, and you finish at sunrise. Everyone who has shipped anything knows that night. It also gives each section a light nobody
could confuse with another, which the current cut lacks (86-119 is one beige).

Grade rules: one key light and one cool fill per shot; sky at least a third of exteriors; never more than three columns in frame
(the r5 diorama rules are right and were not fully applied). Black point and contrast up: the Godot frames sit in a mid-grey haze.

### 1.6 Puzzles (86.4 to 107.15)

The blocking of both rooms is approved in Godot and I would keep it. What it needs is to be read, not redesigned.

- **Lock before tools**, as r5 said: each room opens on one wide, held shot of the goal and the thing in the way. Check this is true in
  the Godot port; in the frames I saw, the first shot of each room is already an action shot.
- **Colour coding** as in 1.4. Right now the beam is pale pink on beige, the plate is beige on beige and the receiver is tiny. Cyan beam,
  amber plate, three door lamps that light on beats.
- **The glance.** Before every co-op action the two heroes involved look at each other, one nods, then they go. It costs 12 frames
  and it is where "co-op" becomes "friends". After each solve, one 12-frame reaction (Max's small grin, Charlie's hat tip).
- **Every solve lands on a musical event**, and each room has exactly one: Room A is "FUNCTIONS!" (89.95) the beam connects; Room B
  is "life" the bridge draws itself.
- **The bugs are already here and they are not vandals.** r5 planted the bugs in the rooms (firefly on the receiver, beetle in the
  gear, moth in the beam, ladybug on Charlie's cap). Keep that, but play it as bugs trying to *join in* and getting it wrong: the
  firefly blinks along off the beat, the moth is drawn to the beam, the beetle is spinning because it likes the gear. The viewer
  should think "they're not attacking, they're just out of time" before the battle starts.
- A third, tiny co-op puzzle belongs later (149-154, the rebuild): one gap that needs a hero ability *and* a bug friend. It proves the
  friendship has gameplay value.

### 1.7 The bug dance battle (107.15 to 123.2): make it a dance, score it as sync

The current battle is a JRPG menu battle shot in grey haze. In 13 seconds the viewer gets nested menus, `> let's dance`, five turns,
five `BUG → FEATURE` cards and a triple tech. I could not follow it from frames and I know the design. Also, the bugs end up as
objects (a wheel, a lamp, a button with eyes), which is "turning them into tools", not "turning them into friends".

The song at this point is a K-pop trap rap. The premise says dance battle. We now have a rigged cast and mocap. So:

- **Setting.** The amphitheatre at sunset going to blue hour. The seats are full of the firefly crowd, blinking at random. Five lead
  bugs take the far side of the stage as a rival crew.
- **Bug design: upright, two legs, humanoid rig.** Chibi cartoon bugs about waist height, big eyes, with the extra arm pair following
  the main arms a few frames late. This is the pragmatic key: human dance mocap retargets onto them through the pipeline we already
  have. Ladybug = small fierce crew leader. Beetle = b-boy (a beetle on its back, spinning on its shell, *is* a backspin).
  Firefly = pops and locks, tail lamp flashing. Moth = wings like a cape, always drifting toward the brightest light. Caterpillar = a
  line of segments, each copying the one in front a beat late (a body wave, built in).
- **The score is a rhythm game, not a menu.** Small rating pops over each dancer: `MISS`, `OFF BEAT`, `LOOP`, `OVERFLOW` for the bugs'
  glitches; `GOOD`, `PERFECT` when a move lands. One meter on screen: `SYNC`. No commands, no HP. Anyone who has seen a rhythm game
  reads it in half a second, and it is the 2D game's HUD coming back, as game_design_acts3-5 wanted.
- **The firefly crowd is the meter, physically.** Real fireflies synchronise. The crowd runs a coupled-oscillator model: random
  blinking at first, phase-locking to the beat as SYNC rises. By the end the whole amphitheatre flashes on the downbeat. This is a
  few lines of shader, it is true science (Jade's bio says scientist), and it is the most beautiful cheap thing in this document.
- **The battle in four phrases** (keyed to the rap lines):
  1. **110.41 不用背语法 我只说出想法**: the bugs' round. Each does its signature glitch as a dance move, slightly off the beat.
     `OFF BEAT` `LOOP` `MISS`. Jade walks through them rapping, unbothered, curious. The crowd flickers at random.
  2. **113.82 一句话 屏幕上就开出花**: the band's answer. They do not out-dance the bugs. Each hero **copies one bug's glitch and puts
     it on the beat**: Max plays the firefly's off-beats until they are a groove, Charlie drops and spins with the beetle, Jade mirrors
     the moth. `PERFECT`. Flowers open on the stage floor under every step that lands. The bugs stare: someone did their move back.
     Patches of the crowd start to pulse together.
  3. **116.88 Bug 也不怕 就当草稿再画**: both crews together, and it goes wrong: the caterpillar trips and takes down the line. Nobody
     laughs. Jade helps it up (first touch, and it resolves from glitching voxels to its smooth self), **the last beat rewinds** with a
     visible scrub, and they draw it again. This time it lands. That is the lyric, performed: not scared of bugs, call it a draft, draw
     again. (The rewind also plants UNDO before the Eraser needs it.)
  4. **119.02 Fixtures 打底 functions 上色**: eight dancers, one formation, the **stroke dance** in unison for the first time. On the
     first downbeat the whole crowd flashes at once, `SYNC 100%`, and the k09 colour wave launches from under their feet and crests
     out over the island, glowing against the blue hour. The remaining bugs resolve as the wave passes through them.
- **121.4 to 123.2: the recruit.** One window, the only menu in the battle: `The BUGS want to join your band.  ▶ YES`. Charlie presses
  it with a hat tip. Roster 3 → 8.
- **The stroke dance** is the point choreography of the video: a short hook move people can copy. Four counts, one per syllable of
  一 笔 一 画: a flat horizontal slash (一), a down-stroke with the other hand (丨, for 笔), a second slash, then both hands drawing a box
  (the 田 inside 画). Jade does it with the two pencils. It appears three times: unison at 119, the full gang at 154, and the
  `一笔一画!` shouts. A dance anyone can do in a 9:16 clip is worth more reach than any render upgrade.
- **Bugs stay bugs.** No morphing into wheels and lamps. They help later as themselves: the firefly lights, the beetle rolls heavy
  things, the caterpillar spans gaps, the moth carries, the ladybug leads the swarm. "It's not a bug, it's a feature" becomes: each
  glitch is that bug's signature move in the shared choreography. This also deletes five feature models and five conversion cards.

### 1.8 The Eraser and the bridge (123.2 to 149.2): the next page of the notebook

- **Screen direction.** In the 2D half the Eraser always came from screen left. It should come from the left here too, and the heroes
  keep facing right. The viewer's body remembers the threat.
- **123.2 to 129.3, the erasure.** Night falls. The Eraser rises on the left, mountain-sized, and rubs. It erases graphite only (the
  approved rule: colour is hard to erase). The drums drop out at 124.5. The stage, the seats and the colonnades go, leaving skins
  of colour hanging in the air, and the firefly crowd lifts off and hangs overhead. Jade does not run. Her first couplet
  (是一幅画 也是一段代码 / 一笔一画 都是我的回答) is the closest shot of the video so far: in 3D, in the engine, her real singing
  performance on her face (1.9), lit by one firefly. Charlie and Max in the same light, listening. No cut to a paper card.
- **Erasers wear down.** Every rub sheds crumbs, and the crumbs are the Eraser. By the time the world is gone it is the size of a
  person, rounded at the corners, out of breath, sitting in its own crumbs. It spent itself doing the only thing it knows. (This also
  fixes staging: the current pink tower crowds every group shot from 2:28 on. A hero-height Eraser can stand in the line and dance.)
- **129.4 to 135.6, what is left on a page after you erase it.** Two true things about paper carry this whole stretch:
  1. Erased pencil leaves **grooves**. The firefly friend flies low and its raking light shows them: the ghost of every erased wall.
  2. Writing leaves an **impression on the next page**. Jade lays the graphite pencil on its side and shades (the fixture pencil,
     finally the hero tool). Max's held note (the stem really is one sustained note from 129.6 to 137.0) sends her shading out as a
     widening ring across the ground. In the grey, white lines appear: the erased world, and across it, enormous, **handwriting**.
     It is the page that was under Charlie's lyric sheet in 2011.
  - The Eraser, still small and stubborn, charges through the shading and leaves white trails. They only show because there is now
    graphite to erase. Those trails are the 凵 of 画 (the geometry in `v47_boss_design.md` stays).
  - **Charlie sees his own handwriting.** One shift on his face: puzzled, then he knows. He looks at Jade. She is already looking at him.
  - 135.0 to 136.1 (triplet fill): the moth lifts Jade, or the hat-trampoline throws her, up to the vantage.
- **135.60 "I think about stuff I read"**: she is reading it. From above, the words on the ground are his line from 2011, in his hand:
  *the fixtures and the functions*. The lyric and the picture are the same thing for the only time in the video.
- **137.03 to 139.395, the lock** (keep the approved one-move, no-cut design): band cut, the chaos held; lone hit 138.595, the camera
  moves; almost; slam: the colour skins, the white trails and the grooves align into **画**, and the sun breaks the horizon on the
  same frame. Key change, sunrise, colour pouring back down the strokes.
- **143.48 "I just ask myself what it is that I need?"**: Jade walks to the small grey Eraser. She redraws one column and gets a line
  wrong, on purpose or not. She turns the pencil round, offers it the mistake, and waits. The prompt (keep Jade's approved
  `> you are my friend`) types on the held "need?". It rubs out one small line, carefully, *for someone*, for the first time. It flushes
  pink from that corner outward and resolves smooth. An eraser's function is to be needed.
- In-engine two-shot for this, not the paper card: her face and its face in the same dawn light.

### 1.9 Faces, acting and performance

- **Jade's real performance drives 3D Jade.** The song is in her own voice. Faceit gives 52 ARKit shapes. Jade sings the song once to
  a camera (an iPhone with Live Link Face, or any webcam through MediaPipe's free face-blendshape model) and her own brows, eyes,
  jaw and timing go onto her character for every singing shot in the half. This is the acting direction she already asked for
  (subtext, one shift, no charades), delivered by the person who has the subtext. Rhubarb visemes stay as the fallback and the
  clean-up layer for consonants.
- **Charlie and Max too, if they are up for it.** Ten minutes each on a webcam, playing and reacting. No photo of anyone appears, only
  their motion. The three real members of the 2011 band performing their 2026 characters is the frame story made true, and it is a
  launch story on its own.
- **Gaze is the acting.** Every character always looks at something named: the goal, the bug, each other. Eyes lead, head follows,
  body follows. Blinks on cuts and on effort. The trio check in with each other constantly (1.6). In a video about friends, who looks
  at whom is the story.
- **One temperament each**, carried by the canonical walks Jade picked: Jade curious and forward (Elated), Max dry and exact (Proud),
  Charlie amused, hands in pockets, the one who notices things first (he sees the ladybug, he sees the handwriting).
- **Paper cards in the 3D half**: once the faces hold a close-up, the 1:48 stage card and the 2:24 Eraser card become in-engine shots,
  so the world is never left between the turn and the outro. Until the faces are ready, keep the cards. The bridge code/drawing split
  (2:04) can go: 1.8 replaces it.
- **Secondary motion** everywhere the engine can give it for free: hair (down after the drop, per canon), cargo straps, headphones on
  the collar, guitar straps taut (her note), Charlie's spare hats as real rigid bodies, Eraser crumbs as real debris.

### 1.10 Final chorus, build, drop 2, ending

- **149.22 "That's it, the fixtures and the functions"**: the rebuild as a relay. Jade redraws in graphite, colours with the other
  hand, the Eraser tidies her overshoot, the beetle rolls a column drum into place, the caterpillar spans the one gap (the third
  puzzle). Everyone has one job and they overlap.
- **154.26 to 160.8, the gang vocal: one shot.** The rebuilt stage at gold morning. Nine in formation: three heroes, five bugs, the
  small pink Eraser. The full stroke dance, with each friend's signature move folded in for one count (backspin, wave, flutter, the
  Eraser's "wipe"). The firefly crowd is back in the seats as a lightstick ocean, swaying in phase. One slow crane-and-orbit, no cuts,
  ending high and wide on "there". This is the thumbnail and the shot people will post.
  - Optional, and only if it can be done with restraint: three **graphite ghosts** at the back of the formation, line-drawn versions of
    the trio as they were in 2011, singing along. Ghost data from the save file. They fade with the last word.
- **161.7 to 173.4, the build**: the Kaizo run returns in 3D. All nine sprint the 出发 ramp while the pop-up world unfolds ahead of
  them on every 8th note. The `LV2 → LV3` bar sticks at 99%; the Eraser rubs out the 99 (approved gag, keep). The flash-recap montage
  on the dense 8ths stays. The bug cart goes (the bugs are not parts any more).
- **173.41 silence, 174.4 drop 2**: keep as approved (rocket up, 一笔一画 across the land, subdivision wave, photoreal, graphite on
  FIXTURES, colour on FUNCTIONS). Two changes: it is morning light, and the landmarks of the half are visible on the 画.
- **184.3 to 187, the dive, and the book closes.** The camera dives at the first 一. Just before impact the whole landscape **folds
  flat**, pop-up in reverse, and the flat thing is a page. Match cut to the illustrated sketchbook. The turn opened the book; this
  closes it.
- **Outro** (approved, keep): the bench, the pull-back to the 2011 jam page, the captions, the dedication. Two additions:
  - **Save as new.** Before `SAVE COMPLETE`, one beat of menu: `OVERWRITE 2011?   ▶ SAVE AS NEW`. Then two slots side by side:
    `2011 · The Product Manager Song` and `2026 · The Vibe Coding Song (一笔一画)`. She did not replace his song. Both exist.
  - The living detail in the silent hold: one firefly, blinking on the tempo of the song that just ended.

### 1.11 Camera language

| Section | Grammar |
|---|---|
| Half 1 (for contrast) | Locked side view, no parallax, cuts on beats |
| Turn + drop | One continuous move, 79.87 to 86.4; first parallax of the video |
| Rooms | Wide locked "diorama" reveal held a bar, then over-the-shoulder inserts with a named eye-line; never cross the line |
| Dance battle | K-pop performance camera: front-on and symmetrical, low, push in on accents, whip between crews, one take per phrase |
| Bridge | Long lens, shallow focus, nearly still; the only real close-ups |
| Lock | One move, no cut (approved) |
| Gang vocal | One crane-and-orbit |
| Build | Fast lateral tracking at ground level, the 2D run remembered |
| Drop 2 | Vertical: straight up, then straight down |

Progress is always toward screen right and toward the sun. The Eraser is always from the left.

### 1.12 What the game engine, mocap and Faceit make possible now

Long unbroken takes (the turn, the gang vocal). Real dance on eight bodies. A human face performance. A crowd of thousands with
simulated behaviour (the sync). A time-of-day sweep with real shadows. Physics that sells weight (the falling flat, crumbs, hats,
hair). One consistent set that an aerial can honestly reveal. None of these were reachable in the per-shot voxel pipeline, and the
current cut, which was designed for that pipeline, uses none of them yet.

### 1.13 Target stills (prompts for mock frames; do not generate without Jade's go)

1. **The flat falls (80.9 s).** "Wide 16:9, low camera three-quarters behind three figures in mid-air. A huge matte black board printed
   with a faint blue blueprint grid is toppling away from camera, half fallen, late-afternoon sun bursting over its top edge with
   long rays in dust. Beyond it: cream paper-and-plaster colonnades lying flat on the ground like unopened pop-up pieces, a cobalt sea,
   clear sky. A rainbow 出发 sculpture stands at frame left. Only the sky, sea, the rainbow and the three figures are saturated."
2. **The crowd syncs (119.0 s).** "Front-on symmetrical wide of a small Greek amphitheatre at blue hour, cream stone under an indigo
   sky. Eight dancers in a V on the round stage: a woman in a white cropped racer jacket with orange bands, hair down, a yellow pencil
   in each hand, mid horizontal slash; two guitarists; five waist-high upright cartoon bugs copying the pose. Every seat holds a point
   of gold firefly light, all lit at once. A glowing wave of coloured-pencil hatching is lifting off the stage floor behind them."
3. **Stuff I read (136 s).** "High angle over a woman's shoulder, hair down, looking down at an endless blank paper ground before dawn.
   The paper is shaded soft graphite grey in a wide ring; inside the shading, white lines show the ghost plan of erased colonnades
   and one line of large cursive handwriting, 'the fixtures and the functions'. Curved white rubbed trails cross it. Far below, two
   small figures with guitars and a small grey rubber block. Fireflies hang overhead like stars."
4. **Asked for help (146 s).** "Two-shot at eye level, first sun from the right. A woman kneels and holds a yellow pencil eraser-end
   first toward a waist-high, worn, rounded grey rubber eraser with tired eyes and a rainbow smudge on one cheek, sitting in a pile of
   its own crumbs. Between them on the ground, a half-drawn graphite column with one crooked line. One corner of the eraser is
   beginning to turn pink."

(Any still with Jade must be audited against `jade-character-rules.md`: hair down with pencils in hand, graphite pencil in her right
hand and blue-cap in her left, jacket canon, headphones round the neck.)

## 2. Critique of the current second half (full_v4.8 and the Godot clips)

### What it does well

- **The ideas are strong and I would keep most of them**: the Eraser's trails spelling 画, colour being hard to erase, hats out of the
  hat, the prompt as the answer to "what do I need", the drop-2 resolution ladder, the sketchbook ending with the dedication.
- **The lock (2:18 to 2:20) and drop 2 (2:54 to 3:05)** are the two stretches that already look like a finished music video.
  The 画 igniting over a sunset and the terraced 一笔一画 are real images.
- **The outro** lands. The illustrated jam page, the captions and "For every partial project in a drawer." are the heart of it.
- **The Godot port is a clear step up in bodies**: real proportions, real gait, hands on instruments, the jacket canon readable. The
  two-shot of Jade with the tripod and Charlie with the ladybug on his cap is the first frame in the half with a hint of character.
- **Lyrics and subtitles** are one consistent, readable system.
- The 出发 monument carried through the turn, and the big ink 绽 written in the sky, are good typographic moments.

### Where it falls short of "best ever"

1. **The light and colour are the biggest gap.** From 1:21 to 1:59 the frame is beige stone in grey-beige haze under a grey sea.
   The keyframes it was sold on (k07, k08b, k08) are amber sun, cobalt sea and violet dusk. The half spends its first 38 seconds,
   the part right after the best moment of the song, in its least attractive look. Then the flood arrives as flat Minecraft green,
   the erased world is lavender-grey fog, and only at 2:19 does a sky appear.
2. **Two art styles share the frame.** Smooth, realistically proportioned people stand next to stair-stepped voxel cypresses and
   voxel bugs. Neither is wrong; together they look unfinished.
3. **Too many visual systems.** In two minutes: voxel plaster, smooth characters, JRPG windows, a prompt box, `BUG → FEATURE` tags,
   anime paper cards, a paper/code split screen, an ink character in the sky, a loading bar, pixel flashbacks, photoreal aerials, a
   graphite relief, a sketchbook. Each was a good answer to one note. Together the half has no single look a viewer could describe.
4. **The turn undersells itself.** The script's idea (the camera rotates and the flat screen has depth) became a burst of black
   tiles. It is energetic, but the eye gets confetti instead of the reveal, and the first clear 3D frame is a side-on shot of three
   people walking on a green strip, which is nearly the 2D framing again.
5. **The dance battle is not a dance battle and is not legible.** Thirteen seconds, five menu turns, bugs in checkerboard purple against
   pale stone, heroes standing in a row. The conversions turn friends-to-be into appliances.
6. **Befriending is asserted, not earned.** The bugs are converted by techs; the Eraser is converted by a typed line and a recolour.
   In both cases the hero does something *to* the enemy. Nothing is risked, offered or asked.
7. **The 2011 frame is absent from 0:11 to 3:05.** The save file opens the video and the sketchbook closes it, but nothing in the 3D
   world remembers that this is Charlie's unfinished song. The middle could belong to a different video.
8. **Faces.** The heroes do not look at each other or react. Singing is carried by cutting away to 2D cards, which are lovely but take
   us out of the world each time, three times in the half.
9. **The puzzle rooms are murky.** Plate, beam, receiver and gate are all pale on pale; frames are crowded with columns; the goal is
   not shown before the solve in the frames I sampled.
10. **The erased world has no design.** A grey plane with grey sky, small figures, pale ribbons. It is the emotional low point of the
    song and should be the starkest, quietest image; it is currently the vaguest.
11. **The pink Eraser is too big to live with.** From 2:28 it is a pink tower behind every shot, and the gang shots are composed
    around it instead of around nine friends.
12. **The final-chorus gang section is aerial and distant** (2:34 to 2:40): we see a platform with small figures from above while the
    song is at its most communal. No faces, no shared movement.

## 3. Ranking

Impact is on a first-time viewer (1 to 5). Cost is for this pipeline (Godot, rigged glTF cast, free mocap, Faceit, agents): 1 is
days of staging on existing assets, 5 is a new asset and animation programme with open risks.

| # | Idea | Impact | Cost | Verdict |
|---|---|---|---|---|
| A | Colour and light script (one night; cobalt, amber, blue hour, dawn) and hero colour coding | 5 | 2 | **Do first.** Everything else is judged under it. |
| B | Firefly crowd that syncs (audience, meter, lightsticks) | 4 | 1 | **Do.** Best ratio in the document. |
| C | Dance battle as dance, scored as SYNC, bugs stay bugs | 5 | 4 | **Do**, in two steps: staging and score first with library dance mocap, bespoke choreography second. |
| D | Jade's own face performance through Faceit, plus the gaze and glance system | 5 | 3 | **Do.** Faceit head is already queued; the capture is an afternoon. |
| E | Bridge as the next page: grooves, graphite shading, Charlie's handwriting, "stuff I read", sunrise on 画 | 5 | 3 | **Do.** This section is not ported yet, so it replaces work instead of adding it. |
| F | The Eraser wears down to hero size and is asked for help | 4 | 2 | **Do**, with E. |
| G | The turn as one shot: sideways slide, falling flat, pop-up unfold | 5 | 3 | **Do**, after A. The current turn is serviceable, so it is not first. |
| H | Gang vocal as one crane shot with the stroke dance, at dawn | 5 | 3 | **Do**, after C (same assets). |
| I | The stroke dance (copyable hook choreography) | 4 | 2-3 | **Do.** Cheap if Jade performs it for capture. |
| J | Save as new, the book closing, the firefly in the hold | 3 | 1 | **Do.** Small, and it completes the frame. |
| K | Screen direction and camera grammar per section | 3 | 1 | **Do** as a rule in every port. |
| L | Replace the two mid-3D paper cards with in-engine close-ups | 3 | 2 | **Do when D passes a close-up.** |
| M | Draft-world dressing: construction lines, margin notes, half-drawn temple | 3 | 2 | **Do** as a decal and shader pass under A. |
| N | Charlie and Max perform their own characters | 3 (5 as a launch story) | 2 | **Ask them.** |
| O | "Attention resolves": voxel to smooth on touch, for props and bugs | 3 | 4 | **Bugs only** (falls out of C). Props later, if ever. |
| P | Build as a nine-runner 3D Kaizo reprise; cut the cart | 3 | 3 | Do if time; otherwise keep the current build with bugs riding as themselves. |
| Q | Graphite ghosts of 2011 in the gang vocal | 3 | 3 | Optional. Only with restraint. |
| R | One-island geography that the aerial reveals | 2-3 | 4 | Cheap version only: landmarks in the aerial. |
| S | Third co-op puzzle with a bug friend in the rebuild | 2 | 2 | Nice to have. |

**The picks, in one line:** light it like one night (A), make friendship visible as sync (B, C, H, I), put real faces and real
looks on the three friends (D), and let the bridge find Charlie's handwriting (E, F). Then rebuild the turn (G).

## 3b. Jade's goal: "Wow, I didn't realise AI art could be this good"

Added 2026-12-03 after Jade's note: she wants the audience reaction to be surprise at what human-plus-AI ("centaur") art can do,
with no tell-tale AI glitches (inconsistent sets, morphing art, uncanny motion). This changes the ranking in one way: ideas that
show **things generative video visibly cannot do** move up, and anything that risks a tell gets a gate.

What people believe AI art cannot do, and which idea answers each:

| What viewers assume AI can't do | The moment that proves otherwise | Idea |
|---|---|---|
| Hold one unbroken shot through a big change without the set drifting | The turn: 6.5 s, one move, flat to deep, same three people | G |
| Many bodies in exact unison, on the beat, with correct hands and feet | Eight, then nine, dancers doing the stroke dance; a one-take crane | C, H, I |
| A crowd where each member behaves by a rule | Thousands of fireflies phase-locking to the tempo | B |
| Intention behind the eyes | Jade's own face performance; friends who look at each other | D, N |
| Exact geometry that pays off from one viewpoint only | The 画 lock on the sunrise frame (already approved; now with a cause) | E |
| Text that stays the same text | Charlie's handwriting, readable, pressed into the ground, same in every shot | E |
| A place you could draw a map of | The aerial shows the set you just watched | R (cheap version) |
| Deliberate light | One night, six lights, each tied to the song's structure | A |

Why these read as *crafted* instead of *generated*: each depends on something being exactly the same twice (the set, the
choreography, the handwriting, the tempo) or on a real person's choice (her face, the dance). Sameness and intention are the two
things a viewer has learned not to expect from AI video. The ideas that only make frames prettier (M, O) do less for this goal than
their looks suggest, and A matters mostly because nothing reads as crafted in flat light.

So the order of the top picks shifts: **G (the turn) and H (the one-take gang vocal) move up beside A, B, C, D, E**, because they
are the two most shareable "how did they do that" shots.

The other half of the goal is **zero tells**. Rules I would add:

- **A tell audit on every shot before Jade sees it**: set and props identical to the previous shot of the same place; no morphing
  texture, logo or text; hands on instruments and pencils in contact; feet planted; eyes aimed at a named target; no single-frame
  pops. One failure blocks the shot.
- **Generated video is the highest-risk material in the cut.** In the second half that is the paper cards, the drop-2 photoreal
  aerial and the outro spread. Keep them only where they are locked to an engine frame and pass the audit frame by frame; this is
  one more reason to move the mid-3D singing shots into the engine (L).
- **The ending credits can say how it was made** in one honest line (who performed, what was captured, what was simulated). The
  surprise is bigger when the viewer learns a person sang it, danced it and directed it, and that the AI part was a team of agents
  building a game engine scene.

## 4. The brief

See `docs/art_direction_half2_brief.md` (vision, colour script, beat-by-beat with timestamps, build order, keep, cut, open questions).
