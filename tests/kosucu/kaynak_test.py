"""Takım öncesi sağlık denetimini ve ayrı ağacın iş sınırını sınar."""
from contextlib import redirect_stdout
import io
import os
from pathlib import Path
from types import SimpleNamespace
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "tools/kosucu"))
from kaynak import MIB, baska_takim, saglik, yerel_is_sayisi
from tasima import SSH, baglanti, uzak_is_siniri, uzak_kaynaklari


class KaynakTest(unittest.TestCase):
    def test_saglik_secili_araclari_ve_kaynagi_raporlar(self):
        araclar = {"make": "GNU Make 4.3", "clang": "Ubuntu clang version 18.1.3",
                   "llvm-config": "18.1.3", "ld.lld": "Ubuntu LLD 18.1.3",
                   "qemu-system-x86_64": "QEMU emulator version 8.2.2",
                   "qemu-system-aarch64": "QEMU emulator version 8.2.2"}
        with (patch("kaynak.konak", return_value=(12, 23000)),
              patch("kaynak.platform.machine", return_value="x86_64"),
              patch("kaynak.kvm_durumu", return_value="hazır") as kvm,
              patch("kaynak.shutil.disk_usage", return_value=SimpleNamespace(free=8192 * MIB)) as disk,
              patch("kaynak.arac_surumu", side_effect=araclar.__getitem__)):
            bilgi = saglik(Path("/tmp"), uzak=True)
            self.assertEqual(bilgi["llvm_ana"], 18)
            self.assertEqual(bilgi["kullanilabilir_mib"], 23000)
            self.assertEqual(bilgi["bos_disk_mib"], 8192)
            self.assertNotIn("qemu-system-aarch64", bilgi["araclar"])
            self.assertEqual(saglik(Path("/tmp"), uzak=True, arm_tcg=True)["araclar"], araclar)
            araclar["ld.lld"] = "Ubuntu LLD 19.1.1"
            with self.assertRaisesRegex(ValueError, "LLVM.*eşleşmiyor"):
                saglik(Path("/tmp"), uzak=True)
            araclar["ld.lld"] = "Ubuntu LLD 18.1.3"
            kvm.return_value = "Erişim reddedildi"
            with self.assertRaisesRegex(ValueError, "/dev/kvm gerekli"):
                saglik(Path("/tmp"), uzak=True)
            self.assertEqual(saglik(Path("/tmp"), uzak=True, tcg=True)["kvm"], "Erişim reddedildi")
            disk.return_value = SimpleNamespace(free=0)
            with self.assertRaisesRegex(ValueError, "boş disk alanı yok"):
                saglik(Path("/tmp"), uzak=True, tcg=True)

    def test_yerel_takimda_qemu_istege_bagli_kosucuda_zorunlu(self):
        """CI'da QEMU yok: yerel sağlık denetimi kırmızı olmamalı, koşucuda olmalı."""
        araclar = {"make": "GNU Make 4.3", "clang": "Ubuntu clang version 18.1.3",
                   "llvm-config": "18.1.3", "ld.lld": "Ubuntu LLD 18.1.3"}

        def surum(ad):
            if ad not in araclar:
                raise ValueError(f"{ad} --version okunamadı")
            return araclar[ad]

        with (patch("kaynak.konak", return_value=(4, 15000)),
              patch("kaynak.platform.machine", return_value="x86_64"),
              patch("kaynak.kvm_durumu", return_value="No such file or directory"),
              patch("kaynak.shutil.disk_usage", return_value=SimpleNamespace(free=8192 * MIB)),
              patch("kaynak.arac_surumu", side_effect=surum)):
            bilgi = saglik(Path("/tmp"))
            self.assertEqual(bilgi["araclar"]["qemu-system-x86_64"], "yok")
            self.assertEqual(bilgi["araclar"]["qemu-system-aarch64"], "yok")
            with self.assertRaisesRegex(ValueError, "qemu-system-x86_64"):
                saglik(Path("/tmp"), uzak=True, tcg=True)
            del araclar["make"]
            with self.assertRaisesRegex(ValueError, "make"):
                saglik(Path("/tmp"))

    def test_uzak_llvm_farkinda_isci_baslatilmaz(self):
        baglandi = subprocess.CompletedProcess([], 0, b"", b"")
        olcum = subprocess.CompletedProcess([], 0, b'{"cpu":12,"kullanilabilir_mib":23000,"wsl":true,"llvm_ana":19}', b"")
        with (TemporaryDirectory() as td, redirect_stdout(io.StringIO()),
              patch("tasima.SSH.kos", side_effect=[baglandi, olcum]) as kos,
              patch("tasima.bos_yuva", return_value=Path("/tmp/k38.XXXXXXXX")) as yuva,
              patch("tasima.temizle")):
            with self.assertRaisesRegex(ValueError, "yerel 18, koşucu 19"):
                with baglanti("ssh://kullanici@ornek.invalid", Path(td), yerel_llvm=18):
                    self.fail("uyumsuz makinede işçi başladı")
            self.assertEqual(kos.call_count, 2)
            yuva.assert_not_called()

    def test_uzak_is_siniri_konuk_havuzunu_buyutur(self):
        # G6 ölçümü (2026-12-19): 12 CPU, 15219 MiB → sınırsız havuz 883 MiB; 6 işle 7027 MiB.
        olcum = subprocess.CompletedProcess([], 0, b'{"cpu":12,"kullanilabilir_mib":15219,"wsl":false}', b"")
        with patch.dict(os.environ, {"KOSUCU_UZAK_IS": ""}), patch("tasima.SSH.kos", return_value=olcum):
            self.assertEqual(uzak_kaynaklari(SSH("ssh://k@ornek.invalid"))["konuk_havuzu_mib"], 883)
        with patch.dict(os.environ, {"KOSUCU_UZAK_IS": "6"}), patch("tasima.SSH.kos", return_value=olcum):
            bilgi = uzak_kaynaklari(SSH("ssh://k@ornek.invalid"))
        self.assertEqual((bilgi["is"], bilgi["konuk_havuzu_mib"]), (6, 7027))
        with patch.dict(os.environ, {"KOSUCU_UZAK_IS": "64"}), patch("tasima.SSH.kos", return_value=olcum):
            self.assertEqual(uzak_kaynaklari(SSH("ssh://k@ornek.invalid"))["is"], 12)
        for kotu in ("0", "-2", "x", "1.5"):
            with self.assertRaisesRegex(ValueError, "KOSUCU_UZAK_IS"):
                uzak_is_siniri({"KOSUCU_UZAK_IS": kotu})

    def test_yalniz_ayri_kemgu_agacinda_tam_takim_isi_azaltir(self):
        with TemporaryDirectory() as td:
            kok = Path(td)
            bu_agac, diger_agac, dis_agac = (kok / ad for ad in ("bu", "diger", "dis"))
            for agac in (bu_agac, diger_agac):
                iz = agac / "tools/kapi/siniflar.py"
                iz.parent.mkdir(parents=True)
                iz.touch()
            proc = kok / "proc"

            def surec(pid, agac, *args):
                dizin = proc / str(pid)
                dizin.mkdir(parents=True)
                (dizin / "cwd").symlink_to(agac)
                (dizin / "cmdline").write_bytes(os.fsencode("\0".join((*args, ""))))

            surec(21, bu_agac, "make", "test_tumu_olcum")
            surec(22, diger_agac, "make", "calistir_arm_smp")
            surec(23, dis_agac, "make", "test_tumu")
            self.assertIsNone(baska_takim(bu_agac, proc))
            surec(24, diger_agac, "/usr/bin/make", "-k", "-j10", "test_tumu_bolunmus")
            self.assertEqual(baska_takim(bu_agac, proc), diger_agac)
            with patch("kaynak.baska_takim", return_value=diger_agac), redirect_stdout(io.StringIO()) as log:
                self.assertEqual(yerel_is_sayisi(10, bu_agac), 5)
                self.assertEqual(yerel_is_sayisi(1, bu_agac), 1)
            self.assertIn("10 → 5", log.getvalue())


if __name__ == "__main__":
    unittest.main()
