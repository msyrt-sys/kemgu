"""Sunucuyu ve istemciyi ayrı ayrı, sonra birlikte dene."""
from concurrent.futures import ThreadPoolExecutor
import http.client
from http.server import BaseHTTPRequestHandler, HTTPServer
import socket
import sys

sys.path.insert(0, "ornekler/atolye")
import yerel


class Karsilik(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path != "/test" or self.headers["Host"] != "127.0.0.1":
            self.send_error(400)
            return
        veri = "ç\n".encode()
        self.send_response(200)
        self.send_header("Content-Length", str(len(veri)))
        self.end_headers()
        self.wfile.write(veri)

    def log_message(self, *args):
        pass


def ag_dene(ikili):
    with ThreadPoolExecutor(max_workers=1) as havuz:
        with HTTPServer(("127.0.0.1", 0), Karsilik) as sunucu:
            sunucu.timeout = 5
            gorev = havuz.submit(sunucu.handle_request)
            if yerel.al(ikili, sunucu.server_port, "/test") != "ç\n".encode():
                raise AssertionError("istemci")
            gorev.result()
        with socket.socket() as sok:
            sok.bind(("127.0.0.1", 0))
            port = sok.getsockname()[1]
            sok.listen(1)
            for yontem, yol, kod, govde in [
                ("GET", "/", 200, "Merhaba Dünya"), ("GET", "/yok", 404, "yok"),
                ("POST", "/", 405, "GET"),
            ]:
                gorev = havuz.submit(yerel.sun, ikili, sok)
                bag = http.client.HTTPConnection("127.0.0.1", port, timeout=5)
                try:
                    bag.request(yontem, yol)
                    r = bag.getresponse()
                    if (r.status, r.length, r.read()) != (kod, len(govde.encode()), govde.encode()):
                        raise AssertionError((yol, r.status))
                finally:
                    bag.close()
                gorev.result()
            gorev = havuz.submit(yerel.sun, ikili, sok)
            if yerel.al(ikili, port, "/durum") != "hazır".encode():
                raise AssertionError("yerel döngü")
            gorev.result()
    print("127.0.0.1 üzerinde 5 gerçek istek geçti")
