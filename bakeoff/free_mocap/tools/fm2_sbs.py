# free_mocap round 2: 540p side-by-side (now | new) from two Godot frame indexes, with the song, then a half-speed replay (song slowed).
#   fm2_sbs.py <now dir> <new dir> <first idx> <last idx> <t of first idx> <out.mp4> <now label> <new label>
import subprocess, sys, os, tempfile
A, B, i0, i1, t0, out, la, lb = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4]), float(sys.argv[5]), sys.argv[6], sys.argv[7], sys.argv[8]
SONG = '/home/jade/Documents/vibesong/inputs/The Vibe Coding song (一笔一画).mp3'; n = i1 - i0 + 1; dur = n / 30
FONT = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
def lab(s): s = s.replace(':', r'\:'); return f"drawtext=fontfile={FONT}:text='{s}':x=14:y=12:fontsize=24:fontcolor=white:box=1:boxcolor=black@0.55:boxborderw=6"
fc = (f"[0:v]trim=end_frame={n},setpts=PTS-STARTPTS,scale=960:540,{lab(la)}[a];[1:v]trim=end_frame={n},setpts=PTS-STARTPTS,scale=960:540,{lab(lb)}[b];[a][b]hstack,format=yuv420p,split[v1][v2];"
      f"[v2]setpts=2*PTS,drawtext=fontfile={FONT}:text='0.5x':x=w-80:y=12:fontsize=24:fontcolor=yellow:box=1:boxcolor=black@0.55[v2s];"
      f"[2:a]asplit[x1][x2];[x2]atempo=0.5[x2s];[v1][x1][v2s][x2s]concat=n=2:v=1:a=1[v][au]")
c = ['ffmpeg', '-loglevel', 'error', '-y', '-framerate', '30', '-start_number', str(i0), '-i', f'{A}/f%04d.png', '-framerate', '30', '-start_number', str(i0),
     '-i', f'{B}/f%04d.png', '-ss', f'{t0:.4f}', '-t', f'{dur:.4f}', '-i', SONG, '-filter_complex', fc, '-map', '[v]', '-map', '[au]',
     '-c:v', 'libx264', '-crf', '20', '-preset', 'medium', '-c:a', 'aac', '-b:a', '160k', '-movflags', '+faststart', out]
subprocess.run(c, check=True); print(out, n, 'frames', round(dur, 2), 's (+ 0.5x replay)')
