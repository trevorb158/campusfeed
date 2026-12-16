"""Local inference endpoint. Start with python3 ml-service/server.py."""
import json
import os
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from audience import load_model, suggest
from routing import route

MODEL = load_model(os.environ["ML_MODEL_PATH"]) if os.environ.get("ML_MODEL_PATH") else load_model()


class Handler(BaseHTTPRequestHandler):
    def reply(self, status, data):
        body = json.dumps(data).encode()
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        self.reply(200 if self.path == "/health" else 404,
                   {"status": "ready", "modelVersion": MODEL.get("version")} if self.path == "/health" else {"error": "Not found"})

    def do_POST(self):
        if self.path not in ("/predict", "/route"):
            return self.reply(404, {"error": "Not found"})
        try:
            size = int(self.headers.get("Content-Length", "0"))
            if not 0 < size <= 50000:
                return self.reply(400, {"error": "Invalid request size"})
            data = json.loads(self.rfile.read(size))
            title, body = data.get("title"), data.get("body")
            if not isinstance(title, str) or not isinstance(body, str) or not title.strip() or not body.strip():
                return self.reply(400, {"error": "Title and body are required"})
            if len(title) > 180 or len(body) > 10000:
                return self.reply(400, {"error": "Notice exceeds length limit"})
            self.reply(200, route(MODEL, title, body) if self.path == "/route"
                       else suggest(MODEL, title, body, genders=False))
        except (ValueError, AttributeError, UnicodeError):
            self.reply(400, {"error": "Invalid JSON"})

    def log_message(self, format, *args):
        # Do not log notice text.
        super().log_message(format, *args)


if __name__ == "__main__":
    address = os.environ.get("ML_HOST", "127.0.0.1")
    port = int(os.environ.get("ML_PORT", "8090"))
    with ThreadingHTTPServer((address, port), Handler) as server:
        print(f"CampusFeed neural service listening on http://{address}:{server.server_port}", flush=True)
        server.serve_forever()
