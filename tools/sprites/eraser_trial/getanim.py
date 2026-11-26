"""getanim.py <object_id> <anim_uuid> <n_frames> <out_dir>: fetch animation frames by URL -> frame_NNN.png"""
import sys, os, urllib.request
oid, au, n, out = sys.argv[1], sys.argv[2], int(sys.argv[3]), sys.argv[4]
os.makedirs(out, exist_ok=True)
B = 'https://backblaze.pixellab.ai/file/pixellab-characters/objects/106df086-dcf9-468b-a5b9-1f6057a34d38/'
for i in range(n):
    d = urllib.request.urlopen(urllib.request.Request(f'{B}{oid}/animations/{au}/unknown/{i}.png', headers={'User-Agent': 'curl/8'})).read()
    open(f'{out}/frame_{i:03d}.png', 'wb').write(d)
