"""Local inference endpoint. Start with python3 ml-service/server.py."""
import json
import os
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from model import predict, predict_loan

MODEL = json.loads(Path(__file__).with_name("model.json").read_text())
LOAN_MODEL = json.loads(Path(__file__).with_name("loan-model.json").read_text())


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
                   {"status": "ready"} if self.path == "/health" else {"error": "Not found"})

    def do_POST(self):
        if self.path != "/predict":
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
            text = title + ". " + body
            result = predict(MODEL, text)
            result["loanStatus"] = predict_loan(LOAN_MODEL, text)
            self.reply(200, result)
        except (ValueError, AttributeError, UnicodeError):
            self.reply(400, {"error": "Invalid JSON"})

    def log_message(self, format, *args):
        # Do not log notice text.
        super().log_message(format, *args)


if __name__ == "__main__":
    address = os.environ.get("ML_HOST", "127.0.0.1")
    port = int(os.environ.get("ML_PORT", "8090"))
    print(f"CampusFeed neural service listening on http://{address}:{port}", flush=True)
    ThreadingHTTPServer((address, port), Handler).serve_forever()
