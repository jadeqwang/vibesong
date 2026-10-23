"""v4.8 (unit v48_acting): bridge card (act4.paper_jade_sing, 125.769 -> 128.180, 72 frames) from a new portrait Seedance take, in the
installed card's geometry (js47_shift.py: portrait scaled to 496x880 at 712,100 on fallback_card_480p_portrait_adv0.10_v11_up_bg.png), 30 fps.
    python3 tools/cutscenes/pb_brslot48.py TAKE.mp4 S0 LAG OUT.mp4      clip t = song t - S0 + LAG  (timing variant +K: LAG - K/30)"""
import sys, subprocess
FF = "/home/jade/Documents/vibesong/.venv/lib/python3.12/site-packages/imageio_ffmpeg/binaries/ffmpeg-linux-x86_64-v7.0.2"
D = "/home/jade/Documents/vibesong/media/cutscenes/jade_sing_bridge_1/"
take, s0, lag, out = sys.argv[1], float(sys.argv[2]), float(sys.argv[3]), sys.argv[4]
T0, N = 125.769, 72
ct0 = T0 - s0 + lag
# ct0 < 0 (picture shifted later than the take's first frame, e.g. +K timing variants): hold the first frame for -ct0 s (tpad clone)
pre = f"tpad=start_duration={-ct0:.4f}:start_mode=clone,setpts=PTS-STARTPTS," if ct0 < 0 else f"setpts=PTS-{ct0:.4f}/TB,"
fc = (f"[1:v]{pre}fps=30:start_time=0,scale=496:880:flags=lanczos,setsar=1[c];"
      f"[0:v][c]overlay=712:100:shortest=1,fps=30,format=yuv420p[v]")
subprocess.run([FF, "-v", "error", "-y", "-loop", "1", "-framerate", "30", "-i", D + "fallback_card_480p_portrait_adv0.10_v11_up_bg.png", "-i", take,
                "-filter_complex", fc, "-map", "[v]", "-frames:v", str(N), "-r", "30", "-c:v", "libx264", "-crf", "16", "-preset", "slow",
                "-movflags", "+faststart", "-an", out], check=True)
print(out, N, "frames, take from", round(ct0, 4), "s")
