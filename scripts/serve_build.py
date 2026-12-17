"""Serve the real static build on loopback with GitHub Pages-style 404 recovery.

Astro permits only one managed preview per checkout. This independent QA server
never stops/replaces the user's existing preview and needs no extra dependency.
"""
import argparse
from functools import partial
from http.server import SimpleHTTPRequestHandler,ThreadingHTTPServer
from pathlib import Path
class BuiltSiteHandler(SimpleHTTPRequestHandler):
    def send_error(self,code,message=None,explain=None):
        error_page=Path(self.directory)/'404.html'
        if code==404 and error_page.is_file():
            body=error_page.read_bytes();self.send_response(404);self.send_header('Content-Type','text/html; charset=utf-8');self.send_header('Content-Length',str(len(body)));self.end_headers()
            if self.command!='HEAD':self.wfile.write(body)
        else:super().send_error(code,message,explain)
if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--port',type=int,required=True);parser.add_argument('--directory',default=str(Path(__file__).resolve().parents[1]/'dist'));args=parser.parse_args()
    root=Path(args.directory).resolve()
    if not (root/'index.html').is_file() or not (root/'404.html').is_file():parser.error('A real completed build with index.html and 404.html is required')
    with ThreadingHTTPServer(('127.0.0.1',args.port),partial(BuiltSiteHandler,directory=str(root))) as server:
        print(f'Serving verified static build {root} on http://127.0.0.1:{server.server_port}',flush=True)
        try:server.serve_forever()
        except KeyboardInterrupt:pass
