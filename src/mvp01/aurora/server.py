"""Local Aurora chat web server."""

from __future__ import annotations

import json
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Any
from urllib.parse import unquote, urlparse

from mvp01.aurora.chat import AuroraChatSession
from mvp01.registry.models import ArtifactType
from mvp01.registry.store import get_record

STATIC_DIR = Path(__file__).parent / "static"


class AuroraChatServer(ThreadingHTTPServer):
    """HTTP server with one local chat session."""

    def __init__(self, server_address: tuple[str, int]) -> None:
        super().__init__(server_address, AuroraRequestHandler)
        self.session = AuroraChatSession()


class AuroraRequestHandler(BaseHTTPRequestHandler):
    """Serve the local Aurora chat shell and API."""

    server: AuroraChatServer

    def log_message(self, format: str, *args: object) -> None:
        """Keep local chat server quiet in tests and app logs."""

    def _send_json(self, payload: dict[str, Any], status: HTTPStatus = HTTPStatus.OK) -> None:
        body = json.dumps(payload, indent=2, sort_keys=True).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def _send_bytes(self, body: bytes, content_type: str) -> None:
        self.send_response(HTTPStatus.OK)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def _send_static(self, path: str) -> None:
        target = "index.html" if path in {"", "/"} else path.lstrip("/")
        file_path = (STATIC_DIR / target).resolve()
        if STATIC_DIR.resolve() not in file_path.parents and file_path != STATIC_DIR.resolve():
            self.send_error(HTTPStatus.NOT_FOUND)
            return
        if not file_path.exists() or not file_path.is_file():
            self.send_error(HTTPStatus.NOT_FOUND)
            return
        content_type = "text/html; charset=utf-8"
        if file_path.suffix == ".css":
            content_type = "text/css; charset=utf-8"
        elif file_path.suffix == ".js":
            content_type = "application/javascript; charset=utf-8"
        self._send_bytes(file_path.read_bytes(), content_type)

    def _send_artifact(self, artifact_id: str) -> None:
        record = get_record(artifact_id)
        if record.artifact_type is not ArtifactType.RENDERED_IMAGE:
            self.send_error(HTTPStatus.NOT_FOUND)
            return
        self._send_bytes(record.path.read_bytes(), "image/png")

    def do_GET(self) -> None:
        parsed = urlparse(self.path)
        if parsed.path == "/api/context":
            self._send_json(self.server.session.context())
            return
        if parsed.path.startswith("/artifact/"):
            self._send_artifact(unquote(parsed.path.removeprefix("/artifact/")))
            return
        self._send_static(parsed.path)

    def do_POST(self) -> None:
        parsed = urlparse(self.path)
        if parsed.path != "/api/chat":
            self.send_error(HTTPStatus.NOT_FOUND)
            return
        length = int(self.headers.get("Content-Length", "0"))
        try:
            payload = json.loads(self.rfile.read(length).decode("utf-8"))
            message = str(payload["message"])
            response = self.server.session.respond(message)
        except Exception as exc:
            self._send_json({"error": str(exc)}, HTTPStatus.BAD_REQUEST)
            return
        self._send_json(response.model_dump(mode="json"))


def serve_chat(host: str, port: int) -> None:
    """Run the local Aurora chat shell."""

    server = AuroraChatServer((host, port))
    try:
        server.serve_forever()
    finally:
        server.server_close()
