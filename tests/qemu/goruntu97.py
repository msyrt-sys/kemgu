"""Kılavuzun küçük pencere kesitlerini QEMU'nun gerçek RAMFB çıktısıyla karşılaştır."""
import gorunum139
import argparse
from functools import partial
from pathlib import Path
import ramfb_eski
from tempfile import TemporaryDirectory

from PIL import Image
from arm_kabuk_parite import ISTEM
from arm_ramfb_kahin import kabuk_ac
from bekle import bekle
from dalga31_arm_kullanici_kahin import kayit, parola_yurut
from dalga43_arm import EK, tus, piksel_kahini
from masa_eslik import arama_kontrol
from masa_ozet import arm_hazir
from masa_temel import duvar_ornekleri, resim_denetle

KOK = Path("belgeler/kullanici/ekran")
KILAVUZ = Path("belgeler/KEMGU_OS_Kullanici_Kilavuzu.md")


def sabit_alan(im, ad):
    if ad != "gorev":
        return im.tobytes()
    # Çekirdek boyuna bağlı tek değer Bellek satırındaki on basamak.
    # Satır başlığı, etkin sekme ve tüm diğer pikseller karşılaştırılır.
    return b"".join(im.crop(kutu).tobytes() for kutu in (
        (0, 0, im.width, 28), (0, 28, 64, 44), (144, 28, im.width, 44),
        (0, 44, im.width, im.height)))


def kos(w, yaz=False):
    ornek = duvar_ornekleri()[0]
    dosya = {"sistem": {"kullanicilar": kayit("yon", 1001, 0, "yonparola")},
             "ayarlar": {"sistem.cfg": b"ekran=1024x768\nklavye=us\n"},
             "": {"a-rapor.txt": "Bugün hava açık.".encode(), "resim.png": ornek[1]}}
    with kabuk_ac(w / "vm", ramfb_eski.imaj().resolve(), True,
                  dosyalar=dosya, ek=EK) as (c, q, _):
        parola_yurut(c, "giris yon", "yonparola", b"GIRIS yon\n")
        c.yaz(b"baslat masaustu oturum\n")
        if arm_hazir(c)[0] != b"MASAUSTU HAZIR 1024x768":
            raise ValueError("Beklenmeyen masaüstü boyutu")
        kare, hucre = piksel_kahini(w, c, q)
        bas = partial(tus, q)

        def kesit(ad, x, y, gen, yuk):
            genislik, yukseklik, piksel = kare()
            im = Image.frombytes("RGB", (genislik, yukseklik), piksel).crop((x, y, x+gen, y+yuk))
            p = KOK / (ad + ".png")
            if yaz:
                KOK.mkdir(parents=True, exist_ok=True)
                im.save(p, optimize=True)
            else:
                with Image.open(p) as beklenen:
                    if beklenen.size != im.size or sabit_alan(beklenen.convert("RGB"), ad) != sabit_alan(im, ad):
                        raise ValueError(f"Bayat pencere görüntüsü: {p}")
                if f"](kullanici/ekran/{p.name})" not in KILAVUZ.read_text(encoding="utf-8"):
                    raise ValueError(f"Kılavuzda görüntü yok: {p}")
            print(f"RAMFB {p.name} {gen}×{yuk}", flush=True)

        def ara(ad, dosya):
            bas("f", "ctrl")
            hucre(104, 108, "Ara ")
            for i, harf in enumerate(ad, 1):
                bas(harf)
                hucre(104, 108, "Ara " + ad[:i])
            bas("ret")
            arama_kontrol(hucre, "aarch64", ad, dosya)
            bas("ret")

        vurgu = gorunum139.PNC_ODAK
        hucre(200, 132, "Terminal", arka=vurgu)
        for i, harf in enumerate("echo kemgu", 1):
            bas("spc" if harf == " " else harf)
            hucre(200, 172, "echo kemgu"[:i])
        bas("ret")
        hucre(200, 188, "kemgu")
        kesit("terminal", 192, 128, 272, 112)
        bas("f2")
        hucre(104, 68, "Dosyalar", arka=vurgu)
        hucre(104, 220, "resim.png")
        kesit("dosyalar", 96, 64, 560, 208)
        ara("rapor", "a-rapor.txt")
        hucre(120, 76, "Düzenle", arka=vurgu)
        hucre(120, 100, "Bugün hava açık.")
        hucre(120, 116, "Ctrl+S Kaydet", arka=gorunum139.PANEL)
        kesit("duzenle", 112, 72, 560, 128)
        bas("f4", "alt")
        hucre(104, 68, "Dosyalar", arka=vurgu)
        ara("resim", "resim.png")
        hucre(120, 76, "Görüntüleyici", arka=vurgu)
        son = 3 * (403 * 1024 + 663)
        bekle("PNG hazır", lambda: kare()[2][son:son+3], lambda v: v == ornek[2][-1][-1], surec=c.surec)
        resim_denetle(kare()[2], "aarch64")
        kesit("goruntuleyici", 112, 72, 560, 344)
        bas("f4", "alt")
        hucre(104, 68, "Dosyalar", arka=vurgu)
        bas("f4", "alt")
        bas("f1")
        hucre(104, 68, "Ayarlar", arka=vurgu)
        hucre(104, 92, "Yazı 1", arka=gorunum139.PANEL)
        hucre(104, 204, "RAMFB 1024x768")
        kesit("ayarlar", 96, 64, 560, 208)
        bas("f4", "alt")
        bas("f4")
        hucre(104, 68, "Görev yöneticisi", arka=vurgu)
        hucre(104, 92, "Bellek ")
        hucre(104, 108, "Serbest ")
        bas("f2")
        hucre(104, 108, "Ağ bayt ")
        kesit("gorev", 96, 64, 560, 208)
        c.yaz(b"q")
        c.bekle(ISTEM)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--yaz", action="store_true")
    with TemporaryDirectory(dir="build") as td:
        kos(Path(td), p.parse_args().yaz)
