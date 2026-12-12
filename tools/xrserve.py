#!/usr/bin/env python3
"""🥽 xr-view (опит 29.11) — играта по HTTPS за Quest 3 (WebXR иска защитена връзка).
./tools/xrserve.py [запис.json] → https://192.168.1.235:8813/?xr=1&pc=1  (първия път: &xrsave=1 — записът влиза в слот 1)
На очилата: „Advanced → Proceed“ за самоподписания сертификат. Кадрите от очилата → _source/xr/xr-log.jsonl"""
import http.server, ssl, os, sys, json, functools, time

PORT = 8813
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SAVE = sys.argv[1] if len(sys.argv) > 1 else os.path.expanduser('~/Downloads/imperia-zapis-nyc-profil.json')
PLOVDIV = os.path.join(ROOT, '_source', 'downloads', 'saves', 'stroitelna-imperia-plovdiv-den7408.json')
LOG = os.path.join(ROOT, '_source', 'xr', 'xr-log.jsonl')


class H(http.server.SimpleHTTPRequestHandler):
    extensions_map = {**http.server.SimpleHTTPRequestHandler.extensions_map, '.js': 'text/javascript', '.mjs': 'text/javascript', '.glb': 'model/gltf-binary', '.wasm': 'application/wasm'}

    def end_headers(self):
        self.send_header('Cache-Control', 'no-store' if self.path.split('?')[0].endswith(('.html', '.js', '/')) else 'max-age=3600')
        super().end_headers()

    def log_message(self, *a):
        pass

    def do_GET(self):
        if self.path.startswith('/__xr/save.json'):
            f = PLOVDIV if 'f=plovdiv' in self.path else SAVE
            b = open(f, 'rb').read(); self.send_response(200); self.send_header('Content-Type', 'application/json'); self.send_header('Content-Length', str(len(b))); self.end_headers(); self.wfile.write(b); return
        super().do_GET()

    def do_POST(self):
        if self.path.startswith('/__xr/log'):
            n = int(self.headers.get('Content-Length') or 0); b = self.rfile.read(n).decode('utf-8', 'replace')
            with open(LOG, 'a', encoding='utf-8') as f: f.write(b.strip() + '\n')
            print(time.strftime('%H:%M:%S'), b[:300], flush=True)
            self.send_response(204); self.end_headers(); return
        self.send_response(404); self.end_headers()


http.server.ThreadingHTTPServer.request_queue_size = 256   # играта тегли стотици файла наведнъж — с 5 очилата губят връзки
httpd = http.server.ThreadingHTTPServer(('0.0.0.0', PORT), functools.partial(H, directory=ROOT))
ctx = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
ctx.load_cert_chain(os.path.join(ROOT, 'tools', 'xr', 'cert.pem'), os.path.join(ROOT, 'tools', 'xr', 'key.pem'))
httpd.socket = ctx.wrap_socket(httpd.socket, server_side=True)
print(f'https://192.168.1.235:{PORT}/?xr=1&pc=1&xrsave=plovdiv  (или xrsave=ny → {SAVE})', flush=True)
httpd.serve_forever()
