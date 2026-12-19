"""Okuyucu T3, gerçek QEMU ve yalnız döngü arabiriminde HTTP(S)."""
import sys
from pathlib import Path
from tempfile import TemporaryDirectory

from PIL import Image
from dalga43_tarayici import kos, IP
from dalga60_ag import Okuyucu
from dalga42_masaustu_kahin import tus_vur
from dalga43_masaustu import tikla


class Sunucu(Okuyucu):
    def yanit(self, veri, tur="text/html", kod=200):
        self.server.ziyaretler.append(self.path)
        if isinstance(veri, str):
            veri = veri.encode()
        self.send_response(kod)
        self.send_header("Content-Type", tur)
        self.send_header("Content-Length", str(len(veri)))
        self.end_headers()
        self.wfile.write(veri)

    def do_GET(self):
        if self.path == "/stil":
            return self.yanit(
                "<link rel=stylesheet href='http://dalga39.test/acik'>"
                "<link rel=stylesheet href='https://dalga39.test:444/baska'>"
                "<link rel=StyleSheet href='./a.css'>"
                "<link rel=stylesheet href='/dev.css'>"
                "<link rel=stylesheet href='/yok.css'>"
                "<link rel=stylesheet href='/fazla.css'>"
                "<p>Harici</p><p style='color:blue'>Yerel</p>")
        if self.path == "/a.css":
            return self.yanit("p{color:red}", "text/css; charset=UTF-8")
        if self.path == "/dev.css":
            return self.yanit("p{color:blue}" + " "*750, "text/css")
        if self.path == "/yok.css":
            return self.yanit("", "text/css", 404)
        return super().do_GET()


def stil(c, git, satir, acik, web, yabanci, ornek):
    git("https://dalga39.test/stil")
    satir(3, "Harici", on=0xff0000, arka=0xffffff, sure=30)
    _, ppm = satir(4, "Yerel", on=0x0000ff, arka=0xffffff)
    satir(2, "Atlanan kaynak 5")
    assert web.ziyaretler == ["/stil", "/a.css", "/dev.css", "/yok.css"], web.ziyaretler
    assert not acik.ziyaretler and not yabanci.ziyaretler
    kaydet(ppm, ornek)


def kaydet(ppm, ornek):
    if ornek:
        with Image.open(ppm) as ekran:
            ekran.crop((80, 72, 640, 416)).save(ornek)


def dene(derleyici, kip, ornek=None):
    with TemporaryDirectory(dir="build", prefix="ok61-") as td:
        sinama = {"stil": stil}[kip]
        kos(Path(td).resolve(), derleyici, Path("test/kullanici/masaustu.kem"), ornek,
            sunucu_sinifi=Sunucu, sinama=sinama, menu=b"okuyucu")
        print("T3 QEMU", derleyici, kip, "OK", flush=True)


if __name__ == "__main__":
    dene(*sys.argv[1:])
