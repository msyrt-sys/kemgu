"""Okuyucu T4. Gerçek konuk, geçici imaj ve yerel sunucular."""
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

from PIL import Image, ImageDraw
from dalga43_tarayici import kos
from dalga61 import Sunucu as Temel, kaydet
from dalga42_masaustu_kahin import tus_vur, uygulama_hucre
from psf_kahin import font_yukle, glif_ciz


SAYFA = {
    "/ayrinti": "<details><summary>Özet</summary><p>İçerik</p></details><p>Son</p>",
    "/gecmis": "<p>İzmir</p><p>İzmir</p>",
    "/yuzer": "<p>Şekil</p><p><img src='/r.png' width=48 height=32 style='float:left'>"
               "Bir<br>İki<br>Üç</p><p><img src='/r.png' width=48 height=32 style='float:right'>Son</p>",
    "/odak": "<p>Odak</p><a href='hedef'>Git</a> <a href='son'><img alt='Şekil'></a>",
    "/son?q": "Bitti",
    "/meta": "<meta charset=iso-8859-9><p>İçerik</p>".encode("iso8859_9"),
    "/onar": "<ol><li>İlk<li>Son",
    "/sade": "<nav>Üst</nav><main>Yazı</main><aside>Yan</aside><footer>Alt</footer>",
    "/olcek": "<p>Çay</p><p>İzmir</p>",
    "/hedef": "<p>İlk</p><a href='./son'>Git</a>", "/son": "Son",
    "/kayit": "<p>Bir iki</p><p hidden>Yok</p><p>Şule</p>",
    "/secim": "<p>İzmir Şehir</p>",
    "/gorunum": "<span style='display:block'>Satır</span><u style='display:none'>Yok</u>"
                "<span style='display:inline-block;width:48px'>A</span>B",
    "/kod": "<pre>A&#9;B"+"Z"*65+"</pre><code>  ç  Ş</code>",
    "/liste": "<p>Liste</p><ol start=4 type=I reversed><li>İzmir<li>Çay</ol><dl><dt>Ad<dd>Şule</dl>",
    "/kat": "<p>İç</p><table><tr><td><table><tr><td>Ş</table></table>",
    "/tablo": "<table><caption>Ad</caption><tr><th rowspan=2>ABC<td>X"
              "<tr><td>Y<tr><td colspan=2>Z</table>",
    "/tasma": "<table><tr><td>A<td rowspan=2>B<tr><td colspan=2>C</table>",
}


class Sunucu(Temel):
    def do_GET(self):
        if self.path.startswith(("/bes/", "/dongu/")) or self.path == "/dusur":
            self.server.ziyaretler.append(self.path)
            hedef = "http://dalga39.test/son"
            if self.path != "/dusur":
                hedef = "../son?q#atla" if self.path == "/bes/4" else "./"+str(int(self.path[-1])+1)
            self.send_response(302)
            self.send_header("Location", hedef)
            self.send_header("Content-Length", "0")
            self.end_headers()
            return
        if self.path == "/latin":
            return self.yanit("Çağrı IĞŞ".encode("iso8859_9"), "text/html; charset=ISO-8859-9")
        if self.path == "/bozukutf":
            return self.yanit(b"A\xffB", "text/html; charset=utf-8")
        if self.path == "/diger":
            return self.yanit(b"C\xffD", "text/html; charset=xyz")
        if self.path in SAYFA:
            return self.yanit(SAYFA[self.path])
        return super().do_GET()


def yazi(im, x, y, s, kalin=False, olcek=1, on=0, arka=0xffffff):
    font = font_yukle()
    for i, harf in enumerate(s):
        maske = [0]*128
        glif_ciz(maske, 8, 16, font, 0, 0, ord(harf), 1, 0)
        for j in range(16):
            for k in range(8):
                dolu = maske[j*8+k] or (kalin and k and maske[j*8+k-1])
                renk = on if dolu else arka
                a = x + (8*i+k)*olcek
                b = y + j*olcek
                im.paste(tuple(renk.to_bytes(3, "big")), (a, b, a+olcek, b+olcek))


def dogrula(ppm, im, ornek):
    with Image.open(ppm) as ekran:
        bolge = ekran.crop((88, 148, 88+im.width, 148+im.height))
        if bolge.tobytes() != im.tobytes():
            from PIL import ImageChops
            raise AssertionError(ImageChops.difference(bolge, im).getbbox())
    kaydet(ppm, ornek)


def tablo(c, git, satir, acik, web, yabanci, ornek):
    git("https://dalga39.test/tablo")
    _, ppm = satir(3, "Ad", on=0, arka=0xffffff, sure=45)
    im = Image.new("RGB", (536, 70), "white")
    yazi(im, 0, 0, "Ad")
    sol = 26+(im.width-26-10)//2
    for x, y, g, h, s in [(0, 16, sol, 36, "ABC"), (sol, 16, 536-sol, 18, "X"),
                          (sol, 34, 536-sol, 18, "Y"), (0, 52, 536, 18, "Z")]:
        ImageDraw.Draw(im).rectangle((x, y, x+g-1, y+h-1), outline="black")
        yazi(im, x+1, y+1, s, len(s)>1)
    dogrula(ppm, im, ornek)
    git("https://dalga39.test/tasma")
    satir(3, "Tablo: düz akış", on=0, arka=0xffffff)


def kat(c, git, satir, acik, web, yabanci, ornek):
    git("https://dalga39.test/kat")
    _, ppm = satir(3, "İç", on=0, arka=0xffffff, sure=40)
    im = Image.new("RGB", (536, 36), "white")
    yazi(im, 0, 0, "İç")
    for i in range(2):
        ImageDraw.Draw(im).rectangle((i, 16+i, 535-i, 35-i), outline="black")
    yazi(im, 2, 18, "Ş")
    dogrula(ppm, im, ornek)


def liste(c, git, satir, acik, web, yabanci, ornek):
    git("https://dalga39.test/liste")
    satir(3, "Liste", on=0, arka=0xffffff)
    # İlk satır çizildiğinde son satırın sunumu sürebilir. Aynı 128×80
    # karşılaştırması için son satırın da göründüğü kareyi al.
    _, ppm = satir(7, "  Şule", on=0, arka=0xffffff)
    im = Image.new("RGB", (128, 80), "white")
    for i, (x, s) in enumerate([(0, "Liste"), (16, "IV. İzmir"), (16, "III. Çay"),
                                (0, "Ad"), (16, "Şule")]):
        yazi(im, x, i*16, s)
    dogrula(ppm, im, ornek)


def kod(c, git, satir, acik, web, yabanci, ornek):
    git("https://dalga39.test/kod")
    _, ppm = satir(3, "A       B", on=0, arka=0xffffff)
    satir(4, "  ç  Ş", on=0, arka=0xffffff)
    kaydet(ppm, ornek)
    tus_vur(c, "right")
    satir(3, "    B"+"Z"*62, on=0, arka=0xffffff)


def gorunum(c, git, satir, acik, web, yabanci, ornek):
    git("https://dalga39.test/gorunum")
    satir(3, "Satır", on=0, arka=0xffffff)
    _, ppm = satir(4, "A     B", on=0, arka=0xffffff)
    kaydet(ppm, ornek)


def secim(c, git, satir, acik, web, yabanci, ornek):
    from dalga43_masaustu import surukle
    git("https://dalga39.test/secim")
    satir(3, "İzmir", on=0, arka=0xffffff)
    tus_vur(c, "right", "shift")
    satir(3, "İ", on=0, arka=0xffe38a)
    surukle(c, 89, 154, 128, 154)
    _, ppm = satir(3, "İzmir", on=0, arka=0xffe38a)
    kaydet(ppm, ornek)
    tus_vur(c, "c", "ctrl")
    satir(2, "Seçim panoya kopyalandı")
    tus_vur(c, "l", "ctrl")
    tus_vur(c, "v", "ctrl")
    satir(1, "İzmir", arka=0x285482)


def kayit(c, git, satir, acik, web, yabanci, ornek):
    git("https://dalga39.test/kayit")
    satir(3, "Bir iki", on=0, arka=0xffffff)

    from dalga43_masaustu import tikla
    satir(0, "Geri   İleri    Ctrl+L Adres   Okuyucu  Ctrl+F Bul  Ctrl+S Kaydet", arka=0x285482)
    tikla(c, 88 + 48*8, 106)
    satir(2, "Bulunacak metin")
    tus_vur(c, "esc")
    satir(3, "Bir iki", on=0, arka=0xffffff)

    def yaz(ad):
        if ad == "sayfa.html":
            tikla(c, 88 + 61*8, 106)
        else:
            tus_vur(c, "s", "ctrl")
        satir(2, "Dosya adı (/ev)")
        c.input(ad)

    yaz("../a.txt")
    satir(2, "Bir .txt veya .html adı girin")
    yaz("sayfa.html")
    satir(2, "Sayfa /ev altına kaydedildi")
    for sec in ("esc", "fare", "ret"):
        yaz("sayfa.txt")
        _, ppm = satir(2, "Üzerine yazılsın mı?")
        kaydet(ppm, ornek)
        if sec == "fare":
            tikla(c, 100, 155)
        else:
            tus_vur(c, sec)
        satir(2, "Sayfa /ev altına kaydedildi" if sec == "ret" else "Kayıt iptal edildi")


def hedef(c, git, satir, acik, web, yabanci, ornek):
    git("https://dalga39.test/hedef")
    satir(3, "İlk", on=0, arka=0xffffff)
    tus_vur(c, "k", "ctrl")
    satir(2, "Bağlantı panoya kopyalandı")
    tus_vur(c, "l", "ctrl")
    tus_vur(c, "v", "ctrl")
    _, ppm = satir(1, "https://dalga39.test/son", arka=0x285482)
    kaydet(ppm, ornek)
    tus_vur(c, "esc")
    tus_vur(c, "ret", "ctrl")
    satir(3, "Son", on=0, arka=0xffffff)
    tus_vur(c, "left", "alt")
    satir(3, "İlk", on=0, arka=0xffffff)
    assert web.ziyaretler == ["/hedef", "/son", "/hedef"]


def olcek(c, git, satir, acik, web, yabanci, ornek):
    git("https://dalga39.test/olcek")
    for tus, n in [(None, 1), ("equal", 2), ("equal", 3), ("minus", 2), ("0", 1)]:
        if tus:
            tus_vur(c, tus, "ctrl")
        _, ppm = satir(3, "Çay", on=0, arka=0xffffff, olcek=n)
        im = Image.new("RGB", (n*40, n*32), "white")
        yazi(im, 0, 0, "Çay", olcek=n)
        yazi(im, 0, 16*n, "İzmir", olcek=n)
        dogrula(ppm, im, ornek if n == 3 else None)
    assert web.ziyaretler == ["/olcek"]


def sade(c, git, satir, acik, web, yabanci, ornek):
    git("https://dalga39.test/sade")
    satir(3, "Üst", on=0, arka=0xffffff)
    tus_vur(c, "r", "ctrl")
    _, ppm = satir(3, "Yazı", on=0, arka=0xffffff)
    satir(4, "   ", on=0, arka=0xffffff)
    kaydet(ppm, ornek)
    git("https://dalga39.test/son")
    satir(3, "Son", on=0, arka=0xffffff)
    tus_vur(c, "left", "alt")
    satir(3, "Yazı", on=0, arka=0xffffff)
    tus_vur(c, "r", "ctrl")
    satir(3, "Üst", on=0, arka=0xffffff)


def onar(c, git, satir, acik, web, yabanci, ornek):
    git("https://dalga39.test/onar")
    _, ppm = satir(3, "  1. İlk", on=0, arka=0xffffff)
    satir(4, "  2. Son", on=0, arka=0xffffff)
    kaydet(ppm, ornek)


def kodlama(c, git, satir, acik, web, yabanci, ornek):
    for yol, s in [("meta", "İçerik"), ("latin", "Çağrı IĞŞ"), ("bozukutf", "A\ufffdB"),
                   ("diger", "C\ufffdD")]:
        git("https://dalga39.test/"+yol)
        _, ppm = satir(3, s, on=0, arka=0xffffff)
        if yol == "latin":
            kaydet(ppm, ornek)
    satir(2, "Bilinmeyen kodlama")


def yon(c, git, satir, acik, web, yabanci, ornek):
    from bekle import bekle
    from time import monotonic

    def bosalt():
        # DNS ve ilk altı istek sekiz TCP yuvasının yedisini tutabiliyor.
        # Ayrı sınır deneyine geçmeden TIME_WAIT dahil iade tamamlanmalı.
        bekle("T4 TCP yuvalarının iadesi",
              lambda: int.from_bytes(c.mem(c.symbols["ag_tcp_etkin"], 4), "little"),
              lambda n: n == 0, sure=18, aralik=.05, surec=c.p)

    beklenen = []
    for yol, yollar in (("bes", [f"/bes/{i}" for i in range(5)] + ["/son?q"]),
                        ("dongu", [f"/dongu/{i}" for i in range(6)])):
        beklenen.extend(yollar)
        bas = monotonic()
        git("https://dalga39.test/"+yol+"/0")

        # Ekran görüntüsü son yanıt işlenmeden hazır olamaz. Yalnız doğru
        # sıradaki yeni bir konuk isteği bekleme bütçesini yeniler.
        def istekler():
            dizi = web.ziyaretler.copy()
            assert dizi == beklenen[:len(dizi)], (dizi, beklenen)
            return dizi

        bekle("T4 yönlendirme " + yol, istekler, lambda d: d == beklenen,
              ilerleme=len, sure=60, surec=c.p)
        print(f"T4 {yol} altı istek {monotonic()-bas:.2f} sn", flush=True)
        if yol == "bes":
            _, ppm = satir(3, "Bitti", on=0, arka=0xffffff, sure=60)
            kaydet(ppm, ornek)
        else:
            satir(2, "Yönlendirme sınırı aşıldı", sure=60)
        bosalt()
    git("https://dalga39.test/dusur")
    satir(2, "Adres veya yönlendirme geçersiz")
    bosalt()
    assert web.ziyaretler == beklenen + ["/dusur"], web.ziyaretler
    assert not acik.ziyaretler and not yabanci.ziyaretler


def odak(c, git, satir, acik, web, yabanci, ornek):
    git("https://dalga39.test/odak")
    satir(3, "Odak", on=0, arka=0xffffff)
    tus_vur(c, "tab")
    im = Image.new("RGB", (24, 32), "white")
    yazi(im, 0, 0, "Oda")
    yazi(im, 0, 16, "Git", on=255)
    ImageDraw.Draw(im).rectangle((0, 16, 23, 31), outline="#285482")
    from bekle import bekle

    def odakta():
        _, ppm = satir(3, "Odak", on=0, arka=0xffffff)
        with Image.open(ppm) as ekran:
            if ekran.crop((88, 148, 112, 180)).tobytes() == im.tobytes():
                return ppm
        return None

    kaydet(bekle("Bağlantı çerçevesi", odakta, surec=c.p), ornek)
    tus_vur(c, "tab")
    satir(2, "Şekil")
    tus_vur(c, "ret")
    satir(3, "Son", on=0, arka=0xffffff)


def yuzer(c, git, satir, acik, web, yabanci, ornek):
    from dalga61 import desen
    git("https://dalga39.test/yuzer")
    _, ppm = satir(3, "Şekil", on=0, arka=0xffffff, sure=40)
    im = Image.new("RGB", (536, 96), "white")
    resim = desen().resize((48, 32), Image.Resampling.NEAREST)
    im.paste(resim, (0, 16))
    im.paste(resim, (488, 64))
    for i, (x, s) in enumerate([(0, "Şekil"), (48, "Bir"), (48, "İki"), (0, "Üç"), (0, "Son")]):
        yazi(im, x, i*16, s)
    dogrula(ppm, im, ornek)


def gecmis(c, git, satir, acik, web, yabanci, ornek):
    git("https://dalga39.test/son")
    satir(3, "Son", on=0, arka=0xffffff)
    git("https://dalga39.test/gecmis")
    satir(3, "İzmir", on=0, arka=0xffffff)
    tus_vur(c, "h", "ctrl")
    satir(2, "Son ziyaret edilenler")
    satir(3, "https://dalga39.test/gecmis", arka=0x285482)
    _, ppm = satir(4, "https://dalga39.test/son")
    kaydet(ppm, ornek)
    tus_vur(c, "esc")
    tus_vur(c, "f", "ctrl")
    c.input("izmir")
    satir(3, "İzmir", on=0, arka=0xffe38a)
    tus_vur(c, "f3")
    satir(2, "Eşleşme seçildi")
    tus_vur(c, "f", "ctrl")
    satir(1, "İzmir", arka=0x285482)


def ayrinti(c, git, satir, acik, web, yabanci, ornek):
    from dalga43_masaustu import tikla
    git("https://dalga39.test/ayrinti")
    satir(3, "Özet", on=0, arka=0xffffff)
    satir(4, "Son", on=0, arka=0xffffff)
    tus_vur(c, "tab")
    satir(2, "Ayrıntı için Enter veya Boşluk")
    tus_vur(c, "ret")
    _, ppm = satir(4, "İçerik", on=0, arka=0xffffff)
    kaydet(ppm, ornek)
    tus_vur(c, "spc")
    satir(4, "Son", on=0, arka=0xffffff)
    tikla(c, 100, 155)
    satir(4, "İçerik", on=0, arka=0xffffff)


def dene(derleyici, kip, ornek=None):
    with TemporaryDirectory(dir="build", prefix="ok62-") as td:
        sinama = {"ayrinti": ayrinti, "gecmis": gecmis, "yuzer": yuzer, "odak": odak, "yon": yon, "kodlama": kodlama, "onar": onar, "sade": sade, "olcek": olcek, "hedef": hedef, "kayit": kayit, "secim": secim, "gorunum": gorunum, "kod": kod, "liste": liste, "tablo": tablo, "kat": kat}[kip]
        ek = {}
        if kip == "kayit":
            def denetle(fat):
                assert fat.get("/sayfa.txt") == "Bir iki\nŞule".encode(), fat.get("/sayfa.txt").decode(errors="replace")
                assert fat.get("/sayfa.html") == SAYFA["/kayit"].encode(), fat.get("/sayfa.html").decode(errors="replace")

            ek = dict(disk_denetle=denetle, ek_dizinler={"": {"sayfa.txt": b"eski"}})
        kos(Path(td).resolve(), derleyici, Path("test/kullanici/masaustu.kem"), ornek,
            sunucu_sinifi=Sunucu, sinama=sinama, menu=b"okuyucu", **ek)
        print("T4 QEMU", derleyici, kip, "OK", flush=True)


if __name__ == "__main__":
    dene(*sys.argv[1:])
