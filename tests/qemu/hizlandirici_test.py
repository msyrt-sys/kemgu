"""Sağlanan konak ve aygıt erişimi ile hızlandırıcı seçimini sınar."""
from pathlib import Path
from tempfile import TemporaryDirectory
from types import SimpleNamespace
import unittest
from unittest.mock import patch

import hizlandirici as h


class HizlandiriciTest(unittest.TestCase):
    def setUp(self):
        temiz = patch.dict(h.os.environ, {"KEMGU_HIZLANDIRICI": "auto"})
        temiz.start()
        self.addCleanup(temiz.stop)

    def sec(self, konak, konuk, erisim, sistem="Linux"):
        def access(yol, kip):
            self.assertEqual(Path(yol), Path("/sahte/dev/kvm"))
            self.assertEqual(kip, h.os.R_OK | h.os.W_OK)
            return erisim

        return h.sec(konuk, uname=lambda: SimpleNamespace(machine=konak, system=sistem),
                     kvm="/sahte/dev/kvm", access=access)

    def test_mimari_ve_aygit(self):
        self.assertEqual(self.sec("aarch64", "aarch64", True), "kvm")
        self.assertEqual(self.sec("AMD64", "x86_64", True), "kvm")
        self.assertEqual(self.sec("aarch64", "x86_64", True), "tcg")
        self.assertEqual(self.sec("x86_64", "x86_64", False), "tcg")
        self.assertEqual(self.sec("aarch64", "aarch64", True, "Darwin"), "tcg")

    def test_tcg_zorlama(self):
        with patch.dict(h.os.environ, {"KEMGU_HIZLANDIRICI": "tcg"}):
            self.assertEqual(self.sec("x86_64", "x86_64", True), "tcg")

    def test_esik(self):
        with patch.object(h, "sec", return_value="tcg"):
            self.assertEqual(h.esik("x86_64", 650, kvm=640), ("tcg", 650))
        with patch.object(h, "sec", return_value="kvm"):
            self.assertEqual(h.esik("x86_64", 650, kvm=640), ("kvm", 640))
            self.assertEqual(h.esik("x86_64", 650), ("kvm", 650))

    def test_x86_kahin_programi(self):
        from dalga12_kahin import boot

        class QemuBasladi(Exception):
            pass

        def baslat(komut, **_):
            self.assertEqual(komut[0], "qemu-system-x86_64")
            self.assertEqual(komut[komut.index("-accel") + 1], "tcg")
            raise QemuBasladi

        disk = SimpleNamespace(disk="disk.img")
        with (TemporaryDirectory() as td, patch("dalga12_kahin.shutil.copy"),
              patch("dalga12_kahin.subprocess.Popen", baslat),
              patch.dict(h.os.environ, {"KEMGU_HIZLANDIRICI": "tcg"}),
              self.assertRaises(QemuBasladi), boot(Path(td), disk, disk, disk, smp=1)):
            self.fail("QEMU başlangıç çağrısı yakalanmadı")

    def test_secenekler_ve_sabit_matriks(self):
        def sec(_konuk, istek):
            return "tcg" if istek == "tcg" else "kvm"

        with patch.object(h, "sec", sec):
            self.assertEqual(h.ayarla("x86_64", ["-accel", "tcg,thread=multi", "-M", "q35"]),
                             ("kvm", ["-cpu", "host", "-accel", "kvm", "-M", "q35"]))
            self.assertEqual(h.ayarla("x86_64", ["-qtest", "stdio"])[0], "tcg")
            self.assertEqual(h.ayarla("x86_64", ["-cpu", "max,rdseed=off"])[0], "tcg")
            self.assertEqual(h.ayarla("aarch64", ["-M", "virt", "-cpu", "cortex-a72"])[0], "tcg")
            self.assertEqual(h.ayarla("x86_64", ["-cpu", "qemu64"])[1][-2:], ["-cpu", "qemu64"])
            for d in ("file=a,id=d,cache=writeback", "file=blkdebug:x:a", "driver=blklogwrites,file.driver=file", "file=nbd://k/a", "file=o,readonly=on"):
                self.assertEqual(h.onbellek(["-drive", d]), ["-drive", d])
            self.assertEqual(h.onbellek(["-drive", "file=a,id=d", "-S"]), ["-drive", "file=a,id=d,cache=unsafe", "-S"])
            with patch.dict("os.environ", {"KEMGU_KONUK_FLUSH": "gercek"}):
                self.assertEqual(h.onbellek(["-drive", "file=a"]), ["-drive", "file=a"])


if __name__ == "__main__":
    unittest.main()
