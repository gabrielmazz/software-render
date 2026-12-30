"""Local editor. Static allowlist and a single render queue."""

import json
import zlib
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from io import BytesIO
from pathlib import Path
from threading import Lock

from PIL import Image
from pydantic import ValidationError

from renderer.pipeline import Renderer
from renderer.scene import DEMOS, Object, Scene, demo

__all__ = ["server"]
WEB = Path(__file__).with_name("web")
FILES = {
    ".svg": "image/svg+xml",
    ".js": "text/javascript",
    ".css": "text/css",
    ".html": "text/html",
}
ASSETS = {"/" + p.name: p for p in WEB.iterdir() if p.suffix in FILES}
LIMIT = 6 * 1024 * 1024


def _error(error):
    if isinstance(error, ValidationError):
        item = error.errors(include_input=False)[0]
        return (
            ".".join(map(str, item["loc"]))
            + " "
            + item["msg"].removeprefix("Value error, ")
        )
    return str(error)


class Handler(BaseHTTPRequestHandler):
    def reply(self, content, mime="application/json", status=200):
        self.send_response(status)
        self.send_header("Content-Type", mime)
        self.send_header("Content-Length", str(len(content)))
        self.send_header("Cache-Control", "no-store")
        self.send_header(
            "Content-Security-Policy",
            "default-src 'self'; img-src 'self' blob:; style-src 'self' 'unsafe-inline'; frame-ancestors 'none'",
        )
        self.end_headers()
        self.wfile.write(content)

    def do_GET(self):
        if self.path == "/editor":
            height, width = self.server.renderer.depth.shape
            self.reply(
                json.dumps(
                    {
                        "demos": {
                            "empty": Scene(name="Cena vazia", studio=True).model_dump(),
                            **{k: demo(k).model_dump() for k in DEMOS},
                        },
                        "defaults": Object().model_dump(),
                        "viewport": [0, width - 1, 0, height - 1],
                        "limit": LIMIT,
                    }
                ).encode()
            )
        elif path := ASSETS.get("/index.html" if self.path == "/" else self.path):
            self.reply(path.read_bytes(), FILES[path.suffix] + "; charset=utf-8")
        else:
            self.send_error(404)

    def do_POST(self):
        if (
            self.path not in ("/render", "/validate")
            or self.headers.get("Content-Type") != "application/json"
        ):
            return self.send_error(400)
        origin = self.headers.get("Origin")
        if origin and origin not in {
            f"http://{h}:{self.server.server_port}" for h in ("localhost", "127.0.0.1")
        }:
            return self.send_error(403)
        try:
            length = int(self.headers.get("Content-Length", "0"))
            if not 0 < length <= LIMIT:
                raise ValueError("A cena deve ter até 6 MiB.")
            scene = Scene.model_validate_json(self.rfile.read(length))
            with self.server.lock:
                if not self.server.warm:
                    self.server.renderer.render(demo())
                    self.server.warm = True
                frame = self.server.renderer.render(scene)
                if self.path == "/validate":
                    return self.reply(scene.model_dump_json().encode())
                meta = json.dumps({"stats": frame.stats, "trace": frame.trace}).encode()
                selection = zlib.compress(self.server.renderer.ids, 1)
                data = BytesIO()
                data.write(len(meta).to_bytes(4))
                data.write(meta)
                data.write(len(selection).to_bytes(4))
                data.write(selection)
                Image.fromarray(frame.rgb).save(data, "PNG", compress_level=1)
            self.reply(data.getvalue(), "application/octet-stream")
        except ValueError as exc:
            self.reply(json.dumps({"error": _error(exc)}).encode(), status=422)

    def log_request(self, code="-", size="-"):
        if code != 200:
            super().log_request(code, size)


def server(port=8080, threads=4):
    renderer = Renderer(960, 720, threads)
    http = ThreadingHTTPServer(("127.0.0.1", port), Handler)
    http.lock = Lock()
    http.warm = False
    http.renderer = renderer
    return http
