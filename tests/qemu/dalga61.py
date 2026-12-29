"""Okuyucu T3, gerçek QEMU ve yalnız döngü arabiriminde HTTP(S)."""
import gorunum139
import sys
from pathlib import Path
from tempfile import TemporaryDirectory

from io import BytesIO
from PIL import Image
from psf_kahin import screendump, font_yukle, glif_ciz
from dalga43_tarayici import kos, IP
from dalga60_ag import Okuyucu
from acilis_kaydi import icerik
from dalga42_masaustu_kahin import tus_vur, uygulama_hucre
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
        if self.path == "/genis":
            return self.yanit("<pre>abcdEFGH" + "Z"*65 + "</pre><p>Sol</p>")
        if self.path == "/yazi":
            return self.yanit("<p>Okuyucu</p><p><b>Şemsiye</b></p><p><i>Şemsiye</i></p>"
                              "<p><b><i>Şemsiye</i></b></p>")
        if self.path == "/gezin":
            return self.yanit("<a href='#orta'>Git</a>"+"<p>Bir</p>"*15+
                              "<p id=orta>Orta</p>"+"<p>Iki</p>"*15+
                              "<p>İzmir</p>"+"<p>Son</p>"*15)
        if self.path == "/kur":
            self.server.ziyaretler.append(self.path)
            self.send_response(200)
            self.send_header("Set-Cookie", "a=1; Path=/k; Secure; HttpOnly; SameSite=Lax")
            self.send_header("Set-Cookie", "b=2; Max-Age=3600; Path=/")
            self.send_header("Set-Cookie", "sil=0; Max-Age=0")
            self.send_header("Set-Cookie", "eski=0; Expires=Thu, 01 Jan 1970 00:00:00 GMT")
            self.send_header("Content-Length", "3")
            self.end_headers()
            self.wfile.write(b"Kur")
            return
        if self.path in ("/k/bak", "/kontrol", "/acik"):
            self.server.cerez = self.headers.get("Cookie")
            return self.yanit({"/k/bak": "Bak", "/kontrol": "Kontrol", "/acik": "Acik"}[self.path])
        if self.path == "/resim":
            return self.yanit("<img src='/r.png' width=60 height=32>"
                              "<img src='/r.bmp' width=45 height=32>"
                              "<p><img src='/bozuk.png' alt='Bozuk'></p>"
                              "<p><img src='/fazla.bmp' alt='Fazla'></p>"
                              "<p><img src='https://dalga39.test:444/r.png' alt='Yabanci'></p>")
        if self.path in ("/r.png", "/r.bmp"):
            tur = self.path[-3:]
            b = BytesIO()
            desen().save(b, tur.upper())
            return self.yanit(b.getvalue(), "image/"+tur)
        if self.path == "/bozuk.png":
            return self.yanit(b"PNG", "image/png")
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
        if self.path == "/al":
            return self.yanit("<p>GET tekrar</p>")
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
        if "{" not in s:
            return satir(3, s, on=0, arka=0xffffff)
        # T6 odağı karakterlerin kenarlarına bir piksellik halka çizer.
        from PIL import ImageDraw
        from bekle import bekle
        en = 8 * len(s)
        pikseller = [0xffffff] * (16 * en)
        font = font_yukle()
        for i, harf in enumerate(s):
            glif_ciz(pikseller, en, 16, font, 8*i, 0, ord(harf), 0, 0xffffff)
        im = Image.frombytes("RGB", (en, 16), b"".join(x.to_bytes(3, "big") for x in pikseller))
        ImageDraw.Draw(im).rectangle((8*s.index("{"), 0, 8*s.index("}")+7, 15), outline="#285482")

        def ayni():
            sonuc = satir(3, "Ad", on=0, arka=0xffffff)
            with Image.open(sonuc[1]) as ekran:
                if ekran.crop((88, 148, 88+en, 164)).tobytes() == im.tobytes():
                    return sonuc
            return None

        return bekle("alan odağı", ayni, sure=15, surec=c.p)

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
    # Geçmiş adresi saklar. Eski form ve POST gövdesi geri yüklenmez.
    tus_vur(c, "left", "alt")
    gor("Ad[][][_][A][Git]")
    tus_vur(c, "right", "alt")
    gor("GET tekrar")
    assert web.ziyaretler == ["/gir", "/al", "/gir", "/al"]
    assert b"p621v" not in c.output()
    assert not acik.ziyaretler and not yabanci.ziyaretler


def desen():
    im = Image.new("RGB", (3, 2))
    im.putdata([(220, 10, 30), (12, 204, 7), (4, 17, 255),
                (17, 27, 47), (225, 90, 0), (168, 9, 232)])
    return im


def resim(c, git, satir, acik, web, yabanci, ornek):
    git("https://dalga39.test/resim")
    satir(5, "Bozuk", on=0, arka=0xffffff)
    satir(6, "Fazla", on=0, arka=0xffffff)
    satir(7, "Yabanci", on=0, arka=0xffffff)
    im = desen()
    hedef = Image.new("RGB", (105, 32))
    for bas, en in ((0, 60), (60, 45)):
        for y in range(32):
            for x in range(en):
                hedef.putpixel((bas+x, y), im.getpixel((x*3//en, y*2//32)))
    ppm = c.w/"resim.ppm"
    g, h, veri = screendump(c.q.f, ppm, c.q.response)
    gercek = Image.frombytes("RGB", (g, h), veri).crop((88, 148, 193, 180))
    assert gercek.tobytes() == hedef.tobytes()
    kaydet(ppm, ornek)
    assert web.ziyaretler == ["/resim", "/r.png", "/r.bmp", "/bozuk.png"]
    assert not acik.ziyaretler and not yabanci.ziyaretler


def cerez(c, git, satir, acik, web, yabanci, ornek):
    for yol, yazi, beklenen in (("/kur", "Kur", None), ("/k/bak", "Bak", "a=1; b=2"),
                               ("/kontrol", "Kontrol", "b=2"), ("/acik", "Acik", "b=2")):
        git(("http" if yol == "/acik" else "https")+"://dalga39.test"+yol)
        satir(3, yazi, on=0, arka=0xffffff)
        if beklenen:
            sunucu = acik if yol == "/acik" else web
            assert sunucu.cerez == beklenen
    assert web.ziyaretler == ["/kur", "/k/bak", "/kontrol"]
    assert acik.ziyaretler == ["/acik"] and not yabanci.ziyaretler
    yeniden_ac(c, satir)
    git("https://dalga39.test/k/bak")
    satir(3, "Bak", on=0, arka=0xffffff)
    assert web.ziyaretler[-1] == "/k/bak" and web.cerez is None


def gezin(c, git, satir, acik, web, yabanci, ornek):
    git("https://dalga39.test/gezin")
    satir(4, "Bir", on=0, arka=0xffffff)
    tikla(c, 98, 154)
    satir(3, "Orta", on=0, arka=0xffffff)
    tus_vur(c, "f", "ctrl")
    satir(2, "Bulunacak metin")
    c.input("izmir")
    _, ppm = satir(3, "İzmir", on=0, arka=0xffe38a)
    kaydet(ppm, ornek)
    tus_vur(c, "f", "ctrl")
    c.input("yok")
    satir(2, "Eşleşme bulunamadı")
    assert web.ziyaretler == ["/gezin"] and not acik.ziyaretler and not yabanci.ziyaretler


def yazi(c, git, satir, acik, web, yabanci, ornek):
    git("https://dalga39.test/yazi")
    _, ppm = satir(3, "Okuyucu", on=0, arka=0xffffff)
    im = Image.new("RGB", (56, 50), "white")
    font = font_yukle()
    for yuk, kalin, egik in [(0, True, False), (17, False, True), (33, True, True)]:
        for i, harf in enumerate("Şemsiye"):
            maske = [0]*128
            glif_ciz(maske, 8, 16, font, 0, 0, ord(harf), 1, 0)
            for j in range(16):
                for k in range(8):
                    if maske[j*8+k]:
                        x = k + ((15-j)//6 if egik else 0)
                        for l in range(1+kalin):
                            if x+l < 8:
                                im.putpixel((8*i+x+l, yuk+j), (0, 0, 0))
    with Image.open(ppm) as ekran:
        assert ekran.crop((88, 164, 144, 214)).tobytes() == im.tobytes()
    kaydet(ppm, ornek)
    assert web.ziyaretler == ["/yazi"]


def genis(c, git, satir, acik, web, yabanci, ornek):
    git("https://dalga39.test/genis")
    satir(3, "abcdEFGH", on=0, arka=0xffffff)
    tus_vur(c, "right")
    _, ppm = satir(3, "EFGH"+"Z"*63, on=0, arka=0xffffff)
    kaydet(ppm, ornek)
    tus_vur(c, "left")
    satir(3, "abcdEFGH", on=0, arka=0xffffff)
    assert web.ziyaretler == ["/genis"]


YER = "https://dalga39.test/ascii"
BOZUK = YER.encode() + b"\0fazla\n"


def yeniden_ac(c, satir):
    tus_vur(c, "f4", "alt")
    uygulama_hucre(c, *gorunum139.hucre(), "> ")
    tus_vur(c, "f1", "alt")
    tus_vur(c, "ret")
    satir(2, "Ctrl+L ile HTTP veya HTTPS adresi girin")


def yer(c, git, satir, acik, web, yabanci, ornek):
    git(YER)
    satir(3, "ASCII", on=0, arka=0xffffff)
    tus_vur(c, "d", "ctrl")
    satir(2, "Yer imi eklendi")
    tus_vur(c, "d", "ctrl")
    satir(2, "Yer imi zaten var")
    yeniden_ac(c, satir)
    tus_vur(c, "b", "ctrl")
    satir(2, "Yer imleri")
    _, ppm = satir(3, YER, arka=0x285482)
    kaydet(ppm, ornek)
    tus_vur(c, "ret")
    satir(3, "ASCII", on=0, arka=0xffffff)
    assert web.ziyaretler == ["/ascii", "/ascii"]


def bozuk(c, git, satir, acik, web, yabanci, ornek):
    tus_vur(c, "b", "ctrl")
    satir(2, "Web kayıtları okunamadı")
    git(YER)
    satir(3, "ASCII", on=0, arka=0xffffff)
    tus_vur(c, "d", "ctrl")
    satir(2, "Yer imi kaydedilemedi")
    assert web.ziyaretler == ["/ascii"]


def kaydet(ppm, ornek):
    if ornek:
        with Image.open(ppm) as ekran:
            ekran.crop((80, 72, 640, 416)).save(ornek)


def dene(derleyici, kip, ornek=None):
    with TemporaryDirectory(dir="build", prefix="ok61-") as td:
        sinama = {
            "stil": stil, "gonder": gonder, "alan": alan, "resim": resim,
            "cerez": cerez, "gezin": gezin, "yazi": yazi, "genis": genis,
            "yer": yer, "bozuk": bozuk,
        }[kip]
        ek = {}
        if kip in ("yer", "bozuk"):
            def denetle(fat):
                beklenen = BOZUK if kip == "bozuk" else (YER+"\n").encode()
                assert icerik(fat, ".web/yer-imleri.txt") == beklenen
            ek["disk_denetle"] = denetle
            if kip == "bozuk":
                ek["ek_dizinler"] = {".web": {"yer-imleri.txt": BOZUK}}
        kos(Path(td).resolve(), derleyici, Path("test/kullanici/masaustu.kem"), ornek,
            sunucu_sinifi=Sunucu, sinama=sinama, menu=b"okuyucu", **ek)
        print("T3 QEMU", derleyici, kip, "OK", flush=True)


if __name__ == "__main__":
    dene(*sys.argv[1:])
