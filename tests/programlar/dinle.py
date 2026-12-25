"""Yerel dinleyici. HTTP içeriğini KEMGU okur ve yanıtlar."""
from contextlib import contextmanager
from pathlib import Path
import socket
import subprocess
import sys
import threading


def cerceve(veri):
    return str(len(veri)).encode() + b"\n" + veri


def sor(p, istek):
    p.stdin.write(cerceve(istek))
    p.stdin.flush()
    kod, boy = map(int, p.stdout.readline().split())
    yanit = p.stdout.read(boy)
    if len(yanit) != boy:
        raise ValueError("eksik çerçeve")
    return kod, yanit


@contextmanager
def surec(ikili, dizin, sinir=None):
    with subprocess.Popen([Path(ikili).resolve(), "--akis"], cwd=dizin,
                          stdin=subprocess.PIPE, stdout=subprocess.PIPE) as p:
        zaman = threading.Timer(sinir, p.kill) if sinir else None
        if zaman:
            zaman.start()
        try:
            yield p
        finally:
            if zaman:
                zaman.cancel()
            p.stdin.close()
            try:
                p.wait(timeout=5)
            except subprocess.TimeoutExpired:
                p.kill()
                raise
        if p.returncode:
            raise RuntimeError((ikili, p.returncode))


def aktar(s, p):
    with s:
        s.settimeout(5)
        veri = bytearray()
        while b"\r\n\r\n" not in veri:
            parca = s.recv(4096)
            if not parca or len(veri) + len(parca) > 8192:
                return
            veri.extend(parca)
        # İstemci kipini ağdan seçtirme. Çerçeve yalnız UTF-8 metni taşır.
        if b"\0" in veri or veri.startswith(b"al "):
            return
        veri.decode()
        kod, sonuc = sor(p, veri)
        if kod:
            raise ValueError(sonuc)
        s.sendall(sonuc)


@contextmanager
def dinle(p):
    with socket.socket() as sunucu:
        sunucu.bind(("127.0.0.1", 0))
        sunucu.listen()
        adres = sunucu.getsockname()
        bitir = threading.Event()
        hatalar = []

        def dongu():
            try:
                while not bitir.is_set():
                    s, _ = sunucu.accept()
                    try:
                        aktar(s, p)
                    except (ConnectionError, TimeoutError, UnicodeError):
                        continue
            except Exception as exc:
                hatalar.append(exc)

        t = threading.Thread(target=dongu, daemon=True)
        t.start()
        try:
            yield adres
        finally:
            bitir.set()
            with socket.create_connection(adres, timeout=2):
                pass
            t.join(7)
            if t.is_alive():
                raise TimeoutError("dinleyici")
            if hatalar:
                raise hatalar[0]


if __name__ == "__main__":
    with surec(sys.argv[1], ".") as p, dinle(p) as adres:
        print(*adres, flush=True)
        threading.Event().wait()
