"""v4.8 (unit v48_acting03, docs/v48_brief.md Part B): paper card 03 re-acted from Jade's subtext, not choreography.
Short intention-based prompts: situation + objective + one shift, hands unscripted, one lip-sync sentence, a short canon guard.
No per-word gesture timing, no per-phoneme lip instructions (the v4.7 prompts in pb_specs47.py read as charades).
    python3 tools/cutscenes/pb_specs48.py CARD DIRECTION TAKE      e.g. 03 A 1
Jade's subtext (03): "I'm letting you in on a secret: this whole damn song and video is vibecoded, can you believe it? ... what the actual heck."
Spec shape = pb_specs47.build(). clip t = song t - S0 + lag."""
import json, sys, os
ROOT = "/home/jade/Documents/vibesong"; W = "media/cutscenes/_work/v47/"
STYLE = ("A colored-pencil drawing on cream paper comes to life, hand-drawn in every frame: "
         "same pencil lines, paper and hatching as the first frame, never a photo or 3D. ")
SING = "She sings the words of the reference audio with precise lip sync. "
CANON = ("Same face as the first frame. Her hair stays up in the bun with the two yellow pencils crossing through it in an X, "
         "eraser caps pointing up, one blue and one pink; her hands stay empty. Headphones stay round her neck. ")
END = "One continuous shot, no cuts. No captions, no text, no new objects."
# r2: r1's "Close-up of the young woman from the first frame" made Seedance recompose the shot (chain gone, face off-model, 2/6 portrait).
# r2 pins the first frame's composition and names no shot size; the direction text is otherwise the same.
PIN = ("Animate the first frame exactly as drawn: same framing and composition, the young woman on the left and the drawn chain of "
       "everyday things on the right, which stays in place. The camera drifts slowly in toward her. ")
CARDS = {
    "03": dict(s0=19.60, ff="c03/ff03_cur.jpg", ref="c03/voc03_19.60_5s.mp3", dirs={
        "A": ("She sings straight to the camera as if to a close friend. She's letting "
              "you in on a secret she can hardly believe herself: conspiratorial and delighted, she leans in a little as if lowering her "
              "voice. Midway she glances quickly to the side, as if checking no one is listening, then back to you, and a disbelieving "
              "grin breaks through. Her hands stay relaxed and natural. "),
        "B": ("She sings, confiding a secret to a friend just off-camera on the "
              "left side of the picture, delighted and conspiratorial, as if she can hardly believe it herself. Near the end she turns "
              "to the camera with a disbelieving grin, letting you in on it too. Her hands stay relaxed and natural. "),
    }),
}

def build(card, d, take, rnd="r2"):
    c = CARDS[card]; tag = f"v48_{card}{d}_sd25_{rnd}t{take}"
    p = STYLE + PIN + c["dirs"][d] + SING + CANON + END
    inp = {"prompt": p, "image": "file:" + W + c["ff"], "reference_audios": ["file:" + W + c["ref"]],
           "duration": 5, "resolution": "480p", "aspect_ratio": "16:9", "generate_audio": False, "use_virtual_avatar": True}
    spec = {"model": "bytedance/seedance-2.5", "tag": tag, "notes": f"v4.8 card {card} acting direction {d} (subtext-based); S0={c['s0']} (clip t = song t - S0 + lag)", "input": inp}
    out = os.path.join(ROOT, "media/gen/specs", tag + ".json"); json.dump(spec, open(out, "w"), indent=1, ensure_ascii=False)
    print(out, len(p.split()), "words"); return out

if __name__ == "__main__":
    build(*sys.argv[1:5])
