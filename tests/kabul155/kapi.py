"""Depodaki tabloyu, sürüm notlarını ve kabul ölçerinin ayrım gücünü sına."""
from dataclasses import replace
from datetime import date, datetime, timezone
import json
from pathlib import Path
import re
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

KOK = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(KOK / "tools/kabul"))
import durum
import kanit

NOTLAR = KOK / "belgeler/Surum_Notlari_1.0.md"


def notlari_denetle(metin, tarifler):
    maddeler = [s for s in metin.splitlines() if s.strip() and not s.startswith(("#", "|"))]
    if not maddeler:
        raise ValueError("Sürüm notları boş")
    for s in maddeler:
        if not re.search(r"<!-- .*?Kanıt: .+ -->$", s):
            raise ValueError(f"Kanıt yorumu yok {s}")
        adlar = re.findall(r"\bcalistir_\w+", s.partition("<!--")[2])
        if not adlar or not all(tarifler.get(ad) for ad in adlar):
            raise ValueError(f"Kanıt kapısı bulunamadı {s}")
    for ad in ("G159", "G186", "G245"):
        if ad not in metin:
            raise ValueError(f"Sınır kaydı eksik {ad}")
    # Açık G maddelerinin dayandığı sınır değişirse notlar yeniden incelenmeli.
    mat = kanit.oku(KOK / "stdlib/temel/matematik.kem")
    for ad, esik, sonuc in (("fibonacci", 2, "n"), ("faktoriyel", 1, "1")):
        desen = rf"işlev {ad}\(n: tam32\) -> tam32 \{{\s+eğer n < {esik} \{{ ver {sonuc}; \}}"
        if not re.search(desen, mat):
            raise ValueError(f"G186 kaydını güncelle {ad}")
    karma = kanit.oku(KOK / "tools/derleme/uretken_karma.py")
    if "genislik(t) <= TIP_GENISLIGI" not in karma:
        raise ValueError("G159 genişlik sınırını gözden geçir")


class Kabul(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.liste = durum.olcutler(durum.DIZIN / "olcut.tsv")
        cls.tarifler = durum.kapilar()
        cls.not_kapilari = durum.kapilar("test_tumu", "test_dayaniklilik")
        cls.yuzey = durum.Yuzey(KOK)
        cls.head = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=KOK, text=True).strip()
        cls.cli = cls.liste["H1.3"]["kapi"]
        # Beklenen sayı doğrudan senaryo listesinden hesaplanır.
        n = len(json.loads(kanit.oku(KOK / "test/cli_korpus/senaryo.json")))
        cls.ornek = kanit.Kanit(str(date.today()), cls.head, "örnek", f"CLI {n} senaryo, 0 hata", 0)
        cls.belge = kanit.oku(durum.BELGE)
        cls.bolum = durum.markdown(durum.rapor(kayitli=True))

    def sonuc(self, ad="H1.3", k=None, tarifler=None):
        m = self.liste[ad]
        return durum.degerlendir(m, self.tarifler if tarifler is None else tarifler,
                                 {m["kapi"]: k}, {ad: k}, self.yuzey)["durum"]

    def test_kayit(self):
        for m in self.liste.values():
            if m["tur"] == "otomatik" and m["kapi"] != "-":
                self.assertTrue(self.tarifler.get(m["kapi"]), m)
        self.assertEqual(self.sonuc(k=self.ornek), "karşılandı")
        self.assertEqual(self.sonuc("H0.1", self.ornek), "ölçülmüyor")
        notlari_denetle(kanit.oku(NOTLAR), self.not_kapilari)
        durum.belge_denetle(self.belge, self.bolum)

    def test_silinmis_kapi(self):
        eksik = self.tarifler.copy()
        del eksik[self.cli]
        self.assertEqual(self.sonuc(k=self.ornek, tarifler=eksik), "ölçülmüyor")

    def test_takim_disi(self):
        self.assertEqual(self.sonuc(k=self.ornek, tarifler={self.cli: False}), "açık")

    def test_kanit_yok(self):
        self.assertEqual(self.sonuc(), "açık")

    def test_dis_defter_bos(self):
        # Gerçek kanıtlar eklendikten sonra da boş defterin raporunu sına.
        with TemporaryDirectory() as td:
            dizin = Path(td)
            for ad in ("olcut.tsv", "takim.txt", "dis.tsv", "fiziksel.tsv"):
                veri = (durum.DIZIN / ad).read_bytes()
                if ad in ("dis.tsv", "fiziksel.tsv"):
                    veri = veri.splitlines()[0]+b"\n"
                (dizin / ad).write_bytes(veri)
            with patch.object(durum, "DIZIN", dizin), patch.object(durum.dis, "main_gecmisi",
                                                                  return_value=[self.head]):
                rapor = {s["id"]: s for s in durum.rapor(kayitli=True)}
        for ad in ("H1.6", "H1.11", "H1.14", "H5.11", "H8.3"):
            self.assertEqual(rapor[ad]["kayitlar"], [])
            self.assertIn("açık · kayıt bekleniyor", durum.markdown([rapor[ad]]))
        self.assertEqual(rapor["H5.11"]["eksik_birlesmeler"], [self.head])

    def test_commit_yok(self):
        self.assertEqual(self.sonuc(k=replace(self.ornek, commit="")), "açık")

    def test_bilinmeyen_commit(self):
        self.assertEqual(self.sonuc(k=replace(self.ornek, commit="0"*40)), "bayat")

    def test_eski_commit(self):
        # Son dil tanımı değişikliğinin öncesi gerçekten harita yüzeyine dokunur.
        once = subprocess.check_output(["git", "log", "-1", "--format=%P", "--", "belgeler/dil"],
                                         cwd=KOK, text=True).split()
        self.assertTrue(once, "geçmiş eksik")
        self.assertEqual(self.sonuc("H2.1", replace(self.ornek, commit=once[0])), "bayat")

    def test_ek_desen_ve_ilgisiz_dosya(self):
        y = durum.Yuzey(KOK)
        y.kurallar = durum.kurallari_oku("a/*\tcalistir_diger\n+a/b\t" + self.cli)
        y.yerel = ["a/c"]
        self.assertFalse(y.bayat(self.liste["H1.3"], self.head))
        y = durum.Yuzey(KOK)
        y.kurallar = durum.kurallari_oku("a/*\tcalistir_diger\n+a/b\t" + self.cli)
        y.yerel = ["a/b"]
        self.assertEqual(y.bayat(self.liste["H1.3"], self.head), "a/b")

    def test_yanlis_sayi(self):
        yanlis = re.sub(r"\d+ senaryo", "0 senaryo", self.ornek.gunluk)
        self.assertNotEqual(yanlis, self.ornek.gunluk)
        self.assertEqual(self.sonuc(k=replace(self.ornek, gunluk=yanlis)), "açık")

    def test_yanlis_esik(self):
        def kontrol(n):
            s = f"=== anahtar kelime kapısı: {n} sözcüğün tamamı gramerde geçiyor ==="
            return self.sonuc("H2.2", replace(self.ornek, gunluk=s))
        n = kanit.oku(KOK / "belgeler/dil/anahtar.md").count("\n| ") - 1
        self.assertEqual(self.liste["H2.2"]["esik"], "= 46")
        self.assertEqual(kontrol(41), "açık")
        self.assertEqual(kontrol(46), "karşılandı")
        for sayi in (41, 45, 47):
            s = f"=== anahtar kelime kapısı: {sayi} sözcüğün tamamı gramerde geçiyor ==="
            self.assertFalse(kanit.dogrula(self.liste["H2.2"], s))
        m = dict(self.liste["H2.2"], esik=f"= {n}")
        self.assertTrue(kanit.dogrula(m, f"=== anahtar kelime kapısı: {n} sözcüğün tamamı gramerde geçiyor ==="))

    def test_oran_ve_bellek(self):
        s = ("ölçek --llvm 20000/5000: 4.50 (tavan 4.5; 4.5/1 sn CPU)\n"
             "ölçek --check 20000/5000: 4.49 (tavan 4.5; 4.49/1 sn CPU)\n"
             "kabuk --llvm rss_kib 156250 (tohum 111222)\nDERLEME OK build/derleme_olcum.json")
        # 160 MB = 160 * 10**6 // 1024 KiB.
        for ad, eski, yeni in (("H0.5", "4.50", "4.51"), ("H0.5", "--llvm", "--check"),
                               ("H1.13", "156250", "156251")):
            self.assertEqual(self.sonuc(ad, replace(self.ornek, gunluk=s)), "karşılandı")
            self.assertEqual(self.sonuc(ad, replace(self.ornek, gunluk=s.replace(eski, yeni))), "açık")

    def test_gunluk(self):
        for son in ("🔴 kapı", "make: *** [Makefile:1: calistir_x] Error 1", "ATLANDI (QEMU yok): x", self.ornek.gunluk):
            with self.subTest(son=son):
                k = replace(self.ornek, gunluk=self.ornek.gunluk+"\n"+son)
                self.assertEqual(self.sonuc(k=k), "açık")

    def test_kullanici_karari(self):
        for ad in ("H5.5", "H6.3", "H7.1"):
            self.assertEqual(self.sonuc(ad, self.ornek), "kullanıcı kararı")

    def test_sanal_ve_fiziksel(self):
        m = self.liste["H7.3"]
        satir = durum.degerlendir(m, self.tarifler, {m["kapi"]: self.ornek}, {}, self.yuzey)
        self.assertEqual(satir["durum"], "açık")
        iz = replace(self.ornek, gunluk="Ürün yeşil, bariyer sabotajı kırmızı.")
        self.assertEqual(self.sonuc("H7.3", iz), "karşılandı")
        self.assertEqual(self.sonuc("H7.3", replace(iz, kod=-1)), "açık")
        self.assertEqual(self.sonuc("H7.3", replace(iz, kod=1)), "açık")

    def test_zaman_ve_gunluk(self):
        with TemporaryDirectory() as d:
            iz = Path(d) / "zaman.tsv"
            log = Path(d) / (self.cli+".log")
            now = datetime.now(timezone.utc)
            bas = int(now.timestamp())
            satir = f"{self.cli}\t{bas}\t{bas+1}\t0"
            iz.write_text(satir+"\n", encoding="utf-8", newline="")
            def oku():
                return self.sonuc(k=kanit.otomatik(iz, {self.cli})[self.cli])
            self.assertEqual(oku(), "açık")
            log.write_text(self.ornek.gunluk, encoding="utf-8", newline="")
            self.assertEqual(oku(), "açık")
            metin = f"commit={self.head} tarih={now.date()}\n{self.ornek.gunluk}"
            log.write_text(metin, encoding="utf-8", newline="")
            self.assertEqual(oku(), "karşılandı")
            log.write_text(metin+"\n🔴 x", encoding="utf-8", newline="")
            self.assertEqual(oku(), "açık")
            log.write_text(metin, encoding="utf-8", newline="")
            iz.write_text(satir[:-1]+"7\n"+satir+"\tderleyici\n", encoding="utf-8", newline="")
            self.assertEqual(oku(), "açık")
            iz.write_text(satir+"\tderleyici\n", encoding="utf-8", newline="")
            self.assertEqual(oku(), "karşılandı")
            iz.write_text(satir.replace(str(bas), "nan"), encoding="utf-8", newline="")
            with self.assertRaises(ValueError):
                oku()

    def test_fiziksel_kayit(self):
        with TemporaryDirectory() as d:
            yol = Path(d) / "fiziksel.tsv"
            baslik = "id\ttarih\tcommit\tsonuc\tkaynak\tolcum\n"
            satir = f"H7.3\t{date.today()}\t{self.head}\tgeçti\tkart kaydı\tÜrün yeşil, sabotaj kırmızı.\n"
            yol.write_text(baslik+satir, encoding="utf-8", newline="")
            iz = durum.fiziksel(yol, self.liste)
            self.assertEqual(self.sonuc("H7.3", iz["H7.3"]), "karşılandı")
            for bozuk in (satir*2, satir.replace("H7.3", "H7.1"), satir.replace("geçti", "belki"),
                          satir.replace(self.head, ""), satir.replace("kart kaydı", "")):
                self.assertNotEqual(satir, bozuk)
                yol.write_text(baslik+bozuk, encoding="utf-8", newline="")
                with self.assertRaises(ValueError):
                    durum.fiziksel(yol, self.liste)

    def test_olcut_kaynagi(self):
        with TemporaryDirectory() as d:
            yol = Path(d) / "olcut.tsv"
            s = kanit.oku(durum.DIZIN / "olcut.tsv")
            for bozuk in (s.replace("H0.2", "H0.1"), s.replace("otomatik", "otomati", 1),
                          s.replace("H7.", "H9."), s.replace("kullanıcı kararı", "geçti", 1)):
                self.assertNotEqual(s, bozuk)
                yol.write_text(bozuk, encoding="utf-8", newline="")
                with self.assertRaises(ValueError):
                    durum.olcutler(yol)

    def test_ham_takim(self):
        with TemporaryDirectory() as d:
            yol = Path(d) / "make.log"
            iz = Path(d) / "zaman.ham.tsv"
            now = datetime.now(timezone.utc)
            t = int(now.timestamp())
            iz.write_text(f"{self.cli}\t{t}\t{t+1}\t0\n", encoding="utf-8", newline="")
            s = f"commit={self.head} tarih={now.date()}\n{self.ornek.gunluk}"
            yol.write_text(s, encoding="utf-8", newline="")
            for girdi in (yol, iz):
                self.assertEqual(self.sonuc(k=kanit.otomatik(girdi, {self.cli})[self.cli]), "karşılandı")
            yol.write_text(s+"\nATLANDI (QEMU yok): x", encoding="utf-8", newline="")
            self.assertEqual(self.sonuc(k=kanit.otomatik(yol, {self.cli})[self.cli]), "açık")

    def test_takim_cift(self):
        with TemporaryDirectory() as d:
            yol = Path(d) / "takim.txt"
            kayit = f"KAPI {self.cli} rc=0\n{self.ornek.gunluk}\n"
            ust = f"commit={self.head} tarih={date.today()}\n"
            yol.write_text(ust+kayit, encoding="utf-8", newline="")
            self.assertEqual(self.sonuc(k=kanit.takim(yol)[self.cli]), "karşılandı")
            yol.write_text(ust+kayit*2, encoding="utf-8", newline="")
            with self.assertRaisesRegex(ValueError, "yinelenen"):
                kanit.takim(yol)

    def test_elle_tablo(self):
        bozuk = self.belge.replace("| H0.1 |", "| H0.0 |", 1)
        self.assertNotEqual(bozuk, self.belge)
        with self.assertRaisesRegex(ValueError, "tablo"):
            durum.belge_denetle(bozuk, self.bolum)

    def test_kanitsiz_not(self):
        metin = kanit.oku(NOTLAR)
        for bozuk in (metin.replace("Kanıt:", "Etiket:", 1),
                      metin.replace("calistir_kilavuz", "calistir_yok155")):
            self.assertNotEqual(metin, bozuk)
            with self.assertRaisesRegex(ValueError, "Kanıt"):
                notlari_denetle(bozuk, self.not_kapilari)


if __name__ == "__main__":
    if not unittest.main(verbosity=2, exit=False).result.wasSuccessful():
        raise SystemExit(1)
    print("KABUL155 OK")
