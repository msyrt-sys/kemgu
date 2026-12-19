"""Kılavuzdaki WSL ayarı ve Bash örneklerinin kullanılabilirliğini sınar."""
from configparser import ConfigParser
from pathlib import Path
import re
import subprocess
import unittest

BELGE = Path(__file__).resolve().parents[2] / "belgeler/Test_Kosucu.md"


class KilavuzTest(unittest.TestCase):
    def test_wsl(self):
        metin = BELGE.read_text(encoding="utf-8")
        ayar = ConfigParser()
        ayar.read_string(re.search(r"```ini\n(.+?)\n```", metin, re.S)[1])
        self.assertTrue(ayar.getboolean("wsl2", "nestedVirtualization"))
        self.assertEqual(ayar["wsl2"]["networkingMode"], "mirrored")
        self.assertGreater(ayar.getint("wsl2", "processors"), 0)
        self.assertRegex(ayar["wsl2"]["memory"], r"^[1-9]\d*GB$")

    def test_bash_ornekleri(self):
        metin = BELGE.read_text(encoding="utf-8")
        parcalar = re.findall(r"```bash\n(.+?)\n```", metin, re.S)
        # Sabit sayı kılavuz büyüdükçe bayatlıyordu (5 != 4, kapısız kaldığı için görülmedi): en az
        # dört örnek ve hepsi bash -n ile geçerli.
        self.assertGreaterEqual(len(parcalar), 4)
        for parca in parcalar:
            subprocess.run(["bash", "-n"], input=parca, text=True, check=True)


if __name__ == "__main__":
    unittest.main()
