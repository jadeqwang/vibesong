"""v4.8 dance inserts (unit v48_dance, Jade 10-22 on the 3D dance demo: "the spin part at the end was good, the earlier moves are a
little generic / uninspired. would probably look better in the anime art style and base it on how kpop and other popular music videos
do real dance moves"). Full-body paper-style trio, Seedance 2.5 480p 5 s, first frame = nbp full-body still, reference audio = the song
window (S1: full mix, the only vocal is the shouted "hey hey hey"; S2: instrumental stems). Prompt shape as pb_specs48b (composition pin,
never a shot size), with concrete pop/K-pop vocabulary per beat instead of acting subtext.
    python3 tools/cutscenes/pb_specs48_dance.py SLOT CHOREO TAKE      SLOT s1|s2, CHOREO a|b
"""
import json, sys, os
ROOT = "/home/jade/Documents/vibesong"; W = "media/cutscenes/_work/v48/dance/"
STYLE = ("A colored-pencil drawing on cream paper comes to life, hand-drawn in every frame: "
         "same pencil lines, paper and hatching as the first frame, never a photo or 3D. ")
PIN = ("Animate the first frame exactly as drawn: same framing and composition, all three full body from head to shoes, the young woman "
       "in the centre, the curly-haired guitarist on the left and the striped-shirt guitarist on the right, same place and light. ")
CANON = ("Same faces as the first frame. Her hair stays up in the bun with the two yellow pencils crossing through it in an X, eraser caps "
         "pointing up, one blue and one pink; her hands stay empty; headphones stay round her neck; the white jacket keeps its orange bands. "
         "The curly-haired guitarist keeps his flat cap on; both men keep playing their guitars, hands on the strings. ")
END = "One continuous shot, no cuts. No captions, no text, no new objects, nobody else appears."
MOVES = {
  "s1a": ("The band is jamming and she dances to the beat, sharp and joyful like a pop music video: a bouncy groove step with a shoulder "
          "bounce, then on each of the three shouted \"hey\"s she hits a sharp pose and holds it for a beat: a diagonal point up to the sky, "
          "a chest pop with both fists pulled in, then a quick full spin that lands in a strong pose with one arm up. She shouts \"hey\" with "
          "the voice. The two guitarists bob hard on the beat and grin at each other and at her. "),
  "s1b": ("The band is jamming and she dances like a K-pop performer, every move landing on the beat: a side shuffle with a shoulder "
          "bounce, then on the three shouted \"hey\"s three sharp arm lines, punching out left, then right, then straight up, each one "
          "snapped and held, her head snapping with them; she finishes with a quick turn and a grin to the viewer. She shouts \"hey\" "
          "with the voice. The two guitarists lean in toward her and rock out, nodding on the beat. "),
  "s2a": ("The band is at full power and she dances like a K-pop performer, every move hitting the drum beats: a chest pop and shoulder "
          "isolation on every beat, a sharp diagonal arm line with a head snap on the accent, then a fast spin that lands on the downbeat "
          "in a strong final pose, one arm straight up, the other hand on her hip, chin up, smiling. The two guitarists headbang and swing "
          "their guitar necks up together. "),
  "s2b": ("The band is at full power and she dances like a pop music video, sharp and joyful: a bouncy two-step with arm waves on the "
          "beat, a quick body roll, then she spins and lands on the downbeat in a strong pose, both arms flung up in a V, beaming. The two "
          "guitarists turn toward her and rock out, stamping on the beat. "),
}
SLOTS = {"s1": dict(s0=91.5, ff="ff1.png", ref="aud_s1_91.5_full.mp3", ins=(92.566, 94.233)),
         "s2": dict(s0=180.9, ff="ff2.png", ref="aud_s2_180.9_inst.mp3", ins=(181.913, 183.300))}

def build(slot, choreo, take):
    s = SLOTS[slot]; tag = f"v48_dance_{slot}{choreo}_t{take}"
    p = STYLE + PIN + MOVES[slot + choreo] + CANON + END
    inp = {"prompt": p, "image": "file:" + W + s["ff"], "reference_audios": ["file:" + W + s["ref"]],
           "duration": 5, "resolution": "480p", "aspect_ratio": "16:9", "generate_audio": False, "use_virtual_avatar": True}
    spec = {"model": "bytedance/seedance-2.5", "tag": tag, "notes": f"v4.8 dance insert {slot}{choreo}; S0={s['s0']} (clip t = song t - S0 + lag); insert {s['ins']}", "input": inp}
    out = os.path.join(ROOT, "media/gen/specs", tag + ".json"); json.dump(spec, open(out, "w"), indent=1, ensure_ascii=False)
    print(out, len(p.split())); return out

if __name__ == "__main__":
    build(*sys.argv[1:4])
