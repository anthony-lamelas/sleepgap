"""Local preview: serves the static site and /api/chat on http://localhost:8000.
Run from the project root:  .venv/bin/python site/dev_server.py
Chat needs ANTHROPIC_API_KEY in your environment; without it /api/chat returns a friendly 503."""
import json
import os
import sys
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "api"))
import chat  # noqa: E402


class Handler(SimpleHTTPRequestHandler):
    def do_POST(self):
        if self.path.split("?")[0] != "/api/chat":
            return self.send_error(404)
        try:
            n = int(self.headers.get("Content-Length") or 0)
            body = json.loads(self.rfile.read(n) or b"{}")
            status, payload = chat.handle_chat(body)
        except json.JSONDecodeError:
            status, payload = 400, {"error": "Invalid JSON."}
        data = json.dumps(payload, ensure_ascii=False).encode()
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def end_headers(self):
        self.send_header("Cache-Control", "no-store")
        super().end_headers()


if __name__ == "__main__":
    port = int(os.environ.get("PORT", "8000"))
    print(f"http://localhost:{port}  (chat key {'set' if os.environ.get('ANTHROPIC_API_KEY') else 'NOT set'})")
    ThreadingHTTPServer(("127.0.0.1", port), partial(Handler, directory=HERE)).serve_forever()
