"""The other side: a small regional bird register that speaks HTTP. Every program in this lesson starts its own."""

import json
import threading
import time
from collections.abc import Generator
from contextlib import contextmanager
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from typing import cast
from urllib.parse import parse_qs, urlsplit

ROWS = [
    ("north bay", "robin", 3, "2026-06-06"),
    ("north bay", "wren", 7, "2026-06-06"),
    ("mill pond", "heron", 1, "2026-06-06"),
    ("mill pond", "owl", None, "2026-06-06"),  # heard, but nobody could count it
    ("old quarry", "swift", 14, "2026-06-07"),
    ("old quarry", "robin", 2, "2026-06-07"),
    ("north bay", "swift", 9, "2026-06-07"),
    ("mill pond", "wren", 4, "2026-06-07"),
]
PAGE_SIZE = 3


class Register(ThreadingHTTPServer):
    daemon_threads = True

    def __init__(self) -> None:
        super().__init__(("127.0.0.1", 0), Handler)  # port 0: the system picks a free one
        self.busy = True  # page 2 fails once, as real servers do now and then
        self.slow = True  # the first report is stored at once, but answered late
        self.reports: list[object] = []
        self.keys: dict[str, object] = {}

    def handle_error(self, request, client_address) -> None:
        """Say nothing when a client gives up and hangs up."""


class Handler(BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"
    wbufsize = -1

    def log_message(self, format, *args) -> None:
        pass

    def answer(self, status: int, body: object) -> None:
        data = json.dumps(body).encode()
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)
        self.wfile.flush()

    def do_GET(self) -> None:
        register = cast(Register, self.server)
        url = urlsplit(self.path)
        query = parse_qs(url.query)
        page = int(query.get("page", ["1"])[0])
        found = [row for row in ROWS if row[3].startswith(query.get("year", [""])[0])]
        rows = found[(page - 1) * PAGE_SIZE : page * PAGE_SIZE]
        following = page + 1 if page * PAGE_SIZE < len(found) else None
        match url.path:
            case "/v1/sightings" if page == 2 and register.busy:
                register.busy = False
                self.answer(503, {"error": "busy, try again"})
            case "/v1/sightings":
                items = [{"site": s, "species": b, "count": n, "seenOn": d, "ring": None} for s, b, n, d in rows]
                self.answer(200, {"items": items, "next": following})
            case "/v2/sightings":
                data = [
                    {
                        "place": {"name": s},
                        "species": b,
                        "number": {"status": "heard"} if n is None else {"status": "counted", "value": n},
                        "seenOn": d,
                    }
                    for s, b, n, d in rows
                ]
                self.answer(200, {"data": data, "next": following})
            case "/slow-headers":
                self.wfile.write(b"HTTP/1.1 200 OK\r\nContent-Length: 13\r\n")
                for number in range(12):
                    self.wfile.write(b"X-Wait-%d: yes\r\n" % number)
                    self.wfile.flush()
                    time.sleep(0.4)
                self.wfile.write(b"\r\n" + b'{"count": 12}')
                self.wfile.flush()
            case "/drip":
                body = b'{"count": 12}'
                self.send_response(200)
                self.send_header("Content-Length", str(len(body)))
                self.end_headers()
                for byte in body:
                    self.wfile.write(bytes([byte]))
                    self.wfile.flush()
                    time.sleep(0.4)
            case _:
                self.answer(404, {"error": "no such page"})

    def do_POST(self) -> None:
        register = cast(Register, self.server)
        report = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
        key = self.headers.get("Idempotency-Key")
        if key in register.keys and register.keys[key] != report:
            self.answer(422, {"error": "this key belongs to another report"})
            return
        if key not in register.keys:
            register.reports.append(report)
            if key:
                register.keys[key] = report
        if register.slow:
            register.slow = False
            time.sleep(1.5)
        self.answer(201, {"stored": True})


@contextmanager
def running() -> Generator[str]:
    """Start the register, hand out its address, and say at the end what it received."""
    register = Register()
    threading.Thread(target=register.serve_forever, daemon=True).start()
    try:
        yield f"http://127.0.0.1:{register.server_port}"
    finally:
        register.shutdown()
        register.server_close()
        if register.reports:
            print(f"register: {len(ROWS)} sightings on file, {len(register.reports)} report(s) received")
