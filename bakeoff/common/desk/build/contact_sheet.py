"""Contact sheet of the final renders + turntable mp4. Run: .venv/bin/python -I contact_sheet.py"""
import os, subprocess
from PIL import Image, ImageDraw
OUT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "out"))
names = ["eraser_grimy_front", "eraser_grimy_q34", "eraser_grimy_side", "eraser_grimy_close",
         "eraser_clean_front", "eraser_clean_q34", "eraser_clean_side", "stage_close",
         "stage_wide", "books"]
tw, th = 640, 360
cols = 4
rows = (len(names) + cols - 1) // cols
sheet = Image.new("RGB", (tw * cols, th * rows), (250, 246, 236))
d = ImageDraw.Draw(sheet)
for i, n in enumerate(names):
    p = os.path.join(OUT, f"final_{n}.png")
    if not os.path.exists(p):
        continue
    x, y = (i % cols) * tw, (i // cols) * th
    sheet.paste(Image.open(p).convert("RGB").resize((tw, th), Image.LANCZOS), (x, y))
    d.text((x + 8, y + 6), n, fill=(20, 20, 20))
sheet.save(os.path.join(OUT, "desk_contact_sheet.jpg"), quality=90)
print("sheet", os.path.join(OUT, "desk_contact_sheet.jpg"))
tt = os.path.join(OUT, "tt")
if os.path.isdir(tt) and os.listdir(tt):
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", "24", "-i", os.path.join(tt, "f_%04d.png"),
                    "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "18", os.path.join(OUT, "eraser_turntable.mp4")], check=True)
    print("mp4", os.path.join(OUT, "eraser_turntable.mp4"))
