"""Çevrimdışı kabul kaydının olumlu ve olumsuz örnekleri."""
from datetime import date
from pathlib import Path
import sys
import unittest

KOK = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(KOK / "tools/kabul"))
import durum
import dis_kayit as dis
import kayit


class Defter(unittest.TestCase):
    def setUp(self):
        self.tam = dis.git("rev-parse", "HEAD")
        self.s = dict(id="H1.6", tarih=str(date.today()), commit=self.tam, sonuc="geçti",
                      kanal="G6-tam", kaynak="takim.log:2", kosu="g6-123", sha256="a"*64)

    def test_commit(self):
        self.assertEqual(kayit.commit(self.tam[:12]), self.tam)
        for deger in ("", "HEAD", "0"*40, self.tam[:6]):
            with self.subTest(deger=deger), self.assertRaisesRegex(ValueError, "commit"):
                kayit.denetle([dict(self.s, commit=deger)], [])

    def test_alanlar(self):
        kayit.denetle([self.s], [])
        for alan in (dict(kosu=""), dict(sha256="a"*63), dict(tarih="2999-01-01"), dict(sonuc="")):
            with self.subTest(alan=alan), self.assertRaises(ValueError):
                kayit.denetle([dict(self.s, **alan)], [])
        with self.assertRaisesRegex(ValueError, "yinelenen"):
            kayit.denetle([self.s, self.s], [])

    def test_kilavuz(self):
        s = dict(self.s, id="H8.3", kaynak="kitap@"+self.s["sha256"]+":5", olcum=kayit.KILAVUZ)
        kayit.denetle([self.s], [s])
        for alan in (dict(kaynak="kitap:5"), dict(olcum="PXE=KABUK_HAZIR"),
                     dict(kaynak=s["kaynak"].replace("kitap", self.s["kosu"]))):
            with self.assertRaises(ValueError):
                kayit.denetle([self.s], [dict(s, **alan)])


if __name__ == "__main__":
    if not unittest.main(verbosity=2, exit=False).result.wasSuccessful():
        raise SystemExit(1)
    print("KANIT161 OK")
