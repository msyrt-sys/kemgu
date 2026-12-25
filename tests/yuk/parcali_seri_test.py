"""Yavaş seri hatta satır sonu gelmeden sayı okuma ve dolu tuş kuyruğuna yazma."""
from collections import deque
from pathlib import Path
import sys
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "tests/qemu"))
from bekle import BeklemeAsimi, bekle
from klavye16_kahin import ps2_say
from psf_kahin import ekran_metni, kabuk_goruntu
from smp_kahin import ipi_ozeti, kilit_ozeti
from tus import Vurucu


class ParcaliSeri(unittest.TestCase):
    def sina(self, coz, satir, beklenen):
        onceki = b"KABUK_HAZIR\n"
        for son in range(len(satir)):
            self.assertFalse(coz(onceki+satir[:son]), satir[:son])
        # Her yoklamada bir bayt büyüyen dosya gibi oku.
        boy = iter(range(len(satir)+len(onceki)+1))
        with patch("bekle.time.sleep"):
            self.assertEqual(bekle("parçalı satır", lambda: coz((onceki+satir)[:next(boy)])), beklenen)
        self.assertEqual(coz(onceki+satir+b"SONRAKI 12"), beklenen)

    def test_ps2_say(self):
        self.sina(ps2_say, b"PS2_SAY 1023 0 577\n", (1023, 0, 577))

    def test_smp_kilit(self):
        self.sina(kilit_ozeti, b"SMP_KILIT 1a2b000 4 9c40\n", (0x1a2b000, 4, 0x9c40))

    def test_smp_ipi(self):
        self.sina(ipi_ozeti, b"SMP_IPI 1a2b000 10\n", [(0x1a2b000, 16)])


class Klavye:
    """16 olay tutan aygıt ve her `yavas` okumada bir rapor tüketen konuk."""
    def __init__(self, yavas):
        self.yavas, self.kuyruk = yavas, deque()
        self.okuma = self.sayac = self.dusen = self.tik = 0

    def komut(self, ad, arg):
        assert ad == "send-key" and arg["hold-time"] > 0
        tuslar = [t["data"] for t in arg["keys"]]
        for olay in [(t, 1) for t in tuslar]+[(t, 0) for t in reversed(tuslar)]:
            if len(self.kuyruk) == 16:
                self.dusen += 1
            else:
                self.kuyruk.append(olay)

    def isle(self):
        self.okuma += 1
        self.tik += 1
        if self.kuyruk and self.okuma % self.yavas == 0:
            self.kuyruk.popleft()
            self.sayac += 1

    def say(self):
        self.isle()
        return self.sayac


@patch("bekle.time.sleep")
class Tus(unittest.TestCase):
    def test_yavas_konuk(self, _):
        for yavas in (1, 7):
            k = Klavye(yavas)
            v = Vurucu(k.komut, k.say)
            for ad in "catmerhabatxt":
                v.vur(ad)
            v.vur("7", "shift")
            v.vur("ret")
            self.assertEqual((k.dusen, k.sayac), (0, 13*2+4+1))
            self.assertIn("shift+7@", v.ozet())

    def test_tik_yetmez(self, _):
        # Eski bekleme: yalnız iki tik. Aynı yavaş konukta kuyruk taşar.
        k = Klavye(7)
        for ad in "catmerhabatxt":
            k.komut("send-key", {"keys": [{"data": ad}], "hold-time": 2})
            for _ in range(4):
                k.isle()
        self.assertGreater(k.dusen, 0)

    def test_kayip_tani(self, _):
        # Tüketilmeyen tuş, sonraki komutun yanlış yanıtına bırakılmadan bildirilir.
        k = Klavye(1)
        k.kuyruk.extend([("a", 1)]*15)
        k.yavas = 10**9
        v = Vurucu(k.komut, k.say, sure=.01)
        with self.assertRaisesRegex(BeklemeAsimi, "'c' girdisinin tüketilmesi"):
            v.vur("c")
        self.assertRegex(v.ozet(), r"^c@\d+→\?\(0/2\)$")


class Ekran(unittest.TestCase):
    def test_komut_yankisi(self):
        akis = "KEMGU-OS kabuk v0\nHATA bulunamadi\nğüşıöç İ |\n"
        px = b"".join(p.to_bytes(3, "big") for p in kabuk_goruntu(akis, "cat /merhab.txt"))
        self.assertEqual([s.rstrip("\u2588 ") for s in ekran_metni(px, 640, 480)[:4]],
                         [*akis.splitlines(), "> cat /merhab.txt"])


if __name__ == "__main__":
    unittest.main()
