import sys, concurrent.futures as cf_
sys.path.insert(0, "tools/gen"); import cf
W = "media/act5/_work/v48/"
KEEP = (" Change NOTHING else: every existing line, the paper colour and texture, the framing and the size stay exactly as they are. "
        "No text, no signature, no border.")
JOBS = [
 ("c_p01_desk", "3:2", "This is a graphite pencil sketch on cream sketchbook paper. Add ONE small rectangular rubber eraser (a plain grey eraser block, "
  "about the size of the coffee mug's base, slightly worn at one corner) lying flat on the desk top, at the front left of the desk beside the little pencil, "
  "drawn in exactly the same graphite pencil style, line weight and light hatching as the rest of the sketch." + KEEP),
 ("c_p01_lyric", "16:9", "This is an empty area of a cream sketchbook page. Add ONE line of casual pencil handwriting in graphite, left-aligned near the upper left, "
  "reading exactly: the fixtures and the features functions   . The word 'features' is crossed out with one quick pencil line, as an abandoned draft, "
  "and 'functions' follows it. Small, loose, slightly slanted songwriter's handwriting, light grey graphite, like a lyric note jotted in 2011."
  " Change NOTHING else: the paper colour and texture, the framing and the size stay exactly as they are. No other text, no border."),
 ("c_spr_desk", "3:2", "This is a graphite pencil sketch on white sketchbook paper. Add ONE small rectangular rubber eraser (a plain grey eraser block, slightly "
  "worn at one corner) lying flat on the desk top, on the left part of the desk near the coffee mug, drawn in exactly the same graphite pencil style, line weight "
  "and light hatching as the rest of the sketch." + KEEP),
 ("c_p11_desk", "3:2", "This is a colored-pencil drawing on cream paper. Add ONE small rectangular PINK rubber eraser (the classic pink eraser block, soft rounded "
  "edges) lying flat on a visible free part of the wooden desk top, near the coffee mug, drawn in exactly the same colored-pencil style and hatching as the rest "
  "of the drawing. Do not touch the people, their clothes, faces, hands or guitars." + KEEP),
]
def run(j):
    name, ar, prompt = j
    return cf.generate("google/nano-banana-pro", {"prompt": prompt, "image_input": ["file:" + W + name + ".png"], "aspect_ratio": ar,
                       "image_size": "2K", "output_format": "png"}, W + name + "_nbp.png", tag="v48_open_" + name)
with cf_.ThreadPoolExecutor(4) as ex:
    for j, r in zip(JOBS, ex.map(lambda j: (lambda: run(j))(), JOBS)): print(j[0], r)
