"""Routing and safe static file serving."""
import json
import mimetypes
import time
from pathlib import Path


class App:
    def __init__(self, root="public"):
        self.root = Path(root).resolve()
        self.routes = {}
        self.started = time.time()
        self.route("/api/health")(lambda request: {"status": "ok", "uptime": round(time.time() - self.started)})

    def route(self, path):
        def register(handler):
            self.routes[path] = handler
            return handler
        return register

    def handle(self, request):
        """Return (status, body, content type)."""
        if request.method not in ("GET", "HEAD"):
            return 405, b"method not allowed", "text/plain"
        if request.path in self.routes:
            return 200, json.dumps(self.routes[request.path](request)).encode(), "application/json"
        if "\x00" in request.path:
            return 400, b"bad path", "text/plain"
        target = (self.root / request.path.lstrip("/")).resolve()
        if target != self.root and self.root not in target.parents:
            return 403, b"forbidden", "text/plain"
        if target.is_dir():
            target = target / "index.html"
        if not target.is_file():
            return 404, b"not found", "text/plain"
        kind = mimetypes.guess_type(target.name)[0] or "application/octet-stream"
        return 200, target.read_bytes(), kind
