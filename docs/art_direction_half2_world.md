# World, props and bugs: second half

Fable 5.2, 2026-12-03, on Jade's ask: what environment upgrades, what do I think of the bugs, props and objects as they are, how to
make them better, and where pre-made 3D models can help. Companion to `docs/art_direction_half2_fable.md` (ideas, critique) and
`docs/art_direction_half2_brief.md` (colour script, beat sheet, battle decision). Nothing here is built; no downloads, no paid calls.

What I looked at: full-size frames from `godot_drop3.mp4` and `godot_v2st1.mp4` (Godot, smooth cast) and from `full_v4.8.mp4` at
114-160 s (engine master, voxel cast); `assets/sheets/bugs_sheet.png`; `engine/checkpoints/creatures.md`; the builder list under
`bakeoff/godot_native/builders/act3/` and the `world_bt` dump. I judged from stills. The world in Godot is a geometry-exact port of
procedural engine code, so every object below is currently generated, not modelled.

STATUS: complete (survey, fixes, bug dancers, creature redesign, pre-made models with licences, priorities).

## 1. The short version

The world has good bones (layout, silhouettes, the Talos devices, the sprite-sheet bug designs) and three problems that make it look
cheaper than it is:

1. **No sky and no sea colour.** Grey-beige haze over a grey sea. This alone accounts for most of the gap to keyframes k07 / k08b.
2. **Two resolutions in one frame.** The cast is now smooth; cypresses, bugs, near walls, the causeway and the flooded ground are
   stair-stepped voxels. Far away the voxels read as stone texture and are fine. Within about ten metres of a hero they read as
   Minecraft.
3. **Materials have no hand in them.** The premise is a pencil-and-paper world, but surfaces are flat plaster and flat colour. There
   is no paper grain, no pencil line, no hatching, so nothing says "drawn".

The fix is one look applied to everything, old and new: **paper albedo, pencil outline, hatching in the shadows, coloured-pencil
strokes for colour**. With that shader in place, a library model, a procedural column and a hand-made bug all land in the same world,
which is what makes pre-made models safe to use.

## 2. Object by object

"Near" means it appears within roughly ten metres of a hero or fills more than a tenth of the frame.

### 2.1 Environment

| Object | Now | Verdict | Fix |
|---|---|---|---|
| **Sky** | Flat grey-cream gradient, faint clouds at the turn only | Biggest single loss. No time of day, no colour | A real sky per section of the colour script: HDRI or a painted dome for afternoon, sunset, blue hour, night, sunrise, morning. See 4.1 |
| **Sea** | Grey noise with white sparkle | The sparkle toward the sun is lovely; the grey is not | Keep the glitter; set the body to cobalt going to teal near shore, soft horizon. Stylised, low-frequency waves (paper cut-out feel), not noise |
| **Far temples, colonnades, hills** | Voxel plaster, good classical silhouettes | **Reads well.** At distance the voxels are stone texture | Keep geometry. New material only (paper + hatch). Thin the count: frames often hold ten or more columns |
| **Floating temple slab over the causeway** (turn, 81 s) | A pediment hanging in the sky | Reads as a bug, not as "floating ink architecture" | Either remove, or make it clearly a pop-up piece mid-unfold with a paper hinge |
| **Cypresses** | Near-black voxel blobs, ~1 m steps | **Worst style clash.** Next to the smooth cast they are Minecraft trees, and they are so dark they are holes in the frame | Replace near ones with a smooth stylised cypress (library, 4.2). Unpainted state: cream paper with graphite hatching. Painted state: deep green coloured-pencil. Far ones can stay voxel |
| **Causeway** | Flat saturated green slab on brown dirt with orange pixels | A Minecraft grass block. The green is the most saturated thing in the frame and it means nothing | The causeway is the old 2D level seen from above: make it a strip of **paper with the 2D level's tiles still printed on it**, pencil grass tufts along the edge. Low saturation |
| **Meadow grass and flowers** | Dense small blades, tiny coloured flowers | **Reads well**, the most natural surface in the world | Keep. Let flowers start as graphite and take colour in Jade's wake (already the idea) |
| **Near walls and cliffs** | Stone-block voxels with jagged edges | Fine at distance, crunchy near | Near camera only: bevelled ashlar blocks or a smooth cliff with drawn block lines. Procedural, no library needed |
| **Dark monolith blocks and frames** (verse 2 climb) | Near-black cubes and door frames | Strong graphic contrast, but they read as unlit placeholders | Make them graphite: dark grey with visible pencil sheen and hatch direction, soft edge. Then they read as "drawn in heavy pencil" |
| **Ground after the flood** (119 s on) | Orange-tan tiles with teal squares; loose primary-colour cubes | Toy-block look; the teal squares are noise | Coloured-pencil terrazzo: warm stone with hatch texture, no random teal. Remove the loose cubes |
| **Erased-world ground** (129-139 s) | Grey plane, grey sky | No design | Blank paper with real grain, grooves and crumbs, under the night sky (brief section 3) |
| **Colour shards in the erased world** | Flat pink and purple squares | Confetti; no link to what was erased | Each shard is the coloured skin of a thing we saw (a cypress's green, the stage's amber), still roughly its shape |
| **Haze** | Uniform beige fog | Flattens depth and kills colour | Depth haze tinted by the sky of the section; shafts only in the two glamour frames; dust motes near the sun |

### 2.2 Puzzle devices and story props

| Object | Now | Verdict | Fix |
|---|---|---|---|
| **出发 monument** | Voxel extrusion, full-spectrum gradient | Great idea, good scale. The gradient is a default HSV sweep | Keep the shape; colour it as layered coloured-pencil strokes, hue per stroke in writing order |
| **FIXTURES slab** | Mauve-brown stone, engraved letters, diagonal hatch | Reads, and the hatch is the right instinct. The mauve is muddy | Graphite on paper: cool grey, stronger hatch, letters as heavy pencil |
| **FUNCTIONS letters** | Rainbow letters on the slab | **Reads well** | Keep; same coloured-pencil treatment as the monument |
| **Beam** | Pale pink-white line with glow | Too close to the plaster in value | Max's cyan, thicker core, visible travel (a pulse on each chord) |
| **Connector / receiver** (ring with crystal) | Grey ring, pale crystal | **Best prop in the half.** Simple, readable, clearly a device | Keep. Ring lights cyan when fed. Make it 20-30% larger in wides |
| **Gate / field panel** | White honeycomb lattice, three small lamps | The lattice is nearly invisible against plaster | Field in a clear colour (cool blue shimmer) that drops when solved; lamps larger and amber-to-green |
| **Pressure plate** | Pale outline on pale ground | Invisible | Amber inlay, visibly sinks, glows while held |
| **Amp emitter** | Black box with a brass cone | Reads as "a box" | A real guitar amplifier (library model, 4.3) with the cone as an add-on. Max plugs a real cable into a real jack |
| **Tripod** | Photographic tripod with a diamond head | Reads well in the close two-shot | Keep; give the head the same ring-and-crystal as the receiver so the family is clear |
| **Play-button switches** (red ▶ signs) | Small red squares along the causeway | Too small to read; red is off-palette | Fewer, larger, in Max's cyan (he triggers them) |
| **Cage** (94 s) | Small black cage with something cyan | I could not tell what it is from the frame | Either give it a held shot or cut it |
| **Syntax books** (rap) | Flat coloured slabs with a word on the spine | Placeholder look | Library book models (4.3) restyled as paper; or cut with the menu battle |
| **Giant planted pencil** | Yellow shaft | Reads well | Keep; add the hex facets, ferrule and cap so it matches Jade's hand pencils exactly |
| **Charlie's hats** | Voxel woven texture | Weave reads nicely as a prop; voxel steps show in close-up | One smooth newsboy cap model for all uses (head, thrown, trampoline), woven texture kept as a normal map |
| **Guitars** | Godot: smooth, correct shapes | **Read well** | Keep; check strap contact and string count in close-ups |
| **Stage** | Bare disc, plain steps, cone spotlights | Empty; in Godot the coloured spots tint the band magenta and blue until they look like wax | Rebuild as a small real amphitheatre (procedural, same footprint): curved stone seats, orchestra circle, low wall. White key on faces; colour only in the rim and the haze |

### 2.3 Bugs and the Eraser

| Object | Now | Verdict | Fix |
|---|---|---|---|
| **Sprite-sheet bug designs** (`assets/sheets/bugs_sheet.png`) | Dark body, cream face, one big eye, one signature colour each; the "dance" sprites already stand upright | **The best bug designs in the project.** Clear, cute, distinct | These are the canon for the 3D dancers (section 3) |
| **Ladybug (voxel)** | Red and black voxel dome, later with large googly eyes | Reads; the dome is a strong shape | Smooth it; keep the dome and the eyes |
| **Firefly (voxel)** | A few dozen voxels | Unreadable at any shot size used | Rebuild smooth and larger; the lamp must be the brightest thing on it |
| **Moth (voxel)** | White segmented body, pink wings | Wings read. The banded white body looks like a mummy | Fluffy rounded body, soft collar, big dark eyes; wings as a cape |
| **Beetle and caterpillar in "bug" state** | Whole body in purple-black checkerboard | The checkerboard destroys the silhouette, so the viewer cannot tell what animal it is before it is "fixed" | Keep each bug's shape and colour readable at all times; show "buggy" as timing plus a small crawling glitch patch (section 3.4) |
| **Feature forms** (wheel with a face, lamp, plank-bridge caterpillar, button) | Objects with eyes | The wheel-with-a-face is the oddest object in the video. All five go with the dance battle | Cut |
| **Eraser, grey** | Rounded block, paper sleeve with blue bands, flat drawn face, rainbow smudge, crumbs at the base | **Reads very well.** The flat drawn face on a block is the right call and is funnier than a sculpted one | Keep the design. Smooth the block, real rubber material, crumbs as physics debris. Hand-made, never a library model |
| **Eraser, pink** | Saturated pink tower, large round eyes | Charming face; far too big and too saturated for group shots | Hero height after it wears down (brief), a softer classic-eraser pink, one worn corner |

## 3. The bugs as dancers

### 3.1 Recommendation

**Hand-made (script-built) smooth bodies on a standard humanoid skeleton, designed from the existing sprite sheet.** Not a pre-made
creature.

Why not pre-made: free rigged insects are six-legged and realistic. They cannot take human dance mocap, and their style fights the
cast. Free cartoon mascots are someone else's character. The bugs are story characters with approved designs; they should stay ours.

Why it is cheap anyway: these bodies are balls, beans and tubes. A Blender script can build each from rounded primitives, skin it to
a humanoid armature and export glTF. The part worth borrowing is the **skeleton**: use the same bone naming and proportions family as
the cast (or a CC0 humanoid base rig, 4.4) so the existing retarget path, groove layer and foot planting work unchanged.

### 3.2 Shared build

- **Proportions:** about 2.3 heads tall. Head and thorax are one big rounded mass (45% of height), short thick legs, big feet,
  mitten hands. Waist height on the heroes (0.85-0.95 m); the ladybug smaller (0.7 m).
- **Skeleton:** standard biped. The second arm pair is a child of the upper chest and **copies the main arms 3-4 frames late** at
  70% amplitude. It costs nothing in animation and gives every move an insect echo. Antennae and wing-cases on spring bones.
- **Face:** the sprite design: a cream face area, large glossy dark eyes with one white highlight, no nose, a small mouth that only
  appears when open. Eyelids as two blend shapes (blink, squint). Eyes are the acting; the gaze rule applies to bugs too.
- **Silhouette test:** each bug must be identifiable as a solid black shape at 5% of frame height, because the unison shot is wide.
- **One signature colour each**, none shared with a hero: ladybug red, beetle deep teal, moth dusty rose, caterpillar leaf green,
  firefly ink blue with a yellow lamp. Antenna tips carry the colour and glow slightly, which keeps them readable at blue hour.

### 3.3 Each dancer

| Bug | Silhouette hook | Dance identity | Notes |
|---|---|---|---|
| **Ladybug** (crew leader) | Round red dome on the back like a backpack, two short antennae | Small, sharp, precise; hits every accent; arms crossed between phrases | The dome splits into two wing-cases that flick open on big hits |
| **Beetle** | Wide shoulders, glossy teal shell, a small horn | B-boy: drops, freezes, and the backspin on its shell | Shell needs a real spin pivot; contact with the floor checked by physics |
| **Firefly** | Slim, long tail lamp, small blue wings | Pops and locks; the lamp flashes on its hits (off the beat at first) | Lamp is an emissive with a real light; it is also the key light in the bridge |
| **Moth** | Fluffy collar, feather antennae, wings that hang as a cape | Loose and floaty; drifts toward the nearest spotlight and has to be pulled back | Wings: a few cloth bones, not full cloth sim |
| **Caterpillar** | A front segment with arms and face, then four round segments in a line, each on two little feet | The wave: each segment repeats the one in front a beat late | Front segment takes the mocap; the rest are delayed copies, so one clip drives all five. It is the one that trips |

### 3.4 "Buggy" and "fixed" without hiding the character

- **Unsynced:** the bug is drawn like a draft. Body in graphite greys with pencil hatching, only the signature colour showing on the
  antenna tips and a few patches. A small missing-texture checker patch crawls over the shell. Movement is off the beat. Rating pops
  say why (`OFF BEAT`, `LOOP`).
- **Synced:** full colour floods the body from the feet up as its first `PERFECT` lands; the checker patch pops off like a sticker.
- This is the same rule as the rest of the world (graphite is the draft, colour is the function), and the silhouette never changes.

### 3.5 The firefly crowd

Thousands of points with a soft sprite and a real coupled-oscillator blink (brief, priority 2). Thirty or so mid-distance ones are
low-poly copies of the hero firefly. No library asset needed.

## 4. Redesign: the bugs and the Eraser, imagined freely

Added after Jade's follow-up ("we could make the Eraser and bug designs better... give them lots of room to imagine"). This
section replaces the *look* in section 3 where they differ. The rig, proportions and the rule "one clip of human dance mocap must
drive each bug" in 3.2 still stand, so the dance-battle build is not blocked (4.3).

### 4.1 The bugs

#### Who they are

Every notebook that held a half-written song has doodles in the margins. Charlie's 2011 notebook has five, in blue ballpoint: the
things you draw when you are stuck on verse 2. A ladybug that began as an ink blot. A spiral you scribble to get the pen flowing.
A row of little circles. A star. An outline you never filled in.

That gives the bugs three properties the story needs:

1. **Ink cannot be erased.** Graphite is the draft (the Eraser eats it), coloured pencil is hard to erase, ballpoint is permanent.
   That is why the bugs are still here after fifteen years and why the Eraser can do nothing about them. You cannot delete a bug.
2. **You fix an ink mistake by drawing it into something.** Every kid knows this: the blot becomes a ladybug. It is the rap line
   exactly: Bug 也不怕 就当草稿再画, call it a draft and draw again. The bugs are mistakes somebody was already kind to once.
3. **They are waiting to be coloured in.** A line drawing with nothing inside it is an invitation. Befriending a bug is colouring
   in a friend's old doodle: Charlie's line, Jade's colour. Fixtures and functions again, in two people's hands.

What they want: to be in the song. They have been in the margin of it since 2011.

#### Each bug is a classic software bug, and its glitch is a real dance device

This keeps the "it's not a bug, it's a feature" joke, and makes it true in the choreography. The rating pops name the bug.

| Bug | The doodle | Software bug | Before: the glitch | After: the feature |
|---|---|---|---|---|
| **Ladybug** (leader) | An ink blot with a line down the middle and dots | **Off-by-one** | Always exactly one count behind everyone; one spot too many, which keeps sliding to the wrong place | The **echo**: she does each move one count after the line, on purpose, like a canon. The spare spot settles as a beauty mark |
| **Beetle** | A tight pen-test spiral with legs | **Infinite loop** | Repeats the same two counts forever and cannot get out | The **hook**: the repeat everyone joins. Also the backspin, which is a loop |
| **Moth** | A dashed outline, wings left empty: you can see the world through them | **Null** | Reaches for the light, finds nothing, freezes in a T-pose | The **freeze**: she hits a dead-still pose exactly on the song's stutter stops |
| **Caterpillar** | A row of little circles, `ooooo`, the first with a face | **Overflow** | Adds a segment whenever nervous, until the line spills off the stage and trips everyone | The **wave**: a move passed down the line, as long as the music needs |
| **Firefly** | An asterisk with a tail, drawn twice, slightly out of register | **Race condition / flaky** | There are two of it, arriving in the wrong order; its light blinks at random | The two copies land together and become one; the blink is the **clap** on 2 and 4 |

#### Design directions

**Direction 1: sprite canon, smoothed.** The existing sprite designs (dark body, cream face, one colour each) as smooth 3D.
Safe, already approved in 2D, and what the build is using now. Weakness: they are generic cute bugs. Nothing about them says
notebook, and their before and after is a recolour.

**Direction 2: ballpoint doodles that get coloured in. (My pick.)**
- *Form:* inflated doodles. Round, simple volumes with **rubber-hose limbs** (thick tubes, soft bends, big mitten hands, big round
  shoes), like 1930s cartoon insects. Slightly lopsided on purpose: one eye a little bigger, the circle not quite closed, the
  hand-drawn wobble kept in the model.
- *Material, before:* paper-white body with a **blue-black ballpoint outline** and ballpoint scribble shading in the shadow side
  (the pressure-varying, slightly shiny line of a real biro; small ink blobs where a stroke starts). The line "boils" gently at
  8 frames a second, as if redrawn. Only ink blue and paper white. Against a cream-and-graphite world they read at once as *a
  different pen*.
- *Material, after:* the same line, now **coloured in with coloured pencil**, inside the lines but not perfectly: visible stroke
  direction, a sliver of white paper left at the edges and for highlights, like a carefully coloured colouring book. The boil
  calms. The colour arrives in strokes from the feet upward, in time, as the first `PERFECT` lands.
- *Eyes:* two ink dots with a white highlight, drawn the way a person draws eyes on a doodle. Lids as a simple arc. They look at
  things (the gaze rule applies).
- *Why it wins:* the before and after is readable in one frame (line art versus coloured in). It costs less to model than any
  other direction (primitives and tubes). It belongs to the notebook. And "a 3D character that is unmistakably a biro doodle, held
  perfectly on-model while it dances" is the kind of thing viewers do not expect from AI.
- *Risk:* a toon outline done lazily looks cheap. The line must have pressure variation and the scribble shading must sit on the
  form, not slide over it. Gate on a turntable plus one dance clip before building all five.

**Direction 3: things from the desk drawer.** Bugs assembled from 2011 desk objects at real scale: a binder-clip beetle (the wire
handles are its horns), a red push-pin ladybug, a moth with pencil-shaving wings (shavings really do look like moth wings), a
paper-clip-chain caterpillar, a firefly that is a bulb off the jam room's string lights. Tactile, funny, and built almost entirely
from pre-made models. Weakness: they read as toys more than as software bugs, the before and after has no natural form, and tiny
real objects dancing at waist height need a scale cheat. I would keep one piece of this: **the firefly crowd are the string-light
bulbs from the 2011 jam room.** Same warm white, same wire-thin tails. Nobody needs to notice until the outro, when the lights
over the three of them blink once, in time.

**Direction 4: folded paper.** Origami bugs made from ruled notebook paper, coloured by Jade after. Beautiful in stills and fits a
pop-up world. Weakness: folded paper is rigid and faceted, which is the opposite of what a dance needs, and five origami rigs are the
most expensive option here.

#### Concept prompts (Direction 2)

Line-up sheet: "Character line-up on off-white notebook paper with faint blue ruled lines and a red margin line. Five small upright
cartoon insect characters drawn as blue ballpoint-pen doodles that have been inflated into soft 3D forms: rounded simple bodies,
thick rubber-hose arms and legs, mitten hands, big round shoes, dot eyes with one white highlight. Wobbly hand-drawn blue-black ink
outline with visible pen pressure and small ink blobs, ballpoint scribble hatching on the shadow side, bodies otherwise paper white.
Left to right: a ladybug that is an ink blot with a centre line and seven dots, hands on hips; a beetle whose shell is a tight
scribbled spiral, wide shoulders, small horn; a moth drawn in dashed line with empty see-through wings and feathery antennae; a
caterpillar made of five circles in a row, the first with a face and two arms; a firefly shaped like an asterisk with a tail, drawn
twice slightly out of register. Each about half the height of an adult. Soft even light, long soft contact shadows. No text."

Coloured-in sheet: "The same five characters, same poses and outlines, now coloured in with coloured pencil inside the ink lines:
visible pencil stroke direction, slivers of white paper left at edges and as highlights. Ladybug warm red with one spot on her cheek;
beetle deep teal; moth dusty rose wings with two eyespots, outline now solid; caterpillar with each segment a different colour in
rainbow order; firefly ink blue with a tail glowing highlighter yellow. Same paper background and light."

### 4.2 The Eraser

#### Who it is

It is Charlie's eraser, from 2011. It has one belief: *it isn't good enough yet*. It is not cruel. It is tired and dutiful, and it
has been keeping the page clean for fifteen years because nobody told it the song was allowed to exist. It is the reason there is a
save file and not a song.

Two true things about erasers carry its whole arc:

1. **An eraser gets smaller by working.** The crumbs are itself (already in the brief).
2. **An eraser is not grey. It is dirty.** The grey is graphite it has lifted. Rub a dirty eraser gently on clean paper and its real
   colour comes back.

Put those together with one invention: **the grime is everything it ever erased.** Look closely at its grey sides and the smears are
ghost images, pressed in like newsprint on putty: the 2D level tiles from verse 1, the letters of *because*, a colonnade, the stage.
It did not destroy the drafts. It has been carrying them. It is the drawer.

Then the befriending pays off physically:

- 143.5: Jade asks it to fix one wrong line. It does, carefully. A gentle rub on clean paper: one corner comes up pink.
- It hesitates. Then it presses a grimy side flat on the page, like a rubber stamp, and lifts. A column is printed back, in graphite.
- 149.2, "That's it, the **fixtures** and the **functions**": it stamps the fixtures back, one press per beat, and Jade colours
  each one as it lands. The lyric is performed by the two former enemies together. Every stamp leaves it cleaner. By the end of the
  line it is pink, small and empty-handed, and the world is back.
- The rainbow smudge it could never rub off (canon) stays, as a blush.

UNDO is not a class label any more. It is what we watch it do.

#### Design directions

**Direction 1: "It kept everything." (My pick.)** The current character, deepened, so it still matches the first half.
- *Form:* a tall rectangular vinyl block in a **paper sleeve**. Keep the flat, drawn, sleepy-grumpy face: it is the best thing about
  the current design. The face is drawn *on* it in graphite, so when it scrubs hard the brow smudges, and its expression is literally
  worn. No arms. The sleeve has two torn flaps that lift and gesture like the ends of a scarf.
- *How it moves:* big, it travels by rubbing, a slow heavy shove on each beat that leaves a white trail (the trail is how it moves,
  which is why its attacks draw). Small, it **walks the way you walk a heavy box: rocking from one bottom corner to the other.** On
  the beat that is already a dance. Its signature move is the wipe: one long lean across the floor.
- *Before:* huge. Top corners still factory-sharp, working edge rounded and black with graphite, sides smeared grey in the direction
  of its strokes, ghost images in the smears. Sleeve tight like a uniform. Eyes half shut, looking only at the page, never at a
  person.
- *After:* waist-to-chest height on the heroes. Every corner rounded. Classic soft eraser pink with a few grey freckles and the
  rainbow blush. The sleeve, now far too big, hangs open like a coat it has not grown into. Eyes open. It looks at people.
- *Sleeve print:* our own design (do not copy a real brand's stripes): a plain band, a small pencil-drawn star, and `EST. 2011`.
- *Build:* a rounded-box mesh with a handful of blend shapes (corner wear, squash, lean), size animated, grime as a texture mask that
  wipes away, face as an animated decal, sleeve flaps on cloth bones, crumbs as rigid bodies. No skeleton, no mocap.

**Direction 2: the kneaded eraser.** A soft grey putty giant that absorbs what it erases and gets dirtier, never smaller; it can
stretch, split and re-form. The newsprint-transfer idea is literal here. Weakness: it loses "wears itself down", it no longer
matches the first half's block, and a deforming putty character is an expensive simulation.

**Direction 3: the pink wedge.** The classic slanted pink eraser, grey with grime, leaning into its work; small, it is a cute nub.
A stronger silhouette than a box. Weakness: the first half would need the same redesign, and the shape is closely tied to one
well-known product.

**Direction 4: no face until it is given one.** A blank looming slab, frightening because it is featureless; Jade draws its face at
the befriending. A striking image, but it throws away the sleepy face people will already like from the first half.

Take from Direction 2 into the pick: the ghost-image grime and the stamping. Take from Direction 4: for the first shot of its rise
at 123.2, hold it in silhouette with the face in shadow, so the mountain is frightening before it is familiar.

#### Concept prompts (Direction 1)

Before: "A colossal rectangular vinyl eraser standing on a blank white paper plain at night, seen from low down. Dirty grey with
streaked graphite smears running in the direction of rubbing; inside the smears, faint ghost impressions of drawings it has erased:
pixel-art platform tiles, block letters, a row of classical columns. Top corners sharp and clean, bottom edge rounded, blackened and
shedding rubber crumbs. A tight cream paper sleeve round its middle with one plain band, a small pencil star and 'EST. 2011'; two
torn flaps of the sleeve lift like scarf ends. A flat graphite-drawn face on the front: heavy half-closed eyelids, a short grumpy
mouth, the brow slightly smudged; one small rainbow pencil smear on a cheek. A white rubbed trail behind it. Indigo sky, small warm
points of light overhead, a tiny human figure for scale."

After: "The same eraser character, now only chest-high to an adult, every corner worn round, soft classic eraser pink with a few grey
freckles and the same rainbow smear as a blush. The paper sleeve is now much too big and hangs open like an oversized coat. Flat
drawn face, crisp, eyes fully open and looking up at someone off frame, a small uncertain smile. It stands tilted on one bottom
corner, mid rocking step, in a small pile of its own crumbs. Behind it a freshly printed graphite colonnade on white paper, half
of it coloured in. Warm sunrise light from the right, long soft shadow."

### 4.3 How the redesign slots into the build that has started

- **Bugs.** The dance-battle build should animate on a **standard humanoid skeleton with fixed proportions**, whatever skin is on
  it today. If these numbers are locked now, Direction 2 is a mesh-and-material swap later:
  height 0.90 m (ladybug 0.70 m); head-and-body mass 45% of height; leg 30%; arm reach to mid-thigh; feet 1.6x hand length; second
  arm pair as lagged children of the chest; antennae and wing cases on spring bones; the caterpillar as one lead rig plus four
  followers that replay the lead's root and spine a beat late. The current voxel or sprite-canon bodies can serve as proxies on that
  skeleton. The checkerboard full-body glitch should not be ported; a proxy can simply be grey.
- **The glitch behaviours** (one count late, two-count loop, T-pose freeze, growing line, doubled firefly) are timing and
  instancing on top of ordinary dance clips, so they can be built now and are independent of the look.
- **The Eraser.** Act IV is not ported yet, so nothing is blocked. It needs no rig. Build order: block and face decal first (already
  close to the current asset), then size and wear, then the grime mask and stamps.
- **Gate before committing:** one bug (the ladybug) in Direction 2, as a turntable and four bars of dance, both states, next to
  Jade in the stage lighting. If the line does not hold up, fall back to Direction 1 on the same skeleton with nothing lost.

## 5. Pre-made models: what to take, from where, under what licence

Licence checks were done by a research subagent on 2026-12-03 by fetching licence pages and public APIs. "Verified" means the licence
page or API was fetched that day. Individual asset pages were mostly **not** opened: asset IDs come from the sites' APIs, so each
pick needs one look at its own page before download. Our strict rule: commercial use allowed, and no clause or tag restricting AI
use, because renders are used as guides for image and video models.

### 5.1 Sources, strictest first

| Source | Licence | Commercial | Credit | AI clause | Status | Use for |
|---|---|---|---|---|---|---|
| **Poly Haven** | CC0 | Yes | No | None | Verified | Skies (HDRI), rocks and cliffs, plaster and stone textures, small real props |
| **ambientCG** | CC0 | Yes | No | None | Verified | Paper, plaster, marble, travertine textures |
| **Quaternius** (from quaternius.com only) | CC0 per pack page | Yes | No | None | Verified | Stylised ruins, stylised nature, humanoid base rig, animation library |
| **Kenney** | CC0 | Yes | No | None | Verified | Filler nature and blocks, UI pack for the rating pops |
| **KayKit** | CC0 | Yes | No | None seen | Verified on two packs | Chunky humanoid base and 133 humanoid animations as a fallback rig |
| **MakeHuman / MPFB core assets** | CC0 | Yes | No | None | Verified (already used for Jade's hands) | Custom-proportion humanoid bases |
| **Sketchfab, CC0 museum scans** | CC0 | Yes | No | Only if tagged `noai` | Verified per model via API | Amphorae |
| **Sketchfab, CC BY 4.0** | CC BY 4.0 | Yes | **Yes** | Only if tagged `noai` | Verified per model via API | Greek columns, temple, amphitheatre, cypress, guitars, cap, pencil |
| Fab / Megascans (Standard licence) | Fab Standard | Yes, any engine | No | Per-listing "AI usage" field; EULA wording unresolved | **Not fully verified** | Only with a per-listing check; not needed for this plan |
| Smithsonian 3D | CC0 on flagged items | Yes | No | Unverified | Licence pages could not be fetched | Little relevant content; skip |
| Mixamo | Adobe terms | Yes | No | Bans ML training; broad "indirectly improve" wording | **Ambiguous** | Avoid for anything used as an AI guide |

Rules for Sketchfab: skip anything tagged `noai` (the terms ban using it as input to generative AI) and anything tagged
`CreatedWithAI` (provenance). Strip brand marks (a CC licence does not cover a Fender or headphone logo). Do **not** take
Quaternius packs from Sketchfab: its own Ultimate Monsters upload there carries a `noai` tag, while the same pack on quaternius.com is CC0.

### 5.2 Picks

**Sky and light (highest value, all Poly Haven CC0).** One HDRI per row of the colour script, used for sky and ambient, with our
own sun for the key:

| Section | Candidates (Poly Haven IDs) |
|---|---|
| Afternoon to golden hour over sea | `cape_hill`, `spiaggia_di_mondello`, `golden_gate_hills` |
| Sunset (stage) | `venice_sunset`, `the_sky_is_on_fire` |
| Blue hour (dance battle, flood) | `qwantani_dusk_2_puresky`, `kiara_9_dusk`, `aarfontein_dawn` |
| Night (bridge) | `qwantani_night_puresky`, `rogland_clear_night`, `qwantani_moonrise_puresky` |
| Sunrise (lock, final chorus) | `umhlanga_sunrise`, `blouberg_sunrise_2`, `pink_sunrise` |

Prefer the `_puresky` versions (no ground). Check that no landmark or lamp-post shows above the horizon in the framing we use.

**Surfaces (CC0).** ambientCG `Paper001`-`Paper006` as the base grain for the whole world and the erased page; Poly Haven
`white_plaster_02`, `white_stucco`, `white_rough_plaster` for built surfaces; `marble_01` and ambientCG `Travertine001`-`014` for the
stage after the flood. There is **no** pencil-hatch or graphite material on either site: that shader is ours to write (5.4).

**Rocks and coast (Poly Haven CC0).** `coastal_cliff_01/02/04`, `coast_rocks_01/02/03/05`, `boulder_01` for the near shoreline and
the cliff under the rooms, replacing the nearest voxel cliffs. Decimate and use shape only.

**Vegetation.**
- Cypress: "Cypress Tree - Low Poly" by nenjo (toon style) or "Cypress tree" by ElectroNick, both Sketchfab **CC BY 4.0**, no `noai`
  tag. Poly Haven has no cypress. A cypress is also a few minutes of procedural work (a tapered column of leaf cards), which avoids
  the credit; I would try procedural first and keep nenjo's as the reference shape.
- Fillers: Quaternius **Stylized Nature MegaKit** (CC0; only part of it is free; cypress not confirmed) for shrubs, flowers, rocks.
  Poly Haven `shrub_01`-`04`, `flower_gazania`, `flower_ursinia`, `grass_medium_01` for close foreground.

**Architecture.**
- Quaternius **Ultimate Modular Ruins Pack** (CC0, 90 models, free). The page does not say whether it has classical columns; open it
  before relying on it.
- Greek-specific, Sketchfab **CC BY 4.0**: "Greek Doric Column" (ChrisCLP), "Broken ancient greek column debris" (oneironauticus),
  "Greek Temple" (miraistudio, 25k faces), "3D Structure Greek Amphitheatre" (Lyonesse.Burgers) as a proportion reference for the stage.
- Amphorae as set dressing, **CC0** museum scans: "1970.16 Neck Amphora" (clevelandart), "Black-Figure Neck Amphora, c. 540 BCE"
  (artsmia). Poly Haven `marble_bust_01` (CC0) for one statue.
- My view: columns, steps, blocks and the amphitheatre are simple, repeated, and tied to our blocking. **Build them procedurally**
  (fluted shaft, real capital, entasis) and use the library pieces for the irregular things: broken drums, debris, amphorae, a bust.

**Hero and story props.**
- Charlie's cap: "Flat Cap (newsboy style)" by youssefdarwish01, Sketchfab **CC BY 4.0**, 7k faces. One model for head, throw and
  trampoline.
- Pencils and the Eraser's base shape: Poly Haven `stationery_supplies` (**CC0**, pencil and eraser) as a real-scale reference. The
  hero pencils and the Eraser stay hand-made (canon details).
- Guitars: the current Godot guitars read well; keep them. If a close-up needs more, "Acoustic Guitar" (Tnkii) and "Stratocaster"
  (Varin), both **CC BY 4.0**, with the headstock logo removed.
- Amp: none was found in the research. Search Poly Haven and Sketchfab CC0/CC BY for a small combo amp; otherwise it is a box with a
  grille, a handle and four knobs.
- Stool, lantern, vases for the outro room or set dressing: Poly Haven `wooden_stool_01`, `Lantern_01`, `ceramic_vase_01`-`04` (CC0).
- Tripod: "Gurley Burt Solar Transit c. 1907" (n.tendetnik, **CC BY 4.0**) is a handsome brass instrument that would suit the
  connector; whether the legs are included is unconfirmed. The current tripod is acceptable.
- Rating pops and the two menu frames: Kenney `ui-pack` (CC0) as a starting kit, restyled to the half-1 pixel HUD.

**Humanoid base for the bugs.** Quaternius **Universal Base Characters** (CC0; "Teen" proportions; part free) share a rig with the
Universal Animation Library we already use, so they are the natural skeleton donor. KayKit Adventurers plus Character Animations
(CC0) are the chunkier fallback. MakeHuman/MPFB (CC0) if we need unusual proportions.

**Pre-made bugs: none recommended.** No free CC0 rigged upright cartoon bug pack exists that the research could find. The nearest
is "Rigged Stylized Green Ant Character" by hayqart (Sketchfab CC BY 4.0, rigged, no animations, upright stance unconfirmed). It
could be a proxy dancer for a day, but it is someone else's character. The others found (scritta ladybug, caledhril_01 firefly,
NilKnight caterpillar) are six-legged or unrigged.

### 5.3 What stays hand-made or procedural

- **The bugs** (section 4): story characters, simple forms, need our skeleton.
- **The Eraser**: canon character; a rounded box with a drawn face.
- **Everything made of writing**: 出发, the chant characters, FIXTURES / FUNCTIONS, 绽, `because`, Charlie's handwriting, the ground
  grooves. These come from stroke data and must stay exact.
- **Puzzle devices**: connector, receiver, plate, gate, beam. They are a designed family and the port is geometry-exact.
- **Hero pencils, the giant pencil, the jacket details**: canon.
- **The amphitheatre and near columns**: procedural, on the existing footprint, so approved blocking does not move.
- **The firefly crowd, the colour wave, crumbs, shards**: simulation and shader work.

### 5.4 Restyling: how a library model becomes part of this world

One material recipe for every imported or procedural mesh, so mixed sources read as one hand:

1. **Throw away the model's own textures.** Keep shape and, if useful, its normal map.
2. **Albedo = paper.** Cream, with ambientCG paper grain in triplanar projection at one world scale everywhere.
3. **Shadow = hatching.** Where light falls off, blend in pencil hatch strokes (two directions, density by darkness), in object space
   so it does not swim.
4. **Edges = pencil line.** A graphite outline with slight wobble and pressure variation; lines overshoot at corners on the
   "draft" architecture.
5. **Colour = coloured pencil.** When an object is painted, its colour arrives as stroke-textured tint with a little paper showing
   through. One hue family per object, from the colour script.
6. **Scale to real size**, check each rests on something (physics settle for loose props), and add each CC BY item to
   `docs/credits_models.md` (author, title, URL, "CC BY 4.0") on the day it is imported.

The smooth cast keeps its own skin and cloth shading. A soft version of the same outline and a touch of paper grain in their shadows
is enough to seat them in the world.

## 6. Priorities (impact on the viewer against cost for this pipeline)

| # | Upgrade | Impact | Cost | Notes |
|---|---|---|---|---|
| 1 | **Sky per section + cobalt sea + tinted depth haze** | 5 | 1 | Poly Haven HDRIs, CC0. Days, no modelling. Fixes the largest gap to the keyframes |
| 2 | **The paper / hatch / pencil-line material** on the whole world | 5 | 3 | The thing that makes it look drawn and lets mixed sources sit together. Gate on one room |
| 3 | **Bugs: lock the humanoid skeleton and proportions now; ladybug look test in Direction 2** | 5 | 2 now, 3-4 for all five | Unblocks the dance build today; the look follows as a skin swap |
| 4 | **Near-camera voxel clean-up**: cypresses, causeway, flooded ground, near walls | 4 | 2 | Removes the Minecraft read next to the smooth cast. Far voxels stay |
| 5 | **Puzzle readability**: cyan beam, amber plate, visible field, bigger receiver, fewer and bigger switches | 4 | 1 | Parameter and material changes on existing props |
| 6 | **Stage rebuilt as a small real amphitheatre + white key on faces** | 4 | 2 | Needed by the dance battle and the gang vocal |
| 7 | **The Eraser, Direction 1**: wear, grime with ghost images, stamping, pink underneath | 5 | 3 | Act IV is not ported, so this replaces work |
| 8 | **Set dressing from libraries**: amphorae, broken drums, bust, coastal rocks, shrubs | 3 | 1-2 | Sparingly: three items per frame at most |
| 9 | **Hero prop polish**: one cap model, a real amp, giant pencil detail | 2-3 | 1 | Close-ups only |
| 10 | **Erased-world design**: paper ground, grooves, shaped colour skins | 4 | 2 | With the bridge section of the brief |

If only three happen: 1, 2 and 3.

## 7. Questions for Jade

1. **Bugs as ballpoint doodles that get coloured in** (4.1, Direction 2), with the software-bug dance identities: go to a ladybug
   look test, or stay with the sprite canon?
2. **The Eraser "kept everything"** (4.2): grime made of what it erased, stamping the fixtures back while you colour them, pink
   because it comes clean. Yes?
3. **Is it Charlie's eraser?** `EST. 2011` on the sleeve makes it his. Too much, or right?
4. **CC BY models** need a credit line each (cap, columns, cypress if not procedural). Fine to add to the credits, or CC0-only?
5. **Voxels**: keep them for distance and remove them near the cast, as proposed, or do you want them gone, or kept everywhere?

## 8. Concept stills (2026-12-03)

Made with gpt-image through Codex, $0. Folder `assets/concepts/half2_r1/`; prompts and my notes on each in `prompts.md` there; job
files with the exact prompts in `work/concepts/job_*.md`. Review page with decision cards: `docs/pages/concepts_half2_local/index.html`.

| Idea | Stills |
|---|---|
| Bugs, direction 2 (ballpoint doodles, section 4.1) | `bugs_d2_doodle_line.png`, `bugs_d2_doodle_colour.png`, `bugs_d2_3d_turnaround.png`, `bugs_d2_3d_with_jade.png`, `bugs_d2_stage_before.png` |
| Bugs, other directions | `bugs_d1_sprite_canon.png`, `bugs_d3_desk_drawer.png`, `bugs_d4_folded_paper.png`, `bugs_d4_paper_coloured.png` |
| Eraser, direction 1 (kept everything, section 4.2) | `eraser_d1_before.png`, `eraser_d1_wear_sequence.png`, `eraser_d1_ghost_closeup.png`, `eraser_asked_for_help.png`, `eraser_stamps_fixtures.png`, `eraser_d1_after.png` |
| Eraser, other directions | `eraser_d2_kneaded.png`, `eraser_d3_wedge.png`, `eraser_d4_faceless.png` |
| The drawn material (section 5.4) | `world_lookdev_material.png` |
| One-night colour script (brief section 2) | `world_one_night.png` |
| The turn as a falling flat (main doc 1.3) | `world_flat_falls.png` |
| The unison shot with the firefly crowd (main doc 1.7) | `world_crowd_syncs.png` |
| Charlie's handwriting in the page (main doc 1.8) | `world_stuff_i_read.png` |

What the stills changed in my view: the doodle look holds up as a 3D volume (the turnaround), so I still pick it. The sprite-canon
and folded-paper sets are both better than I expected and are safe fallbacks on the same skeleton. For the Eraser, the ghost-image
grime works best close up; the small pink form must stay a block and be waist-to-chest high, which the generator kept shrinking.
The no-face slab is the most poster-like single image and could be used for the Eraser's first silhouette shot without changing
the character.

## 9. Round 2: "vibecoded into completion" (the world-completion system)

Jade, 2026-12-03: "it would be really cool if every action they took (playing music, dancing, solving puzzles) was actively
causing the world to get vibecoded into completion." This section makes that the rule of the whole second half and is written
for the Godot room-test agent. It builds on the drawn look (section 5.4), which Jade approved for an in-engine test.

### 9.1 The idea in one line

The 3D world starts as a pop-up book nobody has opened and ends, at sunrise, as a finished, living place. **Nothing in it
advances unless one of the three of them does something, on a beat, and you can see the change leave their body and cross the
ground.** In the first half the level ran out and the Eraser ate it from behind. In the second half the world grows outward from
them.

### 9.2 Two channels, five looks

Every surface has two values. They are separate because the Eraser removes one and cannot touch the other (approved rule:
graphite erases, colour does not).

- **f, fixture (structure), 0 to 1.** Graphite. Drawn by the right-hand pencil, resolved by music, raised by solved puzzles.
- **g, function (colour and life), 0 to 1.** Coloured pencil. Drawn by the left-hand pencil, spread by dance, completed by sync.

| Look | f | g | What you see |
|---|---|---|---|
| **BLANK** | 0 | 0 | Cream paper. Structures lie flat on the page as unopened pop-up pieces; only faint guide lines |
| **SKETCH** | 0.5 | 0 | Pieces stand up. Paper-white surfaces, loose graphite construction lines that overlap and wobble (redrawn 8 times a second), boxes and ellipses roughing the forms, guide lines running past the geometry. No shading |
| **FIXTURE** | 1 | 0 | A clean pencil drawing in 3D: one steady outline, neat hatching in the shadows. This is the "drawn look" in its resting state |
| **FUNCTION** | 1 | 0.5 | Coloured in: coloured-pencil strokes, a little paper showing through. Things start to work (lamps light, water runs, doors open) |
| **LIVE** | 1 | 1 | Finished: strokes settle into full colour and light, wind in the trees, glitter on the sea, flowers, birds |

One more state falls out of the two channels for free: **f = 0 with g > 0** is colour with no structure under it, which is exactly
the floating colour skins of the erased world.

Voxels have a place here: far geometry Jade said to keep can simply be the BLANK/SKETCH stand-in for land nobody has reached.

### 9.3 What each action does

| Action | Who | Effect | How it looks leaving the body |
|---|---|---|---|
| **Draw** (graphite pencil, right hand) | Jade | f: 0 → 1 on one object, one stroke per accent | The object's lines draw on in stroke order from the pencil tip |
| **Colour** (blue-cap pencil, left hand) | Jade | g: 0 → 0.5 on one object, or along her path | Hatch strokes spread from the tip or from her feet (already approved for cypresses and the paint run) |
| **Play a chord / hold a note** | Max | f: SKETCH → FIXTURE inside an expanding ring; things already coloured start *working* (g 0.5 → 0.75) | Pencil-drawn sound-wave arcs in cyan roll out along the ground; wobbly lines **snap clean** as the ring passes. Music quantises the sketch |
| **Strum** | Charlie | A small steady ring round him doing the same, half strength; keeps nearby lamps lit | Soft amber ripple on each strum |
| **Ship** (hat lands on something) | Charlie | That one object jumps straight to LIVE (f 1, g 1) | A single bounce and an amber flash. One hat, one finished thing |
| **Solve a puzzle** | Any two or three together | The next chunk of world goes BLANK → SKETCH: it pops up | Pieces hinge upright in a wave travelling away from the solved device, one per 8th note, with a spring overshoot |
| **Dance step that lands on the beat** | Anyone | g: +0.25 in a small patch under the foot; flowers at LIVE | A hatch-edged footprint of colour that spreads for one beat |
| **Dance in sync** | A group | Patch radius multiplies with SYNC; at 100% it becomes one wave | The k09 colour wave: the flood is this rule at full strength |
| **Walk** | Anyone | Nothing, except the short trail of flowers already approved for Jade | Keeps "action" special |

So the three kinds Jade named each own one visible job: **puzzles raise the world, music cleans the lines, dance brings colour and
life.** The pencils do by hand, one object at a time, what the group later does at scale.

Friends join the system when they join the band: after 121.4 the bugs' steps colour too; after 149 the Eraser's stamps set f to 1
(it gives back fixtures), which is why the rebuild is fast.

### 9.4 Reading it in one second

1. **The cause is a body on a beat**: a strum, a foot, a hat, a pencil stroke. Never a UI event.
2. **A front leaves that body** and crosses the ground at a set speed, in that hero's colour for the first few frames (Max cyan,
   Charlie amber, Jade rainbow), then fades to neutral. The front is drawn like the medium: arcs for sound, hatch strokes for colour,
   a fold line for pop-ups.
3. **Before and after differ in kind**, not degree: wobbly to steady, line to colour, flat to standing.
4. **One kind of event per shot** in the early sections, so the viewer learns the three rules separately before the battle mixes them.
5. The world never advances off screen and then gets revealed. If it changed, we saw who did it.

### 9.5 The ramp across the night

| Section | Time | What they do | World at the end of the section |
|---|---|---|---|
| Turn | 80.8 | The flat falls | BLANK: pop-up pieces lying on the page |
| Whistle hook | 81.4-86.4 | The trio's dance-walk; Max's accent hits | Near pieces pop up to SKETCH along their path; far land BLANK. Jade colours a few cypresses by hand |
| FIXTURES / FUNCTIONS | 86.4-94.2 | Jade draws the slab; Max's chord | Room A snaps to FIXTURE on the chord; the beam's parts go to FUNCTION. Solve: the climb pops up |
| Verse 2 rooms | 94.2-107.15 | Two solves, hats, colouring | A corridor of FIXTURE with FUNCTION patches behind them; SKETCH to either side; the amphitheatre pops up on the Room B solve |
| Stage | 107.15-110.4 | The band plays | The amphitheatre goes clean FIXTURE in three rings, one per stutter stop |
| Dance battle | 110.4-119.0 | Steps, then steps in time | Colour patches under the band's feet only; then under the bugs' feet as each syncs |
| Flood | 119.0-123.2 | Unison | FUNCTION everywhere in sight, glowing |
| Erasure | 123.2-129.3 | (The Eraser acts, not them) | f → 0 island-wide. Colour skins float. Paper ground |
| Bridge | 129.4-139.4 | Jade shades, Max holds the note | The grooves show the old f as a ghost. Lock: 画 |
| Befriend, rebuild | 143.5-154.2 | The Eraser stamps, Jade colours | f back to 1 in stamped pieces, g following her pencil |
| Gang vocal | 154.3-160.8 | Nine dance in sync | LIVE: wind, water, birds, every string light on. **The world is finished at sunrise** |
| Build | 161.7-173.4 | They run | The world now completes *ahead* of them, faster than they run. The opposite of verse 1 |
| Drop 2 | 174.4 | | Beyond LIVE: photoreal (as approved) |

### 9.6 Implementation notes for the Godot room test

**Material.** One shader for all world meshes with two inputs per fragment, `f` and `g`, and these layers:
- paper albedo (triplanar grain), always on;
- line layer: `sketch_lines` (several offset, noisy strokes; vertex or screen jitter stepped at 8 fps; extension past corners) blended
  to `clean_line` (single stroke) as f goes 0.5 → 1; below 0.5 the mesh is folded flat (see pop-up);
- hatch layer in shadow, weight `smoothstep(0.6, 1.0, f)`;
- colour layer: albedo tint × stroke texture, weight `smoothstep(0.0, 0.5, g)`;
- live layer: full lighting response and less paper, weight `smoothstep(0.5, 1.0, g)`; also gates wind, water and emissive.
If outline is done as a post pass, pass f through a screen buffer so the pass can switch stroke style per pixel.

**Where f and g come from.** `value = max(base, fronts)` per channel:
- `base`: a per-instance uniform pair on each object (for single-object events: draw, colour, ship, stamp);
- `fronts`: a global table of wave events sampled in the shader, so a front crosses geometry per pixel instead of popping whole
  objects. Each event: origin (xyz), start time, speed, max radius, channel (f or g), target value, tint. A fragment takes the
  target if `distance(frag, origin) < (now - t0) * speed`, with the edge broken up by a stroke-noise texture over a 0.3-0.6 m band so
  the front looks drawn, and the tint shown only within that band. 32 simultaneous events are plenty; a small float data texture
  set as a global shader parameter works.
- Monotonic, except **erase** events, which lower f only (g is never lowered).

**Pop-up.** Each structure has a hinge axis on its base and a parameter p (0 flat, 1 upright), animated with a short spring
(overshoot about 8%, settle in 6 frames). p reaching 1 sets base f to 0.5. Driven by solve events and by proximity in the whistle hook.

**Events.** One JSON track keyed to song time, authored against the measured beat grid, each entry `{t, type, source, target or
origin, params}` with types `draw, colour, chord, strum, ship, solve, step, sync_wave, erase, stamp`. Suggested defaults at the act-3
tempo (beat 0.411 s): step = radius 1.2 m in one beat; chord = 14 m in two beats; strum = 4 m in one beat; solve wave = one piece
per 8th note; flood = island radius in four bars.

**The room to test on: Room A, 86.4-94.2** (cues from `game_design_half2_r5.md`):

| t | Event |
|---|---|
| 86.40 | State: the room is SKETCH within 20 m of the trio, BLANK beyond; the gate and far mesa lie flat |
| 86.63 / 86.87 / 87.10 | `draw` ×3: Jade's three slashes are the slab's three strokes; slab f 0 → 1 |
| 87.26-87.81 | Stop. Nothing changes (the rule: no action, no change) |
| 88.86 | `ship`: Charlie lands on the plate; plate to LIVE, amber |
| 89.68 | `solve` (small): the receiver post pops up |
| 89.95 | `chord`: Max. A cyan ring from the amp, 14 m in two beats: SKETCH → FIXTURE across the room; the beam path, crystal and receiver go to FUNCTION |
| 90.375-91.085 | Freeze on the glamour frame: a clean pencil room, one cyan line, the rest of the world still loose sketch |
| 92.56 / 92.90 / 93.20 | `chord` ×3 (hey hey hey): three small rings |
| 92.56-94.20 | `colour`: Jade colours the slab bridge as she crosses, g following her feet |
| 94.20 | `solve`: the gate drops; the climb's terraces pop up in a wave away from the gate, one per 8th |

What to show Jade from the test: the 89.95 chord ring in motion, and a held frame at 90.4 with all three states in one view.

## 10. Round 2: the stationery bugs and the Eraser

Jade picked the desk-drawer direction ("really, really cool, especially since the eraser is there") and noted the rhyme with
rewind-take-two, where a monochrome engraved city bursts into colour and giant books are the architecture.

### 10.1 Why this is the right pick, and what it unlocks

- **Everyone they meet in the 3D world came out of the same drawer.** The bugs, the Eraser, the giant pencil. The video's
  dedication is "For every partial project in a drawer." The drawer is now on screen.
- **Scale explains itself.** The band are living on a notebook page, so they are a few centimetres tall, and real stationery at
  real size is waist-high to them. A pencil is a tower. An eraser is a hill.
- **Their "bugs" are real malfunctions**: a jammed clip, a flickering bulb, a tangled chain, a snapped lead, a pin one hole off.
  Nobody needs to know any programming to see that something is stuck.
- **The rhyme with rewind**: ordinary objects at architectural scale, and a grey world that earns its colour. Two cheap echoes are
  worth doing: the SYNTAX and MANUAL books in the rap as real giant books, and the stage as something recognisably from a desk only
  on a second viewing (a roll of tape is a round stage; a stack of sticky notes is a flight of steps). Do not turn the whole world
  into a desk: it stays the drawn Mediterranean draft Jade approved. The desk shows through at the edges.

### 10.2 The cast (software-bug identities merged; my proposal, the card is still open)

Each is one hero object plus a shared limb kit, so the five read as a crew: **arms and legs of vinyl-coated paper-clip wire** in the
bug's colour, **ball-head map pins for hands**, **pink pencil-cap erasers for shoes**, **stick-on googly eyes**. Big hands, big shoes
and big eyes carry the pose in a wide shot; the wire only connects them.

| Name | Object | Bug it is | Drawer state (unfinished) | Befriended | Dance identity |
|---|---|---|---|---|---|
| **Pin** (ladybug, leader) | Red dome push-pin head worn as a shell, marker dots, steel point as a tail | **Off-by-one**: a pin that always lands one hole over | Scuffed, one dot smeared out of place, one count behind | Polished red; the stray dot sits on her cheek | The echo: every move one count after the line, on purpose |
| **Clip** (beetle) | Black binder clip on end; the two wire handles flip up as looped horns | **Infinite loop**: its handles are loops, and it gets stuck in one | Handles jammed crooked; spins on the spot | Handles flip in time like arms thrown up | The hook repeat, and the backspin (a binder clip on its back spins beautifully) |
| **Nib** (moth) | Yellow pencil stub with a snapped tip; pencil-shaving wings as a cape | **Null pointer**: a pencil with no point | Grey limp shavings; reaches for the light and freezes | Sharpened by Jade in one twist: a fresh coloured shaving curls off and becomes a new wing | The freeze, exactly on the stutter stops |
| **Link** (caterpillar) | A chain of paper clips; the first stands up and has the eyes and arms | **Overflow**: keeps hooking on more clips | Plain steel, tangled round its own feet; trips the line | Each link a different colour; untangled | The wave, passed down the chain a beat at a time |
| **Bulb** (firefly) | One fairy-light bulb off the jam room's string, cut cable as a tail, tracing-paper wings | **Flaky**: a loose bulb | Dark with a random flicker | Steady warm light that pulses on 2 and 4 | The clap; and it is the key light in the bridge |

The crowd in the seats is **the rest of that string of lights**, hundreds of bulbs on their wire draped along the stone rows,
flickering at random until the sync. That replaces the anonymous firefly swarm and it is the same string that hangs over the
three of them in the 2011 jam-room drawing.

Before and after is the same parameter as the world's: in the drawer state every bug is dulled under **graphite dust** (the same
grime as the Eraser); befriending cleans it to full colour from the feet up. Googly-eye pupils roll loose when a bug is stuck and
hold a gaze once it is in sync, so the eyes tell the state in a close-up.

### 10.3 Body plan and the dance build

- **The shared humanoid dancer skeleton works for all five.** Legs, arms, hands and feet are ordinary chains (wire skinned along
  them bends like a noodle, which suits wire).
- **The torso is a rigid object.** A push-pin or a binder clip cannot bend at the waist, so weight the whole body to the chest
  bone and let spine motion become a lean of the whole object. Dance clips that depend on body rolls will read stiffer on bugs than
  on the band; pick clips that live in the arms, legs and bounce. That stiffness is charming, not a defect, but it should be chosen.
- **No neck on Pin, Clip and Bulb**: eyes sit on the body; head rotation from mocap is dropped or turned into a small eye-direction
  offset. Nib has a head end (the pencil tip).
- **Extras outside the humanoid rig**: Clip's two handles (one hinge each), Nib's two shaving wings (three cloth bones each),
  Link's four follower links (each replays the lead's root motion one beat later and has two tiny feet), Bulb's cable tail
  (spring bones) and an emissive plus a real light.
- **Physics**: these are hard objects. Feet must plant, and Clip's backspin must rest on real contact with the stage.
- **Sourcing**: a binder clip, push-pin, paper clip, pencil stub and bulb are simple enough to model exactly, and exact real
  proportions are the charm, so model them (or take Poly Haven `stationery_supplies`, CC0, for the pencil and eraser, and check the
  libraries in section 5 for the rest). Materials are real: glossy plastic, sprung steel, wood, glass. The drawn-look shader does
  **not** go on them. They are objects that fell onto the drawing, and their realism against the pencil world is the point.
- **This does not block the build that has started**: same skeleton, same clips. The current bodies remain proxies until these
  models exist. Height: 0.9 m at the band's scale (Pin 0.7 m).

### 10.4 The Eraser, refined

Decided by Jade: "kept everything"; it is implied to be Charlie's from 2011, with no date on it.

- **How it is implied**: it is the same pink block eraser that sits on the desk in the 2011 jam-room drawing (opening and outro),
  small, next to the laptop. No text needed. If the opening art is not to be touched, add it only to the outro spread.
- **Form**: a rectangular vinyl block, about 1.6 times taller than wide, in a cream paper sleeve with one plain band and a small
  pencil star. It stays a block at every size; the generator kept turning the small state into a pebble and that is wrong.
- **Sizes**: a hill at 123 s; **waist-to-chest on the band** from 143 s on.
- **Face**: flat, drawn on in graphite, heavy lids. It smudges when the Eraser scrubs.
- **Grime**: graphite smeared in the direction of rubbing, holding ghost drawings (half-1 level tiles, the *because* letters,
  columns, the stage). Readable only in close-up and in raking light.
- **Movement**: big, it shoves once per beat and its trail is its path. Small, it rocks from corner to corner. No arms; the two torn
  flaps of the sleeve gesture.
- **Stamping** (149 s): it rocks forward and presses a grimy face flat to the page, like a stamp, once per beat; what it lifts off
  leaves a graphite piece standing (f = 1) and a clean pink patch on the Eraser. Jade colours each piece as it lands.
- **Materials**: real rubber, like the bugs. It is an object, not a drawing.
- **Rig**: none. A rounded box with blend shapes for wear and squash, size animated, grime as a mask that wipes away, face as an
  animated decal, sleeve flaps on cloth bones, crumbs as rigid bodies.

## 11. Round-2 concept stills

Big PNGs in `assets/concepts/half2_r2/` (gitignored), notes and known misses in its `prompts.md`, exact prompts in
`work/concepts/job_r2.md`, review page `docs/pages/concepts_half2_local/` (version `concepts-r2-2026-12-03`, open decisions only).
Ten stills, $0. What they showed: the shared limb kit makes five different objects read as one crew; the drawer state (graphite
dust) and the befriended state are the same models with one dirt parameter; real objects on a drawn stage work. Corrections to carry
into modelling: bugs waist-high (the stills made them thigh-high); the chord ring as pencil arcs with a brief cyan tint, not a neon
ring; the flood as coloured-pencil hatching, less saturated than the still.
