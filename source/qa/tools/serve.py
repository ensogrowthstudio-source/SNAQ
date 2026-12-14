#!/usr/bin/env python3
"""Server static cu gzip (ca orice hosting real) pentru build/dist. usage: serve.py [port] [dir]"""
import gzip, http.server, mimetypes, os, sys, socketserver
PORT = int(sys.argv[1]) if len(sys.argv) > 1 else 8765
DIR = sys.argv[2] if len(sys.argv) > 2 else "/home/claude/snaq_v5/build/dist"
mimetypes.add_type("image/avif", ".avif"); mimetypes.add_type("image/webp", ".webp"); mimetypes.add_type("video/mp4", ".mp4")
GZ = (".html", ".js", ".css", ".json", ".svg")
class H(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *a, **k): super().__init__(*a, directory=DIR, **k)
    def log_message(self, *a): pass
    def send_head(self):
        path = self.translate_path(self.path.split("?")[0])
        if os.path.isdir(path): path = os.path.join(path, "index.html")
        if path.endswith(GZ) and os.path.isfile(path) and "gzip" in self.headers.get("Accept-Encoding", ""):
            data = gzip.compress(open(path, "rb").read(), 6)
            self.send_response(200)
            self.send_header("Content-Type", mimetypes.guess_type(path)[0] or "text/html")
            self.send_header("Content-Encoding", "gzip"); self.send_header("Content-Length", str(len(data)))
            self.send_header("Cache-Control", "public, max-age=31536000"); self.end_headers()
            import io; return io.BytesIO(data)
        rng = self.headers.get("Range")
        if rng and os.path.isfile(path) and rng.startswith("bytes="):
            size = os.path.getsize(path); a, _, b = rng[6:].partition("-")
            start = int(a) if a else 0; end = int(b) if b else size - 1; end = min(end, size - 1)
            self.send_response(206); self.send_header("Content-Type", mimetypes.guess_type(path)[0] or "application/octet-stream")
            self.send_header("Content-Range", f"bytes {start}-{end}/{size}"); self.send_header("Content-Length", str(end - start + 1))
            self.send_header("Accept-Ranges", "bytes"); self.end_headers()
            import io; fh = open(path, "rb"); fh.seek(start); return io.BytesIO(fh.read(end - start + 1))
        f = super().send_head()
        return f
    def end_headers(self):
        if not any(h.startswith(b"Cache-Control") for h in getattr(self, "_headers_buffer", [])): self.send_header("Cache-Control", "public, max-age=31536000")
        super().end_headers()
class S(socketserver.ThreadingMixIn, http.server.HTTPServer): daemon_threads = True; allow_reuse_address = True
S(("127.0.0.1", PORT), H).serve_forever()
