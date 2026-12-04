#!/usr/bin/env python3
"""Round 2 prompt files for jade_r2 / max / charlie head views."""
from pathlib import Path
W = Path('/home/jade/Documents/vibesong/work/jade_turn_r1/prompts')
frame = (W / '_frame.txt').read_text()
N = "Expression NEUTRAL: relaxed face, mouth closed, no smile, eyes open, looking straight ahead in the direction the head faces."
def views(p, smile, extra_sing=''):
    return {
 'q34_l': f"three-quarter view: head and shoulders turned 45 degrees so the nose points toward the LEFT edge of the image; both eyes visible, far cheek contour visible, near ear fully visible. {N}",
 'q34_r': f"three-quarter view, a full 45 degrees: head and both shoulders rotated toward the RIGHT edge of the image (nose points right, halfway between front and profile); both eyes visible, the near ear (image-left) fully visible. {N}",
 'profile_l': f"exact side PROFILE view, 90 degrees: the nose points toward the LEFT edge of the image; only one eye visible; clear silhouette of forehead, nose, lips, chin and jaw line; the ear fully visible. {N}",
 'profile_r': f"exact side PROFILE view, 90 degrees: the nose points toward the RIGHT edge of the image; only one eye visible; clear silhouette of forehead, nose, lips, chin and jaw line; the ear fully visible. {N}",
 'back': "exact BACK view of the head and shoulders, seen from directly behind, face not visible at all; the ears just showing at the sides; collar and shoulders visible.",
 'q34_high': f"three-quarter view from a slightly HIGH camera angle (camera about 20 degrees above eye level, looking down): the nose points toward the LEFT edge of the image; the top of the head clearly visible; both eyes visible. {N}",
 'q34_low': f"three-quarter view from a slightly LOW camera angle (camera about 20 degrees below eye level, looking up): the nose points toward the LEFT edge of the image; the underside of the chin and jaw visible; both eyes visible. {N}",
 'high_front': "front view from a HIGH camera, about 45 degrees above, looking down onto the top of the head, the face toward the bottom of the image; the top of the head and hairline clearly visible, shoulders just visible. Neutral expression.",
 'front_blink': "straight front view, head upright and symmetrical. Expression neutral with both EYES CLOSED gently (a blink), upper eyelids and lashes resting down, mouth closed.",
 'front_smile': f"straight front view, head upright and symmetrical, looking at the camera. Expression: {smile}",
 'q34_smile': f"three-quarter view: head turned 45 degrees so the nose points toward the LEFT edge of the image, both eyes visible, near ear visible. Expression: {smile}",
 'front_sing': f"straight front view, head upright and symmetrical, looking at the camera. Expression: SINGING a long open 'ah' vowel: mouth open in a tall oval, upper teeth showing, tongue low, jaw dropped, eyebrows slightly raised, eyes open and bright.{extra_sing}",
 'q34_sing': f"three-quarter view: head turned 45 degrees so the nose points toward the LEFT edge of the image, both eyes visible, near ear visible. Expression: SINGING a long open 'ah' vowel: mouth open in a tall oval, upper teeth showing, tongue low, jaw dropped, eyebrows slightly raised, eyes open and bright.{extra_sing}",
    }
# Jade r2
jb = (W / 'jade_r2/_base.txt').read_text()
jb += "The SECOND reference is the previous version of this exact view of her: keep its pose, head angle, camera angle, expression and framing exactly, and apply only CHANGE 1 (where the forehead is visible) and CHANGE 2 (wherever the jacket is visible).\n"
jv = views('her', "her warm, gentle CLOSED-mouth smile, cheeks lifted, eyes slightly narrowed by the smile.")
jv['back'] += " Centre parting running over the crown, long straight black hair down the back; the white jacket's stand-up band collar and the two snap epaulet straps on the shoulders visible."
jv['front_surprised'] = "straight front view, head upright and symmetrical, looking at the camera. Expression: SURPRISED: both eyebrows raised high, eyes wide open, mouth slightly open in a small 'oh'. With the eyebrows raised this high, the forehead that remains between the raised eyebrows and the hairline is still a normal, ordinary forehead height (that is how tall her forehead is)."
jv['front_smile_headphones'] = "straight front view, head upright, looking at the camera, with her warm gentle CLOSED-mouth smile. In THIS view she also wears her black headphones with orange rims resting around her neck over the band collar."
for k, v in jv.items(): (W / f'jade_r2/head_{k}.txt').write_text(jb + 'VIEW: ' + v + '\n' + frame)
# boys
for c, smile in (('max', "a calm, gentle, quiet CLOSED-mouth smile, small and kind."), ('charlie', "his soft, gentle HALF-smile, mouth closed, one corner of the mouth a little higher, kind eyes.")):
    b = (W / f'{c}/_base.txt').read_text()
    b = b.replace("The first references show ONE character", "The FIRST reference is his approved model-sheet front view: match its face, hair, proportions, colours, rendering style, lighting, background and head scale exactly. It and the next references show ONE character")
    b = b.replace("The LAST reference shows a different cast member (a girl) on the finished model sheet: copy ONLY its rendering style, skin shading, lighting, plain grey background, framing and head scale in the frame, so the cast reads as one film; do not copy her face, hair or clothes.", "The LAST reference shows a different cast member (a girl) in this same view on the finished model sheet: copy ONLY its pose, head angle, camera angle, framing and head scale; do not copy her face, hair, expression details or clothes.")
    assert 'approved model-sheet' in b and 'in this same view' in b
    vs = views('him', smile)
    if c == 'max': vs['back'] += " Short black hair with a tidy nape, spiky on top; striped shirt collar."; vs['high_front'] += " The spiky crown and fringe seen from above."
    else:
        vs['back'] += " The back of the beige newsboy cap with dark curls showing below it down to the nape; charcoal T-shirt."
        vs['high_front'] += " The top of the beige newsboy cap with its panels, button and short brim seen from above, curls showing round it."
        vs['front_nocap'] = "straight front view, neutral expression, WITHOUT his cap (this one view only, for the hair modeller): a full head of loose dark curls, slightly flattened where the cap sits, curls falling over the forehead as in the other references."
    for k, v in vs.items(): (W / f'{c}/head_{k}.txt').write_text(b + 'VIEW: ' + v + '\n' + frame)
print('ok')
