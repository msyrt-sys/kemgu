"""G302: ders, sık rastlanan ve örneklerin gerçekten ürettiği 15 ayrı tanıyı öğretir."""
from collections import Counter
from pathlib import Path
import re
import sys
import unittest

sys.path.insert(0, "tools/belge")
import ornek_test


class Siklik(unittest.TestCase):
    def setUp(self):
        self.ders = Path("belgeler/kitap/15-hatalar.md").read_text(encoding="utf-8")
        self.kodlar = re.findall(r"^## (\w+) · ", self.ders, re.M)
        self.say = Counter({k: 25 for k in self.kodlar})
        self.denetle = ornek_test.Belge().sik_tanilar

    def test_sira_degisebilir(self):
        self.say.update({f"YEN{i:03}": 26 for i in range(25)})
        self.assertTrue(set(self.kodlar).isdisjoint(dict(self.say.most_common(20))))
        self.denetle(self.ders, self.say)

    def test_esik(self):
        self.denetle(self.ders, self.say)
        self.say[self.kodlar[0]] -= 1
        with self.assertRaisesRegex(AssertionError, self.kodlar[0]):
            self.denetle(self.ders, self.say)

    def test_yinelenen_baslik(self):
        with self.assertRaises(AssertionError):
            self.denetle(self.ders.replace(self.kodlar[1], self.kodlar[0]), self.say)

    def test_yanlis_ret(self):
        eski, yeni = self.kodlar[:2]
        with self.assertRaises(AssertionError):
            self.denetle(self.ders.replace("<!-- ret "+eski, "<!-- ret "+yeni), self.say)
