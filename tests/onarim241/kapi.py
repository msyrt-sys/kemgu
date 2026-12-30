"""QEMU ölçümlerinden türetilmiş küçük olumlu ve olumsuz örnekler."""
from pathlib import Path
import struct
import sys
from types import SimpleNamespace
import unittest
from unittest.mock import Mock, patch

KOK = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(KOK / d) for d in ("tests/qemu", "tests/drivers/fs", "tools/belge")]
import donanim_kahin as donanim
import guckes_kahin as disk
import kaynak14_kahin as kaynak
from denetle154 import BAG, DIZIN_MD, KOK_MD, adres, dizin_hatalari
from iddia154 import diger_bayraklar, oku


class Donanim(unittest.TestCase):
    def test_uart(self):
        # kesme_tablo kaydı dört tam64. UART vektörü 78, kimliği 10.
        ram = bytearray(256 * 32)
        struct.pack_into("<4Q", ram, 78*32, 10, 5, 0, 0)
        struct.pack_into("<4Q", ram, 65*32, 4, 8, 0, 0)
        ust = donanim.kesme_sayaclari(ram)
        self.assertEqual(ust, {65: (4, 8), 78: (10, 5)})
        usb = b"KESME 65 4 7\n"
        uart = b"KESME 78 10 4\n"
        donanim.kesme_denetle(uart, {}, ust, "mbr")
        alt = {78: (10, 3)}
        donanim.kesme_denetle(usb + uart, alt, ust, "gpt")
        for bozuk in (b"", uart*2, b"KESME 78 9 4\n", b"KESME 78 10 2\n", b"KESME 78 10 6\n"):
            with self.subTest(bozuk=bozuk), self.assertRaises(AssertionError):
                donanim.kesme_denetle(usb + bozuk, alt, ust, "gpt")

    def test_sicak_blok(self):
        c = Mock()
        c.symbols = {"uefi_hazir_adet": 1, "kdl_dilim_tablo": 2}
        ham = bytearray(8*272)
        struct.pack_into("<QQ16xQ", ham, 272+160, 5, 3, 4096)
        c.mem.return_value = ham
        taban = kaynak.cocuk_taban(c, 3)
        self.assertEqual(taban, 4096)

        def dene(adres, adet, bos):
            c.sayi.return_value = adres
            c.mem.return_value = struct.pack("<I", adet)
            kaynak.hazir_blok(c, 41185, bos, taban)

        # İlk turda 41185 - 37591 = 7*512 + 10 çerçeve.
        dene(4096, 3594, 37591)
        for adres, adet, bos in [(8192, 3594, 37591), (4096, 3593, 37592),
                                 (4096, 3594, 37590), (0, 3594, 37591)]:
            with self.subTest(adres=adres, adet=adet, bos=bos), self.assertRaises(AssertionError):
                dene(adres, adet, bos)


class Kesinti(unittest.TestCase):
    def dene(self, ek, son=54):
        c = Mock()
        c.expected = b"KABUK_HAZIR\n"
        c.ser.stat.return_value.st_size = len(c.expected)
        ham = c.expected + b"KESINTI YAZ BASLADI\nKESINTI YAZ BITTI\n" + ek
        c.ser.read_bytes.return_value = ham
        c.output.return_value = ham

        def sayac(q, aygit):
            self.assertEqual(aygit, "dusb")
            if say.call_count == 1:
                c.input.assert_not_called()
                return 32
            c.input.assert_called_once_with("calistir /ev/bin/guckes.elf")
            return son if say.call_count == 2 else 57

        beklenen = iter((1, 1, 2))

        def bekle(p, kosul, **ayar):
            # BASLADI ve BITTI sayımlar arasında, kabuk istemi en sonda.
            self.assertEqual(say.call_count, next(beklenen))
            self.assertTrue(kosul(), "seri bekleyişi")
        with patch.object(disk, "wait_for", bekle), patch.object(
                disk, "yazma_sayisi", side_effect=sayac) as say:
            konum, bas = disk.yazma_baslat(c, "dusb", 20)
            toplam = disk.yazma_bitir(c, konum, bas, "dusb")
            self.assertEqual(say.call_count, 2)
            self.assertIsNone(next(beklenen, None))
        self.assertEqual(c.expected, ham)
        return toplam

    def test_sayac(self):
        ek = b"[guckes.elf pid=1 cikis=0]\nKABUK_HAZIR\n"
        self.assertEqual(self.dene(ek), 22)
        with self.assertRaises(AssertionError):
            self.dene(ek, 43)
        for bozuk in (b"", b"[guckes.elf pid=1 cikis=1]\nKABUK_HAZIR\n", ek+ek):
            with self.subTest(bozuk=bozuk), self.assertRaisesRegex(AssertionError, "seri bekleyişi"):
                self.dene(bozuk)


class Atolye(unittest.TestCase):
    def test_bayrak(self):
        k = SimpleNamespace(konuk=set())
        yol = Path("belgeler/ornekler/README.md")
        izin = diger_bayraklar(yol, oku(yol), k)
        self.assertTrue({"--dosya", "--akis"} <= izin)
        self.assertNotIn("--doysa", izin)
        self.assertNotIn("--dosya", diger_bayraklar(DIZIN_MD, "", k))

    def test_dizin(self):
        p = Path("belgeler/ornekler/README.md")
        dizin = oku(DIZIN_MD)
        satir, = (s for s in dizin.splitlines() if s.startswith("- [")
                  and any(adres(DIZIN_MD, a) == p for a in BAG.findall(s)))
        metinler = {p: oku(p), KOK_MD: oku(KOK_MD), DIZIN_MD: dizin}

        def hatalar(s):
            return [h for h in dizin_hatalari({**metinler, DIZIN_MD: s}, set()) if h.startswith(str(p))]
        self.assertEqual(hatalar(dizin), [])
        self.assertEqual(hatalar(dizin.replace(satir, "")), [f"{p}: dizin kayıt sayısı 0"])


if __name__ == "__main__":
    unittest.main(verbosity=2)
