"""Çalışma anında kurulan metinleri sınamanın kendi hazırlayıcısından al."""
from contextlib import contextmanager
from pathlib import Path
import sys
from unittest.mock import Mock, patch

from kalip import Kalip, oku


@contextmanager
def yollar():
    once = sys.path[:]
    try:
        sys.path.extend(["tests/qemu", "tests/drivers/uart", "tests/drivers/disk",
                         "tests/drivers/ag", "tests/drivers/fs", "tools", "tools/codex", "tests/drivers/gunluk127",
                         "tests/drivers/omur140", "tests/drivers/omur151"])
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
        sondalar(kaydet)
        uygulamalar(kaydet)
        yield from kayitlar


def sondalar(kaydet):
    from envanter import ARM, MASA, arm
    import dalga49_kesinti as fat
    import dalga49_arm_fs as virtio
    import gecikme107 as g
    import ilk108 as ilk
    import dalga101_fp as fp

    def izle(modul, kapi, hedef):
        yol = Path(modul.__file__).resolve().relative_to(Path.cwd()).as_posix()

        def al(s, eski, yeni):
            return kaydet(yol, sys._getframe(1).f_lineno, str(hedef), s, eski, yeni, kapi)
        return al

    # Deneyin yazma ve derleme sınırlarını kapat. Konuk kodu yalnız bellekte oluşur.
    w = Path("build")
    with patch.object(Path, "write_text"), patch("subprocess.Popen", side_effect=RuntimeError("Alt süreç")):
        with patch.object(fat, "yama", izle(fat, "elle", fat.KAYNAK.relative_to(Path.cwd()))):
            fat.konuk_uret(w/"konuk.kem")
        with patch.object(virtio, "yama", izle(virtio, "dalga49-arm-fs", ARM)), patch.object(virtio, "derle"):
            virtio.konuk(w, "", Mock(read_text=Mock(return_value=arm())))
        for ad, kaynak in (("arm", "start_aarch64.S"), ("x86", "start_x86_64.S")):
            al = izle(fp, "calistir_bm_"+ad+"_es101", "boot/"+kaynak)
            with patch.object(fp, "tek", al), patch.object(fp.gb, "kos"):
                fp.baslangic(w, ad, True)

        def gecikme(s, eski, yeni):
            cer = sys._getframe(1)
            hedef = {id(cer.f_locals[k]): p for k, p in
                     (("k", g.CEKIRDEK), ("v", g.VFS)) if k in cer.f_locals}
            return kaydet("tests/qemu/gecikme107.py", cer.f_lineno,
                          str(hedef.get(id(s), cer.f_locals.get("betik", ""))),
                          s, eski, yeni, "calistir_gecikme107")

        with patch.object(g, "degis", gecikme), patch.object(g.subprocess, "run"):
            g.cekirdek(w, "")
        with patch.object(ilk, "degis", izle(ilk, "calistir_ilk108", MASA)):
            ilk.sonda(w)
        with patch.object(ilk, "degis", izle(ilk, "calistir_ilk108", ilk.CEKIRDEK)), patch.object(ilk, "cekirdek_derle"):
            ilk.cekirdek(w, "", oku(ilk.CEKIRDEK))

def uygulamalar(kaydet):
    import hazirla
    import bellek111
    import dosya
    import olay
    import karma
    from kalip import Sinama
    import runpy

    yol = "tests/drivers/gunluk127/konak.py"
    s = Sinama(yol, "calistir_gunluk_konak127")
    konak = runpy.run_path(yol)
    x, = s.cagrilar("replace")
    kaydet(yol, x.lineno, yol, "\\n".join(konak["ornekler"]()), *map(s.hesapla, x.args), s.kapi)

    def degis(s, eski, yeni):
        cer = sys._getframe(1)
        yol = Path(cer.f_code.co_filename).resolve().relative_to(Path.cwd()).as_posix()
        hedef = "test/kullanici/"+ad+".kem"
        if s is bellek111.BOLUM[0] or eski in bellek111.BOLUM[0]:
            hedef = "tests/qemu/bellek111.kem.in"
        elif cer.f_locals.get("m") is s:
            hedef = str(hazirla.ORTAK/("kem_"+cer.f_locals["mod"]+".kem"))
        elif cer.f_locals.get("ek") is s:
            hedef = "tests/drivers/omur151/yenile.kem.in"
        kapi = "calistir_omur140" if "omur140" in yol else "calistir_omur151"
        return kaydet(yol, cer.f_lineno, hedef, s, eski, yeni, kapi)

    w = Path("build")
    with patch.object(Path, "write_text"), patch("subprocess.Popen", side_effect=RuntimeError("Alt süreç")):
        with patch.object(hazirla, "degis", degis):
            for ad in hazirla.ADLAR:
                hazirla.kaynak(w, ad, 100, 10)
        with patch.object(olay, "degis", degis):
            for ad in olay.OLAY:
                olay.kaynak(ad, 100, 10)
        ad = "dosyalar"
        with patch.object(dosya, "degis", degis):
            for panel in (False, True):
                dosya.kaynak(oku("test/kullanici/dosyalar.kem"), 100, 10, panel)
        ad = "masaustu"
        with patch.object(karma, "degis", degis), patch.object(karma.surec_elf, "derle"):
            karma.derle(w, False, ad, 100, 10, False)
