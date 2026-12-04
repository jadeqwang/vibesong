# Job: Eraser textures (image generation only)

Use your built-in image generation tool (gpt-image). Do NOT edit any other files, no git, no network calls besides the image tool.
Save each image as PNG at exactly the path given, one at a time, in order. Look at each result and check it against its prompt;
regenerate ONCE if it clearly misses (readable words or letters forming words, a 3D/shaded sculpted face instead of a flat
drawing, coloured or grey background where pure white is asked, eyes fully shut on the sleepy face).
After each saved image append `SAVED <filename>` to /home/jade/Documents/vibesong/bakeoff/common/desk/out/tex_raw/codex.log.
When all are done append `TEX_DONE` (or `TEX_FAILED <reason>`).

These are flat 2D texture images for a 3D model of a cartoon eraser character. They will be keyed out on pure white, so the
background must be PURE FLAT WHITE (#FFFFFF), no paper texture, no shadow, no border, no vignette, nothing outside the drawing.

## 1. /home/jade/Documents/vibesong/bakeoff/common/desk/out/tex_raw/face_sleepy.png  (SQUARE 1024x1024)
A flat face drawn in soft graphite pencil, like a doodle drawn directly onto a rubber eraser, front view, centred, filling about
80% of the width. Character: tired, dutiful, sleepy-but-kind, a bit grumpy, NOT asleep. Two thick, slightly furrowed graphite
eyebrows drawn as bold short strokes; two eyes HALF-LIDDED: heavy flat upper eyelid lines cutting across each eye, the lower half of
a dark round pupil visible under each lid, white of the eye left as the paper white, eyes looking down and slightly to one side;
a small short mouth, a flat line very slightly turned down at the corners; a tiny nose mark (one small curved stroke). On the
viewer's right cheek, one small diagonal smear of rainbow coloured pencil (red, orange, yellow, green, blue, violet stripes),
like a blush that could never be rubbed off. Line quality: real graphite pencil, slightly smudged, varied pressure, a little
graphite dust around the brows. Completely flat drawing, no 3D shading, no sculpted eyeballs, no body, no outline of a head:
just the features on pure white.

## 2. /home/jade/Documents/vibesong/bakeoff/common/desk/out/tex_raw/face_awake.png  (SQUARE 1024x1024)
The SAME face drawn by the same hand in the same graphite pencil style, same layout and same scale on the page, now befriended:
brows lifted and relaxed, eyes FULLY OPEN, round, dark pupils with a small white highlight, looking slightly up as if at someone
taller; a small, slightly uncertain kind smile; the same tiny nose mark; the same rainbow coloured-pencil smear on the viewer's
right cheek, now with three or four tiny grey freckle dots near it. Flat drawing on pure white, no 3D shading, no head outline.

## 3. /home/jade/Documents/vibesong/bakeoff/common/desk/out/tex_raw/grime_ghost.png  (LANDSCAPE 1536x1024)
A flat texture of graphite grime, as if a dirty rubber eraser had absorbed everything it ever erased: soft grey graphite smears
and smudges streaked in one diagonal rubbing direction (lower-left to upper-right) covering the whole image fairly evenly, with
light patches between them. Pressed faintly into the smears, ALL OVER the image (not only at the edges), many faint ghost
pencil drawings at different small sizes, partly rubbed out: pixel-art platform game tiles and blocky staircases, rows of
classical Greek columns with scroll capitals, a round drum-shaped stage, flights of steps, some isolated mirrored block-letter
shapes that do NOT form any readable word. Monochrome graphite grey only, no colour. Pure white where there is no graphite. The
left and right edges should continue into each other (seamless horizontally). No frame, no border, no paper texture.

## 4. /home/jade/Documents/vibesong/bakeoff/common/desk/out/tex_raw/grime_ghost_b.png  (LANDSCAPE 1536x1024)
A second, different tile of the same grime texture (same style, same density, same diagonal rubbing direction, different
arrangement of ghost drawings: more columns and a round stage seen from slightly above, a few pixel tiles, a staircase, a few
loose mirrored letter shapes that do not form words). Pure white background, monochrome graphite, seamless horizontally.
