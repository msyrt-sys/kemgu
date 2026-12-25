"""Aynı üç sürecin Linux VmHWM değerini yük altında ölç."""
import argparse
from contextlib import ExitStack
from pathlib import Path
import re
import socket
import tempfile
import time
from dinle import dinle, sor, surec


def tepe(p):
    durum = Path(f"/proc/{p.pid}/status").read_text(encoding="utf-8")
    return int(re.search(r"VmHWM:\s+(\d+) kB", durum)[1])


def olc(kok, saniye):
    with ExitStack() as bag:
        d = Path(bag.enter_context(tempfile.TemporaryDirectory(dir="build")))
        (d / "www").mkdir()
        (d / "www/a").write_bytes(b"merhaba")
        b, k, h = [bag.enter_context(surec(kok / ad, d))
                   for ad in ("betik", "depo", "http")]
        adres = bag.enter_context(dinle(h))
        bas = time.monotonic()
        sonraki = 0
        i = 0
        ornek = []
        while True:
            n = i % 20 + 1
            komut = f"0 !s {n} [ kopya $s + !s 1 - ] at $s".encode()
            if sor(b, komut) != (0, str(n * (n + 1) // 2).encode()):
                raise ValueError("betik")
            v = str(i).encode()
            if sor(k, b"K ad " + v) != (0, b"ok") or sor(k, b"A ad") != (0, v):
                raise ValueError("depo")
            if i % 12 == 0 and sor(k, b"D") != (0, b"ok"):
                raise ValueError("daraltma")
            with socket.create_connection(adres, timeout=5) as s:
                s.sendall(b"GET /a HTTP/1.0\r\n\r\n")
                with s.makefile("rb") as f:
                    yanit = f.read()
                if not yanit.startswith(b"HTTP/1.0 200 ") or not yanit.endswith(b"\r\n\r\nmerhaba"):
                    raise ValueError(yanit)
            i += 1
            gecen = time.monotonic() - bas
            if gecen >= sonraki or gecen >= saniye:
                veri = [tepe(p) for p in (b, k, h)]
                print(f"{gecen:.2f} sn {i} tur {veri} KiB", flush=True)
                sonraki += min(60, saniye / 10)
                ornek.append(veri)
                if gecen >= saniye:
                    break
                if max(veri) > 65536:
                    raise ValueError("bellek sınırı")
            # Üç süreç, bir disk ve gerçek TCP. Paylaşımlı makinede
            # saniyede en çok 100 tam tur üret.
            kalan = bas + i / 100 - time.monotonic()
            if kalan > 0:
                time.sleep(kalan)
        if any(x > y + 256 for x, y in zip(ornek[-1], ornek[len(ornek)//2])):
            raise ValueError("ikinci yarıda 256 KiB üstünde artış")


if __name__ == "__main__":
    a = argparse.ArgumentParser()
    a.add_argument("dizin", type=Path)
    a.add_argument("--saniye", type=int, default=600)
    sec = a.parse_args()
    olc(sec.dizin, sec.saniye)
