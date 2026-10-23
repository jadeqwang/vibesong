"""v4.8 (unit v48_acting, docs/v48_brief.md Part B): roll the card 03 method (Jade picked A1) out to cards 04, 05, bridge, 06.
Method = pb_specs48.py round 2: a PIN line that animates the first frame exactly as drawn (never name a shot size: "Close-up of..."
made Seedance recompose the still), then a short intention-based direction from Jade's subtext (situation, who she sings to, one shift,
hands unscripted), one lip-sync sentence and a short canon guard. No per-word gesture timing, no per-phoneme lip instructions.
    python3 tools/cutscenes/pb_specs48b.py CARD TAKE      CARD 04|05|br|06
Spec shape = pb_specs47.build(). clip t = song t - S0 + lag."""
import json, sys, os
ROOT = "/home/jade/Documents/vibesong"; W = "media/cutscenes/_work/"
STYLE = ("A colored-pencil drawing on cream paper comes to life, hand-drawn in every frame: "
         "same pencil lines, paper and hatching as the first frame, never a photo or 3D. ")
SING = "She sings the words of the reference audio with precise lip sync. "
BUN = ("Same face as the first frame. Her hair stays up in the bun with the two yellow pencils crossing through it in an X, "
       "eraser caps pointing up, one blue and one pink. Headphones stay round her neck. ")
DOWN = ("Same face as the first frame. Her long black hair stays loose. She holds ONE yellow pencil in one hand the whole time; "
        "it never disappears. Headphones stay round her neck. ")
END = "One continuous shot, no cuts. No captions, no text, no new objects."
CARDS = {
    "04": dict(s0=48.00, ff="v47/c04/ff04_cur.jpg", ref="v47/c04/voc04_48.00_5s.mp3", sing=SING, canon=BUN + "Her hands stay empty. ",
        pin=("Animate the first frame exactly as drawn: same framing and composition, the young woman in front of the faint blueprint "
             "grid and sketched cubes, which stay in place. The camera drifts slowly in toward her. "),
        act=("She has just realised that she and her friends could hack the rules of their own world, and she's pretty sure of it. "
             "She sings it to the camera like a dare between friends: one eyebrow lifts and a sly half-smile spreads, as if to say "
             "'...right?' Small and confident, mostly in the eyes. ")),
    "05": dict(s0=106.85, ff="passB/c05/ff_v2.jpg", ref="v44/c05/voc05_106.85_5s.mp3",
        sing="Jade sings the words of the reference audio into the microphone with precise lip sync; Charlie and Ricky don't sing. ",
        canon=(BUN + "Charlie keeps his flat cap on; Charlie and Ricky keep their hands on their guitars and look like themselves. "),
        pin=("Animate the first frame exactly as drawn: same framing and composition, Jade at the microphone in the centre spotlight, "
             "Charlie with his acoustic guitar in the left spotlight, Ricky with his electric guitar in the right spotlight, on the "
             "wooden stage. The camera holds, drifting in very slightly. "),
        act=("The spotlights have just come up, and the three friends realise the crowd out in the dark is cheering for them. Jade "
             "sings, surprised and overjoyed, a disbelieving laugh in her eyes. Charlie and Ricky keep playing and trade a look of "
             "'is this really happening?', then grin. Then all three look out to the crowd, chins up, riding the music. ")),
    # bridge: first frame = frame 0 of the v11-brow 1.5x upscale (media/gen/pB_bridge_upscale_t1_7d8eb60840.mp4 = take time 0.125 s;
    # source take cut_jsing_centre_t2 audio = song 125.56 -> S0 = 125.685). Portrait, like the source take (aspect param as the source spec).
    "br": dict(s0=125.685, ff="v48/cbr/ffbr_v11up0.jpg", ref="v48/cbr/vocbr_125.685_5s.mp3", sing=SING,
        canon=BUN + "She holds the drawing steady in both hands; it stays the same colored-pencil dusk landscape the whole time. ",
        pin=("Animate the first frame exactly as drawn: same framing and composition, the young woman holding the drawing of a dusk "
             "landscape in both hands at the bottom of the picture, the purple dusk sky behind her. The camera drifts slowly in toward her. "),
        act=("She sings softly, almost to herself, to the drawing she holds: intimate and a little mischievous. Near the end she looks "
             "up at the camera from under her lashes with a knowing smile, as if the two of you share a secret about what this drawing "
             "really is. Very small movements. ")),
    "06": dict(s0=142.90, ff="v47/c06/ff06_cur.jpg", ref="v47/c06/voc06_142.90_5s.mp3", sing=SING,
        canon=DOWN + "The eraser creature's mouth stays closed. ",
        pin=("Animate the first frame exactly as drawn: same framing and composition, the young woman on the left and the big grey "
             "eraser creature on the right against the dusk sky. The camera drifts slowly sideways toward the two of them. "),
        act=("She sings gently to the eraser creature, like to a friend who's been having a hard time: she isn't afraid of him, she's "
             "sorry he has been lonely. She slowly lowers her pencil and keeps holding it, lowered, in the same hand. He can't meet "
             "her eyes at first, then slowly looks back at her. Small, warm and unhurried. ")),
}
# (round 2, coordinator 2026-10-21 after Jade's picks: 05 + 06 stay on the v4.7 takes; these are alternates)
# 05h: Jade "the original v4.7 direction beat the 'surprise' takes; on a stage, performing IS natural" -> hype the crowd, energy not surprise.
CARDS["05h"] = dict(CARDS["05"], act=(
    "The band is playing a show and hyping up the crowd. Jade sings out to the crowd with her chin up and gets them going: an arm "
    "up, then the microphone tilted out toward them, inviting them to sing along. Charlie and Ricky step forward into the light and "
    "rock out, heads bobbing hard on the beat, Ricky swinging his guitar neck up, big grins. Pure stage energy. "))
# 06: Jade "the current take still beats the new ones ... it needs to feel like love, forgiveness, understanding". The Eraser = her inner critic.
_06 = ("She sings to the eraser creature, never to the camera. He is her own inner critic, the voice that kept her projects in a drawer, "
       "and she is making peace with him: 'I know you were only trying to protect me. It's okay.' Her pencil stays lowered in the same "
       "hand the whole time, never pointed or raised at him. ")
CARDS["06A"] = dict(CARDS["06"], act=_06 + ("She looks at him with tenderness and a soft, forgiving smile and leans in a little closer. "
                                            "Near the end he closes his eyes, relieved. "))
CARDS["06B"] = dict(CARDS["06"], act=_06 + ("Tender and understanding, she rests her free hand gently on his side, like comforting an old "
                                            "friend who's had a hard time; he leans into her touch and his face softens. "))

def build(card, take):
    c = CARDS[card]; tag = f"v48_{card}_sd25_t{take}"
    p = STYLE + c["pin"] + c["act"] + c["sing"] + c["canon"] + END
    inp = {"prompt": p, "image": "file:" + W + c["ff"], "reference_audios": ["file:" + W + c["ref"]],
           "duration": 5, "resolution": "480p", "aspect_ratio": "16:9", "generate_audio": False, "use_virtual_avatar": True}
    spec = {"model": "bytedance/seedance-2.5", "tag": tag, "notes": f"v4.8 card {card} acting (subtext-based, composition pin); S0={c['s0']} (clip t = song t - S0 + lag)", "input": inp}
    out = os.path.join(ROOT, "media/gen/specs", tag + ".json"); json.dump(spec, open(out, "w"), indent=1, ensure_ascii=False)
    print(out, len(p.split()), "words", len(p), "chars"); return out

if __name__ == "__main__":
    build(*sys.argv[1:3])
