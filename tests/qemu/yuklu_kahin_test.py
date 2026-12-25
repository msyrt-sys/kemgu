"""Yük altındaki zaman aşımı ve doğruluk hatasını farklı işler."""
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from tempfile import TemporaryDirectory
from threading import Event
from unittest.mock import patch
import os
import pickle
import sys
import unittest

from bekle import BeklemeAsimi, tam_seri
from yuklu_kahin import yeniden_olc


class YukluKahinTest(unittest.TestCase):
    def test_surecler_arasi_tani(self):
        once = BeklemeAsimi("tuş", 8, None, "boş")
        sonra = pickle.loads(pickle.dumps(once))
        self.assertEqual((str(sonra), sonra.ad, sonra.kod), (str(once), once.ad, once.kod))

    @unittest.skipUnless(sys.platform == "linux", "inotify gerektirir")
    def test_parcali_seri_bildirimi(self):
        with TemporaryDirectory(dir="build") as dizin, ThreadPoolExecutor(1) as havuz:
            yol = Path(dizin)/"seri"
            yol.write_bytes(b"A")
            ilk, ikinci = Event(), Event()

            def yaz():
                with yol.open("ab", buffering=0) as f:
                    self.assertTrue(ilk.wait(5))
                    f.write(b"B")
                    self.assertTrue(ikinci.wait(5))
                    f.write(b"C")

            def oku():
                b = yol.read_bytes()
                if b == b"A":
                    ilk.set()
                elif b == b"AB":
                    ikinci.set()
                return b

            # Bildirim kaçarsa uykuya düşmek ya da erken başarı vermek hatadır.
            with patch("bekle.time.sleep", side_effect=AssertionError("Yoklamaya düştü")), \
                    patch("bekle.os.read", wraps=os.read) as bildirim:
                islem = havuz.submit(yaz)
                self.assertEqual(tam_seri("UART", oku, b"ABC", None, 5, seri=yol), b"ABC")
                islem.result()
                self.assertGreaterEqual(bildirim.call_count, 2)
                with self.assertRaisesRegex(AssertionError, "seri uyuşmadı"):
                    tam_seri("UART", oku, b"ABD", None, 5, seri=yol)
                with self.assertRaises(BeklemeAsimi):
                    tam_seri("UART", oku, b"ABCD", None, .05, seri=yol)

    def test_karar(self):
        for hiz in ("tcg", "kvm"):
            for yuk, sessiz, ilk, sonuc in (
                (.8, True, BeklemeAsimi("tuş", 8, None, "boş"), "geçti"),
                (.8, False, BeklemeAsimi("tuş", 8, None, "boş"), "asım"),
                (.05, True, BeklemeAsimi("tuş", 8, None, "boş"), "asım"),
                (.8, True, BeklemeAsimi("tuş", 8, 1, "boş"), "asım"),
                (.8, True, AssertionError("veri uyuşmuyor"), "asım"),
            ):
                cagri = []

                def dene():
                    raise ilk

                def yeniden():
                    cagri.append("tekrar")
                    return "geçti"

                def sessizi_bekle(olc, **_):
                    self.assertEqual(olc(), yuk)
                    return sessiz

                ayar = {"hiz": hiz, "olc": lambda _cpu, _sn: yuk,
                        "sessiz": sessizi_bekle, "yaz": lambda *_a, **_k: None}

                def uygun(h):
                    return isinstance(h, BeklemeAsimi) and h.kod is None

                if sonuc == "geçti":
                    self.assertEqual(yeniden_olc(dene, yeniden, uygun, **ayar), sonuc)
                    self.assertEqual(cagri, ["tekrar"])
                else:
                    with self.assertRaises(type(ilk)):
                        yeniden_olc(dene, yeniden, uygun, **ayar)
                    self.assertEqual(cagri, [])


if __name__ == "__main__":
    unittest.main()
