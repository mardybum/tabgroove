# Static server like a host would be set up: COOP/COEP, precompressed .br files with Content-Encoding,
# long cache for the big assets. Usage: python3 serve_br.py <dir> <port>
import sys, os, http.server, functools
TYPES = {'.wasm': 'application/wasm', '.js': 'text/javascript', '.data': 'application/octet-stream', '.html': 'text/html'}
class H(http.server.SimpleHTTPRequestHandler):
    def send_head(self):
        path = self.translate_path(self.path.split('?', 1)[0])
        if 'br' in self.headers.get('Accept-Encoding', '') and os.path.isfile(path + '.br'):
            ext = os.path.splitext(path)[1]; f = open(path + '.br', 'rb'); size = os.fstat(f.fileno()).st_size
            self.send_response(200)
            self.send_header('Content-Type', TYPES.get(ext, 'application/octet-stream'))
            self.send_header('Content-Encoding', 'br'); self.send_header('Content-Length', str(size))
            self.send_header('Cache-Control', 'public, max-age=86400')
            self.end_headers(); return f
        return super().send_head()
    def end_headers(self):
        self.send_header('Cross-Origin-Opener-Policy', 'same-origin')
        self.send_header('Cross-Origin-Embedder-Policy', 'require-corp')
        super().end_headers()
    def log_message(self, *a): pass
H.extensions_map['.wasm'] = 'application/wasm'
http.server.ThreadingHTTPServer(('127.0.0.1', int(sys.argv[2])), functools.partial(H, directory=sys.argv[1])).serve_forever()
