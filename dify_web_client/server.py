import json
import os
import urllib.error
import urllib.request
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path


BASE_DIR = Path(__file__).resolve().parent
PUBLIC_DIR = BASE_DIR / "public"
DIFY_API_URL = os.getenv("DIFY_API_URL", "https://api.dify.ai/v1/chat-messages")
DIFY_API_KEY = os.getenv("DIFY_API_KEY")
SAVE_NOTE_URL = os.getenv("SAVE_NOTE_URL", "http://127.0.0.1:8790/tools/save-note")


class Handler(SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=str(PUBLIC_DIR), **kwargs)

    def do_POST(self):
        if self.path == "/api/chat":
            self._handle_chat()
            return

        if self.path == "/api/save-note":
            self._handle_save_note()
            return

        self.send_error(404)

    def _handle_chat(self):
        if not DIFY_API_KEY:
            self._send_json(
                500,
                {"error": "Missing DIFY_API_KEY. Set it before starting server.py."},
            )
            return

        try:
            payload = self._read_json_body()
            query = str(payload.get("query", "")).strip()
        except (ValueError, json.JSONDecodeError):
            self._send_json(400, {"error": "Invalid JSON body."})
            return

        if not query:
            self._send_json(400, {"error": "query is required."})
            return

        dify_payload = {
            "inputs": {},
            "query": query,
            "response_mode": "blocking",
            "conversation_id": payload.get("conversation_id", ""),
            "user": payload.get("user", "local-web-user"),
        }

        req = urllib.request.Request(
            DIFY_API_URL,
            data=json.dumps(dify_payload).encode("utf-8"),
            headers={
                "Authorization": f"Bearer {DIFY_API_KEY}",
                "Content-Type": "application/json; charset=utf-8",
                "Accept": "application/json",
                "User-Agent": "Mozilla/5.0 DifyAgentLocalClient/1.0",
            },
            method="POST",
        )

        try:
            with urllib.request.urlopen(req, timeout=120) as resp:
                data = json.loads(resp.read().decode("utf-8"))
        except urllib.error.HTTPError as exc:
            message = exc.read().decode("utf-8", errors="replace")
            self._send_json(
                exc.code,
                {
                    "error": "Dify API request failed.",
                    "status": exc.code,
                    "details": message,
                },
            )
            return
        except urllib.error.URLError as exc:
            self._send_json(502, {"error": str(exc.reason)})
            return

        self._send_json(
            200,
            {
                "answer": data.get("answer", ""),
                "conversation_id": data.get("conversation_id", ""),
                "raw": data,
            },
        )

    def _handle_save_note(self):
        try:
            payload = self._read_json_body()
        except (ValueError, json.JSONDecodeError):
            self._send_json(400, {"error": "Invalid JSON body."})
            return

        req = urllib.request.Request(
            SAVE_NOTE_URL,
            data=json.dumps(payload, ensure_ascii=False).encode("utf-8"),
            headers={
                "Content-Type": "application/json; charset=utf-8",
                "Accept": "application/json",
            },
            method="POST",
        )

        try:
            with urllib.request.urlopen(req, timeout=30) as resp:
                data = json.loads(resp.read().decode("utf-8"))
        except urllib.error.HTTPError as exc:
            message = exc.read().decode("utf-8", errors="replace")
            try:
                data = json.loads(message)
            except json.JSONDecodeError:
                data = {"error": message}
            self._send_json(exc.code, data)
            return
        except urllib.error.URLError as exc:
            self._send_json(
                502,
                {
                    "error": "Save-note tool is unavailable.",
                    "details": str(exc.reason),
                },
            )
            return

        self._send_json(200, data)

    def _read_json_body(self):
        length = int(self.headers.get("Content-Length", "0"))
        raw_body = self.rfile.read(length)
        return json.loads(raw_body.decode("utf-8"))

    def _send_json(self, status, data):
        body = json.dumps(data, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)


def main():
    port = int(os.getenv("PORT", "8787"))
    server = ThreadingHTTPServer(("127.0.0.1", port), Handler)
    print(f"Listening on http://127.0.0.1:{port}")
    print(f"Save-note proxy target: {SAVE_NOTE_URL}")
    print("Press Ctrl+C to stop.")
    server.serve_forever()


if __name__ == "__main__":
    main()
