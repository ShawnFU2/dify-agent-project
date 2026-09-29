import json
import os
import re
from datetime import datetime
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path


NOTES_DIR = Path(os.getenv("NOTES_DIR", r"G:\AgentLab\notes")).resolve()
PORT = int(os.getenv("TOOL_PORT", "8790"))
ALLOWED_NAME_RE = re.compile(r"[^0-9A-Za-z_\-\u4e00-\u9fff]+")


class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path != "/health":
            self.send_error(404)
            return

        self._send_json(200, {"ok": True, "service": "save-note"})

    def do_POST(self):
        if self.path != "/tools/save-note":
            self.send_error(404)
            return

        try:
            payload = self._read_json_body()
        except (ValueError, json.JSONDecodeError):
            self._send_json(400, {"ok": False, "error": "Invalid JSON body."})
            return

        title = str(payload.get("title", "")).strip()
        content = str(payload.get("content", "")).strip()

        if not title:
            self._send_json(400, {"ok": False, "error": "title is required."})
            return

        if not content:
            self._send_json(400, {"ok": False, "error": "content is required."})
            return

        try:
            path = save_note(title, content)
        except ValueError as exc:
            self._send_json(400, {"ok": False, "error": str(exc)})
            return

        self._send_json(200, {"ok": True, "path": str(path)})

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


def save_note(title, content):
    NOTES_DIR.mkdir(parents=True, exist_ok=True)

    filename = ALLOWED_NAME_RE.sub("-", title).strip("-_")[:80]
    if not filename:
        raise ValueError("title must contain Chinese, letters, numbers, '-' or '_'.")

    path = (NOTES_DIR / f"{filename}.md").resolve()
    if path.exists():
        suffix = datetime.now().strftime("%Y%m%d-%H%M%S")
        path = (NOTES_DIR / f"{filename}-{suffix}.md").resolve()

    if NOTES_DIR not in path.parents and path != NOTES_DIR:
        raise ValueError("path must stay inside NOTES_DIR.")

    path.write_text(content + "\n", encoding="utf-8")
    return path


def main():
    server = ThreadingHTTPServer(("127.0.0.1", PORT), Handler)
    print(f"Save-note tool listening on http://127.0.0.1:{PORT}")
    print(f"Notes directory: {NOTES_DIR}")
    print("Press Ctrl+C to stop.")
    server.serve_forever()


if __name__ == "__main__":
    main()
