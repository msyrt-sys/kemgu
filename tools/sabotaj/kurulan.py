"""Çalışma anında kurulan metinleri sınamanın kendi hazırlayıcısından al."""
from contextlib import contextmanager
from pathlib import Path
import sys
from unittest.mock import patch

from kalip import Kalip, oku


@contextmanager
def yollar():
    once = sys.path[:]
    try:
        sys.path.extend(["tests/qemu", "tests/drivers/uart", "tests/drivers/disk",
                         "tests/drivers/ag", "tools", "tools/codex", "tests/drivers/gunluk127"])
        yield
    finally:
        sys.path[:] = once


def kurulanlar():
    # Yalnız bellek içindeki metni kaydet. Sonraki yama bir öncekinin
    # ürettiği satırı hedefleyebilir, her adımı kendi girdisiyle sınamak gerekir.
    with yollar():
        import dalga101
        import gorev_bellek_kahin as gb
        import onarim
        import cizim135
        import ekran135

        kayitlar = {}
        def kaydet(dosya, satir, hedef, s, eski, yeni, kapi):
            p = Kalip(dosya, satir, hedef, eski, yeni, kapi, bolum="hazırlanmış")
            if s.count(eski) != p.adet or eski == yeni:
                raise ValueError(f"{dosya}:{satir} {hedef}: {eski!r} → {s.count(eski)}")
            kayitlar[p] = None
            return str.replace(s, eski, yeni)

        for ad in ("arm", "x86"):
            hedef = "build/" + gb.HEDEF[ad][0]
            def tek(s, eski, yeni):
                return kaydet("tests/qemu/dalga101.py", sys._getframe(1).f_lineno, hedef,
                              s, eski, yeni, "elle→calistir_bm_"+ad+"_es101")

            class Hazir(Exception):
                pass

            def deney(mimari, dosya, duzenle, **ayar):
                ek = oku("tests/qemu/gorev_bellek_konuk.kem").split("// --- METIN ---")[0]
                duzenle(gb.cekirdek_kaynagi(mimari)+ek+oku(f"tests/qemu/dalga101_{dosya}.kem"))
                raise Hazir

            # Deney sınırında dur. Derleyiciye veya konuğa hiç geçme.
            with patch.object(dalga101, "deney", deney), patch.object(dalga101, "tek", tek):
                for islem, args, secim in [
                    (dalga101.yigin, (), True), (dalga101.omur, (100,), True),
                    (dalga101.kanal, (2, 2), "sira"), (dalga101.kanal, (2, 2), True),
                    (dalga101.kanal, (2, 2), "maske")]:
                    for yerlesik in ([False, True] if secim == "maske" else [False]):
                        try:
                            islem(ad, *args, sabotaj=secim, **({"yerlesik": True} if yerlesik else {}))
                        except Hazir:
                            continue
                        raise ValueError("Dalga 101 metni oluşmadı")

        class Metin(str):
            def replace(self, eski, yeni):
                return Metin(kaydet("tests/qemu/cizim135.py", sys._getframe(2).f_lineno,
                                    str(ekran135.KAYNAK), self, eski, yeni, "olc_masa135"))

        with patch.object(cizim135, "KAYNAK") as p:
            p.read_text.return_value = Metin(oku(ekran135.KAYNAK))
            for hizli in (False, True):
                for oturum in (False, True):
                    cizim135.kaynak(hizli, oturum)
        def ekle(s, yer, ek):
            return kaydet("tests/qemu/ekran135.py", sys._getframe(1).f_lineno,
                          str(ekran135.KAYNAK), s, yer, ek+yer, "calistir_masa135")
        with patch.object(ekran135, "ekle", ekle):
            ekran135.kaynak(oku(ekran135.KAYNAK))

        # Üretilen düğme başlıkları tek bir kaynak satırında bulunmayabilir.
        from kalip import Sinama
        s = Sinama("tests/drivers/gunluk127/onarim.py", "calistir_gunluk_konak127")
        govde = onarim.bozma_govdesi()[0]
        for x in s.tablo("BOZ"):
            kaydet(s.yol, x.lineno, str(onarim.KAYNAK), govde, *s.hesapla(x), s.kapi)
        yield from kayitlar
