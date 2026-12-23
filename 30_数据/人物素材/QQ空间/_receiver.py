# -*- coding: utf-8 -*-
"""One-shot local collector endpoint.
Listens on 127.0.0.1:18765, accepts POST text/plain, writes body to a file, then serves
a permissive response so a page fetch() can complete. Exits after first successful write
unless --keep is given."""
import sys, os
from http.server import BaseHTTPRequestHandler, HTTPServer
import datetime

OUT = r"D:\RedNoteOps\30_数据\人物素材\QQ空间\_older_fetch.json"
PORT = 18765

class H(BaseHTTPRequestHandler):
    def _cors(self):
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Headers", "*")
        self.send_header("Access-Control-Allow-Methods", "POST, OPTIONS")

    def do_OPTIONS(self):
        self.send_response(204)
        self._cors()
        self.end_headers()

    def do_POST(self):
        n = int(self.headers.get("Content-Length") or 0)
        body = self.rfile.read(n)
        with open(OUT, "wb") as f:
            f.write(body)
        self.send_response(200)
        self._cors()
        self.send_header("Content-Type", "text/plain")
        self.end_headers()
        self.wfile.write(b"ok %d bytes" % len(body))
        print("wrote", OUT, len(body), "bytes at", datetime.datetime.now().isoformat(), flush=True)

    def log_message(self, *a):
        pass

if __name__ == "__main__":
    print("listening on", PORT, "->", OUT, flush=True)
    srv = HTTPServer(("127.0.0.1", PORT), H)
    srv.serve_forever()
    print("stopped", flush=True)
