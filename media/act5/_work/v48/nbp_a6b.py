import sys, concurrent.futures as cf_
sys.path.insert(0, "tools/gen"); import cf
W = "media/act5/_work/v48/"
KEEP = (" Change NOTHING else: every existing line, the paper colour and texture, the framing and the size stay exactly as they are. "
        "No text, no signature, no border.")
JOBS = [
 ("c_p01_desk", "3:2", "This is a graphite pencil sketch on cream sketchbook paper. Remove the little pencil lying on the front left of the desk top and in its place draw "
  "ONE clearly readable rubber eraser: a chunky rectangular grey eraser block, about as long as the coffee mug is tall, lying flat on the desk top at the front left, "
  "a clean confident outline, its top face lighter and its front and side faces shaded with hatching, one corner rubbed round from use. Same graphite style and "
  "line weight as the desk." + KEEP),
 ("c_spr_desk", "3:2", "This is a graphite pencil sketch on white sketchbook paper. Remove the little pencil lying on the left part of the desk top and in its place draw "
  "ONE clearly readable rubber eraser: a chunky rectangular grey eraser block, about as long as the coffee mug is tall, lying flat on the desk top left of the mug, "
  "a clean confident outline, its top face lighter and its front and side faces shaded with hatching, one corner rubbed round from use. Same graphite style and "
  "line weight as the desk." + KEEP),
 ("c_p11_desk", "3:2", "This is a colored-pencil drawing on cream paper. Add ONE clearly readable PINK rubber eraser: the classic chunky pink eraser block with rounded "
  "edges, about as long as the coffee mug is tall, lying flat on a visible free part of the wooden desk top in front of the laptop, near the mug, with a clean outline "
  "and soft shading, in exactly the same colored-pencil style as the drawing. Do not touch the people, their clothes, faces, hands or guitars." + KEEP),
]
def run(j):
    name, ar, prompt = j
    return cf.generate("google/nano-banana-pro", {"prompt": prompt, "image_input": ["file:" + W + name + ".png"], "aspect_ratio": ar,
                       "image_size": "2K", "output_format": "png"}, W + name + "_nbp2.png", tag="v48_open_" + name + "_big")
with cf_.ThreadPoolExecutor(3) as ex:
    for j, r in zip(JOBS, ex.map(run, JOBS)): print(j[0], r)
