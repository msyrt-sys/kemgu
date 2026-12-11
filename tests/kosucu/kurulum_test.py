"""Kurulum komutlarının kuru kipte tam olarak yazıldığını sınar."""
import os
from pathlib import Path
import shutil
import subprocess
from tempfile import TemporaryDirectory
import unittest

KOK = Path(__file__).resolve().parents[2]


class KurulumTest(unittest.TestCase):
    def kuru(self, ad, *args):
        with TemporaryDirectory() as td:
            kok = Path(td)
            bekci = kok / "uygulandi"
            for arac in ("apt-get", "groupadd", "usermod", "runuser", "git", "make", "qemu-system-x86_64"):
                p = kok / arac
                p.write_text('#!/bin/sh\n: > "$KEMGU_KURU_BEKCI"\nexit 99\n')
                p.chmod(0o755)
            env = {**os.environ, "PATH": str(kok) + os.pathsep + os.environ["PATH"],
                   "KEMGU_KURU_BEKCI": str(bekci)}
            s = subprocess.run([str(KOK / "tools/kosucu" / ad), "--kuru", "--depo",
                                "/home/kosucu/kemgu", *args], cwd=KOK, env=env,
                               check=True, capture_output=True, text=True, timeout=5)
            self.assertFalse(bekci.exists())
            return [satir.rstrip() for satir in s.stdout.splitlines()]

    def test_kur(self):
        self.assertEqual(self.kuru("kur.sh", "--llvm", "18", "--kullanici", "kosucu"), [
            "apt-get update",
            "apt-get install -y git make gcc binutils clang llvm lld clang-18 llvm-18 lld-18 "
            "qemu-system-x86 qemu-utils ovmf python3 python3-pil dosfstools mtools file openssh-server",
            "groupadd -f kvm",
            "usermod -aG kvm kosucu",
            "runuser -u kosucu -- git clone -- https://github.com/msyrt-sys/kemgu.git /home/kosucu/kemgu",
            "KVM grubu için yeni kullanıcı oturumu açın.",
        ])

    def test_arm_paketi_istege_bagli(self):
        normal = self.kuru("kur.sh", "--kullanici", "kosucu")
        arm = self.kuru("kur.sh", "--kullanici", "kosucu", "--arm-tcg")
        self.assertEqual(arm[1], normal[1] + " qemu-system-arm")
        self.assertEqual(arm[2:], normal[2:])

    def test_dogrula(self):
        self.assertEqual(self.kuru("dogrula.sh", "--llvm", "19"), [
            "uname -m", "test -r /dev/kvm", "test -w /dev/kvm",
            "clang --version", "llvm-config --version", "ld.lld --version",
            "qemu-system-x86_64 --version", "Beklenen LLVM ana sürümü: 19",
            "cd /home/kosucu/kemgu", "python3 tools/kosucu/bellek.py --olc",
            "python3 tests/qemu/hizlandirici.py --sec x86_64",
            "make calistir_bm_x86_nvme KEMGU_QEMU_KAYIT_DIZINI=<gecici-dizin>",
            "KVM günlüğünü denetle: calistir_bm_x86_nvme.tsv",
        ])

    @unittest.skipUnless(shutil.which("shellcheck"), "shellcheck kurulu değil")
    def test_shellcheck(self):
        subprocess.run(["shellcheck", "tools/kosucu/kur.sh", "tools/kosucu/dogrula.sh"],
                       cwd=KOK, check=True)


if __name__ == "__main__":
    unittest.main()
