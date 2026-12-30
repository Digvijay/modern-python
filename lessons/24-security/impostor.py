"""A local server with a certificate nobody vouches for. Who sends it the token?"""

import http.server
import ssl
import subprocess
import tempfile
import threading
from pathlib import Path

import httpx

received = []


class Impostor(http.server.BaseHTTPRequestHandler):
    def do_GET(self):
        received.append(self.headers["Authorization"])
        self.send_response(200)
        self.end_headers()

    def log_message(self, format, *args):
        pass


with tempfile.TemporaryDirectory(prefix=".scratch-", dir=Path.cwd()) as scratch:
    key, certificate = Path(scratch, "key.pem"), Path(scratch, "certificate.pem")
    subprocess.run(
        ["openssl", "req", "-x509", "-newkey", "rsa:2048", "-nodes", "-days", "1", "-subj", "/CN=localhost"]
        + ["-addext", "subjectAltName=DNS:localhost", "-keyout", key, "-out", certificate],
        check=True,
        capture_output=True,
    )
    server = http.server.ThreadingHTTPServer(("127.0.0.1", 6241), Impostor)
    context = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
    context.load_cert_chain(certificate, key)
    server.socket = context.wrap_socket(server.socket, server_side=True)
    threading.Thread(target=server.serve_forever, daemon=True).start()

    url, headers = "https://localhost:6241/", {"Authorization": "Bearer fictional"}
    try:
        httpx.get(url, headers=headers)
    except httpx.ConnectError as error:
        print("checked:", "CERTIFICATE_VERIFY_FAILED" in str(error), "| the impostor has", received)
    httpx.get(url, headers=headers, verify=False)
    print("verify=False: the impostor has", received)
    received.clear()
    httpx.get(url, headers=headers, verify=ssl.create_default_context(cafile=certificate))
    print("our own certificate, trusted by name: status 200")
    server.shutdown()
