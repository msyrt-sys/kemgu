"""Yerel bağlantılar, komutlar ve dosya adları çevrimdışı sınanır."""
from pathlib import Path
import sys
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "tools/kapi"))
import belge_baglari as b


class BagTest(unittest.TestCase):
    def test_baglar(self):
        p = Path("belgeler/surum/1.0.md")
        self.assertIsNone(b.baglanti(p, "../kurulum/README.md#ilk-program"))
        self.assertEqual(b.baglanti(p, "../kurulum/README.md#olmayan"), "çapa")
        self.assertEqual(b.baglanti(p, "../../../yok"), "bağ")

    def test_adlar(self):
        b.dosya_adlari()
        p = Path("belgeler/deneme.md")
        veri = """`make ornek` `Makefile` `tani_dizini.py`
`make yanlis`
`kayip92.kem`
`boot/yok92.dat`
<img src="eksik.png">
```bash
bilinmeyen92
```
"""
        with patch.object(Path, "read_text", return_value=veri):
            hatalar = list(b.sorunlar(p, [{"ornek"}, set()], set()))
        self.assertEqual([x[1] for x in hatalar],
                         ["hedef", "kısa dosya adı", "dosya", "bağ", "komut"])


if __name__ == "__main__":
    unittest.main()
