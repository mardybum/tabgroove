# Static server with COOP/COEP (needed for SharedArrayBuffer / pthreads). Usage: python3 serve.py <dir> <port>
import sys, http.server, functools
class H(http.server.SimpleHTTPRequestHandler):
    def end_headers(self):
        self.send_header('Cross-Origin-Opener-Policy', 'same-origin')
        self.send_header('Cross-Origin-Embedder-Policy', 'require-corp')
        self.send_header('Cache-Control', 'no-store' if len(sys.argv) < 4 else 'public, max-age=3600')
        super().end_headers()
    def log_message(self, *a): pass
H.extensions_map['.wasm'] = 'application/wasm'
http.server.ThreadingHTTPServer(('127.0.0.1', int(sys.argv[2])), functools.partial(H, directory=sys.argv[1])).serve_forever()
