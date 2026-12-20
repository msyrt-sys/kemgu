"""G50 gerçek kayıtlardaki yeniden bölme, sırasız varış ve yinelenen FIN."""
from hashlib import sha256
from pathlib import Path
import sys
from types import SimpleNamespace
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "tests/qemu"))
from ag_tcp_kayip import ES_MAC, MAC, MASKE, sayac_dogrula, tel_sayaci


def paket(mac, sira, veri=b"", bayrak=16):
    kaynak, hedef = (49152, 9001) if mac == MAC else (9001, 49152)
    baslik = bytearray(20)
    baslik[12] = 5 << 4
    return SimpleNamespace(protokol=6, kaynak=mac, kaynak_port=kaynak, hedef_port=hedef,
                           sira=sira & MASKE, bayrak=bayrak, yuk=bytes(baslik)+veri)


class Tel(unittest.TestCase):
    def setUp(self):
        self.akis = [
            paket(MAC, MASKE-3, bayrak=2), paket(ES_MAC, 9, bayrak=18),
            paket(MAC, 0, b"def"), paket(MAC, MASKE-2, b"abc"),
            paket(MAC, MASKE-1, b"bcde"), paket(ES_MAC, 10, b"abcdef"),
            paket(MAC, 3, bayrak=17), paket(MAC, 3, bayrak=17),
            paket(ES_MAC, 16, bayrak=17)]
        self.beklenen = [(6, sha256(b"abcdef").hexdigest())]

    def test_yeniden_bolme_ve_fin(self):
        tel = tel_sayaci(self.akis, self.beklenen)
        self.assertEqual(tel, 2)
        sayac_dogrula(2, tel)
        for yanlis in (1, 3):
            with self.assertRaises(AssertionError):
                sayac_dogrula(yanlis, tel)

    def test_eksik_ilk_paket(self):
        del self.akis[2]
        with self.assertRaises(AssertionError):
            tel_sayaci(self.akis, self.beklenen)
