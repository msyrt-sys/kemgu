"""Kabul raporunun kaynak ve günlük bozma sınamaları."""
from copy import deepcopy
from dataclasses import replace
from datetime import date
from unittest.mock import Mock, patch
import json
from pathlib import Path
import sys
import unittest

KOK = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(KOK / "tools/kabul"))
import durum
from durum import c_son, dis, dil_kaniti as dil


def ornek_c(t=c_son.TABAN):
    return dict(makine=t["makine"], sinif=t["sinif"], taban=c_son.kimlik(t),
                **{kip: deepcopy(t[kip]) for kip in c_son.KIPLER})


def c_gunluk(veri):
    return c_son.ON_EK + json.dumps(veri) + "\nC-SON-SERT 4/4\nDERLEME OK build/derleme_olcum.json"


class Oran(unittest.TestCase):
    def test_dort_sert_sinir(self):
        # Tam tavan = taban * yüzde // 100. CPU en küçük, RSS en büyük.
        for ad, (_, b, t) in c_son.oranlar(ornek_c()).items():
            with self.subTest(ad=ad):
                i = c_son.MADDELER.index(ad)
                veri = ornek_c()
                for ek in (0, 1):
                    for cift in veri[c_son.KIPLER[i//2]]:
                        cift[i%2] = b*t//100 + ek
                    self.assertEqual(c_son.asimlar(c_son.oranlar(veri)), [ad] if ek else [])
                    for m in (ad, "H0.6"):
                        self.assertEqual(c_son.karar(m, c_gunluk(veri))[0], "açık" if ek else "karşılandı")
        self.assertEqual(c_son.karar("H0.6", c_gunluk(ornek_c()).replace("4/4", "3/4"))[0], "açık")

    def test_iki_kat(self):
        v = ornek_c()
        for ek in (0, 1):
            for cift in v["llvm"]:
                cift[0] = 2*c_son.ozet(c_son.TABAN["llvm"])[0]+ek
            self.assertEqual(c_son.karar("H1.12", c_gunluk(v))[0], "açık" if ek else "karşılandı")
            self.assertEqual(c_son.karar("H0.1", c_gunluk(v))[0], "açık")

    def test_yabanci_ve_eksik(self):
        v = ornek_c()
        for alan, yeni in (("makine", "x86_64"), ("sinif", "github-hosted"), ("taban", "eski"),
                           ("check", []), ("llvm", [[0, 1]]*7), ("llvm", [[True, 1]]*7)):
            s = c_gunluk(dict(v, **{alan: yeni}))
            self.assertEqual(c_son.karar("H0.1", s)[0], "ölçülmüyor")
        self.assertEqual(c_son.karar("H0.1", (c_gunluk(v)+"\n")*2)[0], "ölçülmüyor")
        t = dict(c_son.TABAN, sinif="github-hosted")
        self.assertEqual(c_son.oranlar(ornek_c(t), t)["H0.3"][2], 125)


class Dil(unittest.TestCase):
    def test_dokuz_bag(self):
        tanim = dil.oku(dil.TANIM)
        g = dil.satirlar("test/garanti/beklenen.tsv")
        i = dil.satirlar("test/inceleme/beklenen.tsv")
        bag, _, _ = dil.envanter(tanim, g, i)
        self.assertEqual(len(bag), 9)
        for ad, satir in bag.items():
            with self.subTest(ad=ad):
                # Beklenen tanıyı, kabul sonucunu veya panik çıkışını tek tek boz.
                kopya = deepcopy(i)
                kayit, = [x for x in kopya if x[0] == satir["inceleme"]]
                kayit[2] = "0"
                self.assertNotEqual(kopya, i)
                with self.assertRaisesRegex(ValueError, ad):
                    dil.envanter(tanim, g, kopya)
        with self.assertRaisesRegex(ValueError, "DRF"):
            dil.envanter(tanim, [s for s in g if s[1] != "D ref"], i)
        with self.assertRaisesRegex(ValueError, "cümlesi"):
            dil.envanter(tanim.replace("bir kez tüketilir.", "iki kez tüketilir."), g, i)
        # Tek olumlu örneği kaldır, cümlelerin karması aynı kalsın.
        ornek = next(m for m in dil.dilkural129.ORNEK.finditer(tanim) if m[1] is not None)
        with self.assertRaisesRegex(ValueError, "örnek"):
            dil.envanter(tanim[:ornek.start()] + tanim[ornek.end():], g, i)

    def test_g_durumu(self):
        s = ["- [ ] G1 (SESSİZ YANLIŞ)", "- [ ] G2 (YANLIŞ RET)",
             "- [~] G3 (VERİ YARIŞI)", "- [ ] G4 (yanlış kabul)",
             "- [x] (✓ D-1, kalan G3) G1 (SESSİZ YANLIŞ)", "- 2026 G5 SESSİZ YANLIŞ"]
        self.assertEqual([x.split()[0] for x in dil.sessiz(dil.aciklar(s))], ["G3", "G4"])
        self.assertEqual(len(dil.sessiz(dil.aciklar(s[:4]))), 3)

    def test_taslak(self):
        tanim = ("## Açık dil kararları\n| D8e | 1.0 dışında |\n## 1.x uyumluluk sözü\n"
                 "1.x derleyicisinde de derlenir. Tanımlı sonuçlar ve yan etkiler korunur.")
        surum = "1.x'te de derlenecek"
        self.assertFalse(dil.uyum(tanim, surum, {}))
        self.assertTrue(dil.uyum(tanim, surum+" taslak", {}))
        self.assertTrue(dil.uyum(tanim.replace("1.0 dışında", "belirsiz"), surum, {}))
        self.assertIn("G62", dil.uyum(tanim, surum, {"G62": ""}))

    def test_sozcukler(self):
        self.assertEqual(len(dil.ESKI), 41)
        self.assertEqual(dil.sozcuk_farki(), "46 sözcük, eski sayımın kaçırdıkları "
                         "genel, küresel, satıriçi_asm, çeşit, çıplak")
        with patch.object(dil, "anahtarlar", return_value=[("uydurma", "BOŞ")]):
            with self.assertRaisesRegex(ValueError, "dizini"):
                dil.sozcuk_farki()

    def test_hiz(self):
        kaynak = dil.oku(KOK/"CLAUDE.md")
        self.assertTrue(dil.hiz(kaynak))
        for once in ("D-780", "varsayılan açık", "arka plan GC'si", "--tahliye-yok"):
            self.assertFalse(dil.hiz(kaynak.replace(once, "XXX")))


class Dis(unittest.TestCase):
    def setUp(self):
        self.w = dict(id="H1.14", tarih=str(date.today()), commit="a"*40,
                      kanal="windows-tohum", kaynak="123/1", sonuc="geçti")
        self.l = dict(self.w, kanal="linux-tohum", kaynak="123/2")

    def test_iki_ci(self):
        def kod(*satirlar):
            return dis.kayitlar(satirlar)["H1.14"].kod
        self.assertEqual(kod(self.w, self.l), 0)
        self.assertEqual(kod(self.l), 1)
        self.assertEqual(kod(self.w, dict(self.l, commit="b"*40)), 1)
        self.assertEqual(kod(self.w, dict(self.l, sonuc="kaldı")), 1)
        for bozuk in (self.w, dict(self.l, kaynak="123/1"), dict(self.l, kaynak="sözlü"),
                      dict(self.l, kanal="linux"), dict(self.l, tarih="2999-01-01")):
            with self.assertRaises(ValueError):
                kod(self.w, bozuk)

    def test_etiket(self):
        etiket = dict(self.w, id="H1.11", kanal="etiket", kaynak="c-kahin-son",
                      commit=c_son.TABAN["derleyici"])
        with patch.object(dis, "git", return_value=etiket["commit"]):
            self.assertEqual(dis.kayitlar([etiket])["H1.11"].kod, 0)
            with self.assertRaises(ValueError):
                dis.kayitlar([dict(etiket, kaynak="main")])
        with patch.object(dis, "git", return_value="a"*40):
            self.assertEqual(dis.kayitlar([etiket])["H1.11"].kod, 1)

    def test_birlesme_araligi(self):
        dizi = [dict(self.w, id="H5.11", kanal="main-otomatik-G6", commit=str(n)*40,
                     kaynak=f"otomatik.log:{n}") for n in range(1, 4)]
        gecmis = [s["commit"] for s in dizi[::-1]]
        self.assertFalse(dis.birlesmeler(dizi, gecmis))
        self.assertTrue(dis.birlesmeler(dizi[::2], gecmis))
        self.assertTrue(dis.birlesmeler(dizi[:-1], gecmis))
        self.assertTrue(dis.birlesmeler(dizi[1:], gecmis))
        dizi[1]["sonuc"] = "kaldı"
        self.assertTrue(dis.birlesmeler(dizi, gecmis))

    def test_fiziksel(self):
        liste = durum.olcutler(durum.DIZIN/"olcut.tsv")
        yuzey = Mock()
        yuzey.bayat.return_value = ""
        def dene(k):
            return durum.degerlendir(liste["H8.3"], {}, {}, {"H8.3": k}, yuzey)["durum"]
        iz = durum.Kanit(self.w["tarih"], self.w["commit"], "donanim.log:5",
                         "PXE=KABUK_HAZIR USB=KABUK_HAZIR", 0)
        self.assertEqual(dene(iz), "karşılandı")
        self.assertEqual(dene(replace(iz, kaynak="donanim.log")), "açık")
        self.assertEqual(dene(replace(iz, gunluk="PXE=KABUK_HAZIR")), "açık")
        for ad in dis.BEKLENEN:
            s = durum.degerlendir(liste[ad], {}, {}, {}, yuzey)
            self.assertEqual((s["durum"], s["neden"]), ("ölçülmüyor", dis.BEKLENEN[ad]))


if __name__ == "__main__":
    unittest.main(verbosity=2)
