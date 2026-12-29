"""Kabul raporunun kaynak ve günlük bozma sınamaları."""
from copy import deepcopy
import json
from pathlib import Path
import sys
import unittest

KOK = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(KOK / "tools/kabul"))
import durum
from durum import c_son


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


if __name__ == "__main__":
    unittest.main(verbosity=2)
