import json
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlparse

from .agent import analyze_snapshot
from .collector import collect_safe_snapshot
from .models import RollingState


ROOT = Path(__file__).resolve().parents[2]
DASHBOARD = ROOT / "dashboard"
STATE = RollingState()


class LocalPulseHandler(BaseHTTPRequestHandler):
    def do_GET(self) -> None:
        route = urlparse(self.path).path
        if route == "/api/snapshot":
            self._send_json(analyze_snapshot(collect_safe_snapshot(), STATE))
            return
        if route == "/api/privacy":
            self._send_json(
                {
                    "message": "LocalPulse Agent collects only safe aggregate machine metrics.",
                    "blocked_collection": [
                        "file names",
                        "process names",
                        "environment variables",
                        "browser history",
                        "command history",
                        "network payloads",
                        "secrets",
                    ],
                }
            )
            return
        self._send_static(route)

    def log_message(self, format: str, *args) -> None:
        return

    def _send_json(self, payload: dict) -> None:
        body = json.dumps(payload, indent=2).encode("utf-8")
        self.send_response(200)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Cache-Control", "no-store")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def _send_static(self, route: str) -> None:
        file_path = DASHBOARD / ("index.html" if route in {"/", ""} else route.lstrip("/"))
        if not file_path.resolve().is_relative_to(DASHBOARD.resolve()) or not file_path.exists():
            self.send_error(404)
            return
        content_type = "text/html; charset=utf-8" if file_path.suffix == ".html" else "text/css; charset=utf-8"
        if file_path.suffix == ".js":
            content_type = "application/javascript; charset=utf-8"
        body = file_path.read_bytes()
        self.send_response(200)
        self.send_header("Content-Type", content_type)
        self.send_header("Cache-Control", "no-store")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)


def main() -> None:
    server = ThreadingHTTPServer(("127.0.0.1", 8765), LocalPulseHandler)
    print("LocalPulse Agent running at http://127.0.0.1:8765")
    server.serve_forever()


if __name__ == "__main__":
    main()
