import os, re, urllib.request, urllib.error
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

GKEY = os.environ["GEMINI_API_KEY"]
SECRET = os.environ["RELAY_SECRET"]
PORT = int(os.environ.get("PORT") or os.environ.get("SERVER_PORT") or 8000)

class H(BaseHTTPRequestHandler):
    def do_POST(self):
        model = self.path.strip("/")
        if self.headers.get("X-Secret") != SECRET or not re.fullmatch(r"[\w.\-]+", model):
            self.send_response(403); self.end_headers(); return
        body = self.rfile.read(int(self.headers.get("Content-Length", 0)))
        url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent"
        req = urllib.request.Request(url, data=body, headers={
            "x-goog-api-key": GKEY, "Content-Type": "application/json"})
        try:
            with urllib.request.urlopen(req, timeout=120) as r:
                code, data = r.status, r.read()
        except urllib.error.HTTPError as e:
            code, data = e.code, e.read()
        self.send_response(code)
        self.send_header("Content-Type", "application/json")
        self.end_headers()
        self.wfile.write(data)

    def log_message(self, *a):
        pass

print("Посредник запущен на порту", PORT, flush=True)
ThreadingHTTPServer(("0.0.0.0", PORT), H).serve_forever()
