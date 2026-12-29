"""Paylaşılan imajın tur sırasını, kapsamı ve disk bağımsızlığını koruduğunu sına."""
from concurrent.futures import ThreadPoolExecutor
from hashlib import file_digest
from pathlib import Path
from tempfile import TemporaryDirectory
from threading import Barrier, Event
from unittest.mock import patch
import sys
import unittest

from bekle import dosya_bildirimi, tam_seri
from dalga12_fat import Fat
from surec_imaj import imajlar
from surec_turlari import turlari_kos
from uefi_imaj import esp_dogrula


def ozetler(diskler):
    usb, nvme, sata = diskler
    sonuc = []
    for p in (usb[0], nvme, sata):
        with p.disk.open("rb") as f:
            sonuc.append((p.disk.stat().st_size, file_digest(f, "sha256").digest()))
    return sonuc


class Turlar(unittest.TestCase):
    def setUp(self):
        gecici = TemporaryDirectory(dir="build")
        self.addCleanup(gecici.cleanup)
        self.w = Path(gecici.name)
        self.efi = self.w / "esp/EFI/BOOT/BOOTX64.EFI"
        self.efi.parent.mkdir(parents=True)
        self.efi.write_bytes(b"MZ" + bytes(62))
        (self.w / "k.elf").write_bytes(b"\x7fELF")
        self.bin = self.w / "kullanici"
        self.bin.mkdir()
        (self.bin / "merhaba.elf").write_bytes(b"bir")

    def test_baytlar_ve_yalitim(self):
        taban = imajlar(self.w, {"merhaba.elf": b"bir"})
        once = ozetler(taban)
        bulus = Barrier(2, timeout=30)
        sonuc = {}

        def kos(w, tekrar, senaryo, n, hazir):
            programlar, diskler = hazir
            self.assertEqual((tekrar, senaryo, programlar), (1, "hesap", {"merhaba.elf": b"bir"}))
            self.assertEqual((w/"k.elf").read_bytes(), b"\x7fELF")
            usb, nvme, sata = diskler
            self.assertEqual(usb[0].disk, usb[1].disk)
            self.assertEqual(ozetler(diskler), once)
            for p in (usb[0], nvme, sata):
                self.assertEqual(p.disk.parent, w)
                self.assertFalse(p.disk.samefile(self.w / p.disk.name))
                with p.disk.open("r+b") as f:
                    f.write(bytes([n]))
            if n in (6, 7):
                bulus.wait()
            for p in (usb[0], nvme, sata):
                with p.disk.open("rb") as f:
                    self.assertEqual(f.read(1), bytes([n]))
            sonuc[n] = w

        with patch("surec_turlari.imajlar", wraps=imajlar) as yap, \
                patch("surec_turlari.esp_dogrula", wraps=esp_dogrula) as oku:
            turlari_kos(kos, self.w, 3, "hesap", 6, 2)
        self.assertEqual((yap.call_count, oku.call_count), (1, 2))
        self.assertEqual(sorted(sonuc), [6, 7, 8])
        self.assertEqual(len(set(sonuc.values())), 3)
        self.assertEqual(ozetler(taban), once)

    def test_ayni_yol_yeni_girdi(self):
        def kos(w, tekrar, senaryo, n, hazir):
            usb = hazir[1][0]
            esp = Fat(usb[0].read())
            self.assertEqual(esp.get("/EFI/BOOT/BOOTX64.EFI"), self.efi.read_bytes())
            self.assertEqual(esp.get("/KEMGU/CEKIRDEK.ELF"), (self.w/"k.elf").read_bytes())
            self.assertEqual(Fat(usb[1].read()).get("/BIN/merhaba.elf"),
                             (self.bin/"merhaba.elf").read_bytes())

        for yol in (None, self.efi, self.w/"k.elf", self.bin/"merhaba.elf"):
            if yol:
                yol.write_bytes(yol.read_bytes() + b"!")
            turlari_kos(kos, self.w, 1, "hesap", 1, 1)

    def test_isci_hatasi(self):
        def kos(w, tekrar, senaryo, n, hazir):
            if n == 2:
                raise AssertionError("süreç çerçevesi geri dönmedi")

        with self.assertRaisesRegex(AssertionError, "çerçevesi"):
            turlari_kos(kos, self.w, 2, "hesap", 1, 2)

    def test_sinirlar(self):
        with self.assertRaises(ValueError):
            turlari_kos(None, self.w, 2, "ekran-ps2", 1, 2)
        for isci, ilk, tekrar in ((0, 1, 1), (3, 1, 1), (1, 0, 1), (1, 1, 0)):
            with self.assertRaises(ValueError):
                turlari_kos(None, self.w, tekrar, "hesap", ilk, isci)

    @unittest.skipUnless(sys.platform == "linux", "inotify gerektirir")
    def test_iki_bildirim(self):
        seri = self.w/"seri"
        seri.touch()
        istekler = (Event(), Event())

        def yaz():
            for bayt, istek in zip((b"A", b"B"), istekler):
                self.assertTrue(istek.wait(5))
                with seri.open("ab") as f:
                    f.write(bayt)

        with dosya_bildirimi(seri) as uyandir, ThreadPoolExecutor(1) as havuz:
            self.assertIsNotNone(uyandir)
            islem = havuz.submit(yaz)
            for beklenen, istek in zip((b"A", b"AB"), istekler):
                def oku():
                    veri = seri.read_bytes()
                    if veri != beklenen:
                        istek.set()
                    return veri
                with patch("bekle.time.sleep", side_effect=AssertionError("yoklama")):
                    self.assertEqual(tam_seri("UART", oku, beklenen, None, 5, seri=uyandir), beklenen)
            islem.result()
            with self.assertRaisesRegex(AssertionError, "seri uyuşmadı"):
                tam_seri("UART", seri.read_bytes, b"AC", None, 5, seri=uyandir)


if __name__ == "__main__":
    unittest.main()
