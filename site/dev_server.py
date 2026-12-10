"""Local chat API (and a preview of the built site) on http://localhost:8000.
Normally started by `npm run dev` (in site/), which proxies /api here from Vite.
On its own it also serves the production build in site/dist (run `npm run build` first).
Chat needs ANTHROPIC_API_KEY in your environment or in the project .env; without it /api/chat returns a friendly 503."""
import json
import os
import sys
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "api"))

# Local only: pick up ANTHROPIC_API_KEY (etc.) from the project's .env (git-ignored).
_env = os.path.join(os.path.dirname(HERE), ".env")
if os.path.exists(_env):
    for line in open(_env, encoding="utf-8"):
        k, sep, v = line.strip().partition("=")
        v = v.strip().strip("'\"")
        if sep and v and not k.startswith("#"):   # skip blank values like "KEY="
            os.environ.setdefault(k.strip().removeprefix("export "), v)
import chat  # noqa: E402


class Handler(SimpleHTTPRequestHandler):
    def do_POST(self):
        if self.path.split("?")[0] != "/api/chat":
            return self.send_error(404)
        try:
            bad = chat.check_request(self.headers)
            if bad:
                status, payload = bad
            else:
                n = int(self.headers.get("Content-Length") or 0)
                if n < 0 or n > 64_000:
                    raise ValueError("bad length")
                body = json.loads(self.rfile.read(n) or b"{}")
                status, payload = chat.handle_chat(body, ip=self.client_address[0])
        except (ValueError, json.JSONDecodeError):
            status, payload = 400, {"error": "Invalid JSON."}
        data = json.dumps(payload, ensure_ascii=False).encode()
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def send_head(self):
        # Page routes like /findings have no file: serve the React app's index.html.
        path = self.translate_path(self.path)
        if not os.path.exists(path) and "." not in os.path.basename(self.path.split("?")[0]):
            self.path = "/index.html"
        return super().send_head()

    def end_headers(self):
        self.send_header("Cache-Control", "no-store")
        super().end_headers()


if __name__ == "__main__":
    port = int(os.environ.get("PORT", "8000"))
    print(f"http://localhost:{port}  (chat key {'set' if os.environ.get('ANTHROPIC_API_KEY') else 'NOT set'})", flush=True)
    ThreadingHTTPServer(("127.0.0.1", port), partial(Handler, directory=os.path.join(HERE, "dist"))).serve_forever()
