"""fetch.py <object_id> <out_dir>: download + unzip a PixelLab object's ZIP into its own dir; print animation dirs."""
import sys, os, io, zipfile, urllib.request
oid, out = sys.argv[1], sys.argv[2]
d = urllib.request.urlopen(urllib.request.Request(f'https://api.pixellab.ai/mcp/objects/{oid}/download', headers={'User-Agent': 'curl/8'})).read()
os.makedirs(out, exist_ok=True)
z = zipfile.ZipFile(io.BytesIO(d))
for n in z.namelist():
    if n.endswith('/') or '..' in n or n.startswith('/'): continue
    p = os.path.join(out, n); os.makedirs(os.path.dirname(p), exist_ok=True); open(p, 'wb').write(z.read(n))
for r, ds, fs in os.walk(out):
    if fs: print(r, len(fs))
