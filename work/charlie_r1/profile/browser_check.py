from pathlib import Path
from http.server import ThreadingHTTPServer,SimpleHTTPRequestHandler
import sys
root=Path(__file__).resolve().parents[1]
tag=sys.argv[1]
class H(SimpleHTTPRequestHandler):
    def translate_path(self,url):
        path=url.split('?')[0]
        if path.endswith('viewer.html'):return str(root.parents[1]/'docs/pages/jade_char_local/viewer.html')
        if path.endswith('charlie_r1.glb'):return str(root/f'build/{tag}.glb')
        if path.endswith('model-viewer.js'):return str(root/'profile/model-viewer.test.js')
        return str(root/'profile'/path.lstrip('/'))
    def do_GET(self):
        if self.path.startswith('/viewer.html'):
            content=Path(self.translate_path(self.path)).read_text().replace('https://ajax.googleapis.com/ajax/libs/model-viewer/4.0.0/model-viewer.min.js','/model-viewer.js').encode()
            self.send_response(200);self.send_header('Content-Type','text/html');self.end_headers();self.wfile.write(content);return
        super().do_GET()
ThreadingHTTPServer(('127.0.0.1',18963),H).serve_forever()
