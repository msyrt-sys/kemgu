"""Üretim bildiriminin tekilliği, tazelik ve yalıtılmış yenileme."""
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
import unittest

KOK = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(KOK / "tools/kapi"))
from uretilenler import envanter, uygula


class Uretilenler(unittest.TestCase):
    def test_bildirim(self):
        with TemporaryDirectory() as td:
            p = Path(td) / "ornek.tsv"
            for ad in ("../disari", "/kok"):
                p.write_text(f"{ad}\tpython3 tools/codex/a1.py\tMakefile\n", encoding="utf-8")
                with self.assertRaises(ValueError):
                    envanter(p)
            p.write_text("x\tpython3 tools/codex/a1.py\tMakefile\n" * 2, encoding="utf-8")
            with self.assertRaises(ValueError):
                envanter(p)

    def test_her_cikti(self):
        with TemporaryDirectory() as td:
            kok = Path(td)
            beklenen = {}
            for hedefler in envanter().values():
                for p in hedefler:
                    (kok / p).parent.mkdir(parents=True, exist_ok=True)
                    beklenen[p] = (KOK / p).read_bytes()
            self.assertLessEqual({p.relative_to(KOK) for p in (KOK / "boot").glob("*.dat")},
                                 beklenen.keys())
            self.assertEqual(set(uygula(kok, beklenen, True)), beklenen.keys())
            for p in beklenen:
                with self.subTest(hedef=p):
                    eski = (kok / p).read_bytes() + b"!"
                    (kok / p).write_bytes(eski)
                    self.assertEqual(uygula(kok, beklenen, False), [p])
                    self.assertEqual((kok / p).read_bytes(), eski)
                    self.assertEqual(uygula(kok, beklenen, True), [p])
            self.assertEqual(uygula(kok, beklenen, True), [])


if __name__ == "__main__":
    unittest.main()
