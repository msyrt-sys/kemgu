"""Kısa ve geniş doğruluk kapısı. Çıktıların tamamını karşılaştırır."""
from argparse import ArgumentParser
from http.client import HTTPConnection
import os
import subprocess
import sys
from pathlib import Path
import tempfile
import time
from derle import ADLAR, derle
from dinle import dinle, sor, surec
from kahin import ornekler
from girdi import dene


def denetle(girdi, gelen, beklenen):
    if isinstance(beklenen, str):
        beklenen = (0, beklenen)
    kod, s = gelen
    if (kod, s.decode()) != beklenen:
        raise ValueError(f"{girdi!r} beklenen {beklenen!r} gelen {gelen!r}")


def ag(ikili, d, p, ornek, kayit):
    www = d / "www"
    www.mkdir()
    with dinle(p) as adres, surec(ikili, d, 40) as istemci:
        for ad, s in ornek:
            (www / ad).write_text(s, encoding="utf-8", newline="")
            for yontem in ["GET", "HEAD"]:
                c = HTTPConnection(*adres, timeout=5)
                c.request(yontem, "/" + ad)
                r = c.getresponse()
                govde = r.read()
                if (r.status != 200 or int(r.getheader("Content-Length")) != len(s.encode())
                        or govde != (s.encode() if yontem == "GET" else b"")):
                    raise ValueError((ad, yontem, r.status, govde))
                kayit.append((r.status, r.getheaders(), govde))
                c.close()
            yanit = sor(istemci, f"al {adres[1]} {ad}".encode())
            denetle(ad, yanit, s)
            kayit.append(yanit)
        for kip, yol, kod in [("GET", "/yok", 404), ("GET", "/", 403), ("POST", "/a", 405)]:
            c = HTTPConnection(*adres, timeout=5)
            c.request(kip, yol)
            r = c.getresponse()
            if r.status != kod:
                raise ValueError((kip, yol, r.status))
            kayit.append((r.status, r.read()))
            c.close()


def calistir(ikili, ad, n):
    ornek = list(ornekler(ad, n))
    if len(ornek) < n:
        raise ValueError("eksik örnek")
    kayit = []
    with tempfile.TemporaryDirectory(dir="build") as td:
        d = Path(td)
        with surec(ikili, d, 40) as p:
            if ad == "http":
                ag(ikili, d, p, ornek, kayit)
            else:
                for girdi, beklenen in ornek:
                    gelen = sor(p, girdi.encode())
                    kayit.append(gelen)
                    if beklenen is None:
                        if gelen[0] or not gelen[1]:
                            raise ValueError("sıkıştırma")
                        beklenen = girdi[1:]
                        gelen = sor(p, b"-" + gelen[1])
                        kayit.append(gelen)
                    denetle(girdi, gelen, beklenen)
            if ad == "depo":
                denetle("son", sor(p, "K x İzmir".encode()), "ok")
        if ad == "depo":
            yol = d / "depo94.log"
            ham = yol.read_bytes()
            parca = "9:K x Çorum\n".encode()
            for i in range(1, len(parca)):
                yol.write_bytes(ham + parca[:i])
                with surec(ikili, d, 40) as p:
                    gelen = sor(p, b"A x")
                    denetle(i, gelen, "İzmir")
                    kayit.append(gelen)
                    denetle(i, sor(p, b"K x yeni"), "ok")
                with surec(ikili, d, 40) as p:
                    denetle(i, sor(p, b"A x"), "yeni")
            # Sınırda kabul edilen günlüğün sonuna kısmen bile yazılmamalı.
            dolu = b"1048567:K x " + b"a" * (1048567 - 4) + b"\n"
            yol.write_bytes(dolu)
            with surec(ikili, d, 40) as p:
                denetle("dolu", sor(p, b"K k v"), (1, "yazma"))
            if yol.read_bytes() != dolu:
                raise ValueError("dolu günlük değişti")
            yol.write_bytes(ham + b"8:K x v\n")
            with surec(ikili, d, 40) as p:
                denetle("bozuk", sor(p, b"A x"), (1, "kayıt boyu"))
    return kayit


def sina(d, ad, n, genis):
    taban = None
    for kip in (["duz", "tahliye", "sifir", "asan"] if genis else ["duz"]):
        os.environ.pop("KEMGU_TAHLIYE_ESIK", None)
        if kip != "sifir":
            ikili = derle(d, ad, kip)
        if kip in ("sifir", "asan"):
            os.environ["KEMGU_TAHLIYE_ESIK"] = "0"
        if genis:
            dene(ikili, ad)
        kayit = calistir(ikili, ad, n)
        if taban is not None and kayit != taban:
            raise ValueError((ad, kip, "kip farkı"))
        taban = kayit
        print(ad, kip, len(kayit), "OK", flush=True)


def main():
    a = ArgumentParser()
    a.add_argument("--genis", action="store_true")
    a.add_argument("--uzun", action="store_true")
    a.add_argument("ad", nargs="*")
    sec = a.parse_args()
    os.environ["ASAN_OPTIONS"] = "detect_leaks=0:halt_on_error=1"
    bas = time.monotonic()
    with tempfile.TemporaryDirectory(dir="build") as td:
        d = Path(td)
        if sec.uzun:
            from uzun import olc
            for ad in ["betik", "depo", "http"]:
                derle(d, ad, "tahliye")
            olc(d, 600)
            return
        if not sec.ad:
            # Kitapta kullanılan dosya programlarının girdi kümesini de doğrula.
            subprocess.run([sys.executable, "-B", "tools/derleme/dilsinama110_kaynak.py"],
                           check=True, timeout=60)
        for ad in sec.ad or ADLAR:
            sina(d, ad, 200 if sec.genis else 12, sec.genis)
    sure = time.monotonic() - bas
    print(f"Programlar {sure:.2f} sn")
    if not sec.genis and sure >= 180:
        raise SystemExit("üç dakika aşıldı")


if __name__ == "__main__":
    main()
