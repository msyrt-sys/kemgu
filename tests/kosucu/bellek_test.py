"""CPU kotası, bellek tavanı ve ağır QEMU kapılarının toplamını sınar."""
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "tools/kosucu"))
from bellek import konak, tablo_oku
from kabul import kapasite


class BellekTest(unittest.TestCase):
    def test_konuk_havuzu(self):
        self.assertEqual(kapasite(23037, 12), 8701)
        self.assertEqual(kapasite(16384, 8), 6144)

    def test_cgroup_kotalari(self):
        with TemporaryDirectory() as td:
            kok = Path(td)
            proc, fs = kok / "proc", kok / "cgroup"
            (proc / "self").mkdir(parents=True)
            (proc / "self/cgroup").write_text("0::/takim/isci\n")
            (proc / "meminfo").write_text("MemAvailable: 30000000 kB\n")
            (fs / "takim/isci").mkdir(parents=True)
            (fs / "takim/isci/cpu.max").write_text("max 100000\n")
            (fs / "takim/cpu.max").write_text("350000 100000\n")
            (fs / "takim/memory.max").write_text(str(18 * 2**30))
            (fs / "takim/memory.current").write_text(str(2 * 2**30))
            with patch("kaynak.os.sched_getaffinity", return_value=set(range(12))):
                self.assertEqual(konak(proc, fs), (3, 16 * 1024))

    def test_buyuk_matriks(self):
        tablo = tablo_oku()
        self.assertEqual(tablo["calistir_x86_pc_genis"], 2 * 6144)
        self.assertEqual(tablo["calistir_kem_os_pc_matris_gpt"], 2 * 4096)
        self.assertEqual(tablo["calistir_bm_x86_nic_matris"], 2 * 4096)


if __name__ == "__main__":
    unittest.main()
