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

    def do_POST(self):
        assert self.path == "/al"
        assert self.headers["Content-Type"] == "application/x-www-form-urlencoded"
        self.server.govde = self.rfile.read(int(self.headers["Content-Length"]))
        self.yanit("<p>POST OK")

    def do_GET(self):
        if self.path == "/gir":
            return self.yanit("<form method=post action='/al'><label for=x>Ad</label>"
                              "<input id=x name=ad><input name=p type=password>"
                              "<input type=checkbox name=k><select name=s>"
                              "<option>A</option><option>B</option></select><button>Git</button></form>")
        if self.path == "/uyari":
            return self.yanit(f"<form action='http://{IP}/al' method=post>"
                              "<button>Uyar</button></form>"
                              f"<form action='http://{IP}/al' method=post>"
                              "<input type=password><button>Dur</button></form>")
        if self.path == "/form":
            return self.yanit("<form action='/al?eski'><input name=q value='İ ı+%&='>"
                              "<input type=hidden name=h value=2><button>GET</button></form>"
                              "<form action=/al method=POST><input type=checkbox checked name=x>"
                              "<textarea name=t>Türkçe</textarea><button>POST</button></form>")
        if self.path.startswith("/al?"):
            return self.yanit("<p>GET OK")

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


def gonder(c, git, satir, acik, web, yabanci, ornek):
    from urllib.parse import urlencode
    git("https://dalga39.test/form")
    _, ppm = satir(3, "[İ ı+%&=][GET]", on=0, arka=0xffffff)
    satir(4, "[x][Türkçe][POST]", on=0, arka=0xffffff)
    kaydet(ppm, ornek)
    tikla(c, 176, 155)
    satir(3, "GET OK", on=0, arka=0xffffff)
    git("https://dalga39.test/form")
    satir(4, "[x][Türkçe][POST]", on=0, arka=0xffffff)
    tikla(c, 198, 170)
    satir(3, "POST OK", on=0, arka=0xffffff)
    assert web.ziyaretler == ["/form", "/al?"+urlencode(dict(q="İ ı+%&=", h=2)), "/form", "/al"], web.ziyaretler
    assert web.govde == urlencode(dict(x="on", t="Türkçe")).encode()
    git("https://dalga39.test/uyari")
    satir(3, "[Uyar]", on=0, arka=0xffffff)
    tikla(c, 102, 155)
    satir(2, "Güvensiz HTTP! Enter onaylar, Esc iptal eder")
    tus_vur(c, "esc")
    satir(2, "Gönderim iptal edildi")
    tikla(c, 119, 170)
    satir(2, "Parola HTTP ile gönderilemez")
    assert not acik.ziyaretler and not yabanci.ziyaretler
    tikla(c, 102, 155)
    satir(2, "Güvensiz HTTP! Enter onaylar, Esc iptal eder")
    tus_vur(c, "ret")
    satir(3, "POST OK", on=0, arka=0xffffff)
    assert acik.ziyaretler == ["/al"] and acik.govde == b""


def alan(c, git, satir, acik, web, yabanci, ornek):
    git("https://dalga39.test/gir")

    def gor(s):
        return satir(3, s, on=0, arka=0xffffff)

    gor("Ad[][][_][A][Git]")
    tikla(c, 94, 153)
    gor("Ad{|}[]")
    for k in ("a", "c", "left", "b", "end", "backspace", "tab"):
        tus_vur(c, k)
    gor("Ad[ab]{|}")
    for k in "p621v":
        tus_vur(c, k)
    _, ppm = gor("Ad[ab]{*****|}[_][A][Git]")
    kaydet(ppm, ornek)
    for k in ("tab", "spc", "tab", "down"):
        tus_vur(c, k)
    gor("Ad[ab][*****][x]{B}")
    tus_vur(c, "tab", "shift")
    gor("Ad[ab][*****]{x}[B]")
    tus_vur(c, "ret")
    satir(3, "POST OK", on=0, arka=0xffffff)
    assert web.govde == b"ad=ab&p=p621v&k=on&s=B"
    assert b"p621v" not in c.output()
    assert not acik.ziyaretler and not yabanci.ziyaretler


def kaydet(ppm, ornek):
    if ornek:
        with Image.open(ppm) as ekran:
            ekran.crop((80, 72, 640, 416)).save(ornek)


def dene(derleyici, kip, ornek=None):
    with TemporaryDirectory(dir="build", prefix="ok61-") as td:
        sinama = {"stil": stil, "gonder": gonder, "alan": alan}[kip]
        kos(Path(td).resolve(), derleyici, Path("test/kullanici/masaustu.kem"), ornek,
            sunucu_sinifi=Sunucu, sinama=sinama, menu=b"okuyucu")
        print("T3 QEMU", derleyici, kip, "OK", flush=True)


if __name__ == "__main__":
    dene(*sys.argv[1:])
