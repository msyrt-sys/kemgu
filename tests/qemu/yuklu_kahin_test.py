"""Yük altındaki zaman aşımı ve doğruluk hatasını farklı işler."""
import pickle
import unittest

from bekle import BeklemeAsimi
from yuklu_kahin import yeniden_olc


class YukluKahinTest(unittest.TestCase):
    def test_surecler_arasi_tani(self):
        once = BeklemeAsimi("tuş", 8, None, "boş")
        sonra = pickle.loads(pickle.dumps(once))
        self.assertEqual((str(sonra), sonra.ad, sonra.kod), (str(once), once.ad, once.kod))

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
