"""Yük altında beklemenin saat, seri akış, ömür ve ortak kaynak sınamaları."""
from pathlib import Path
import unittest


if __name__ == '__main__':
    takim = unittest.defaultTestLoader.discover(str(Path(__file__).parent))
    sonuc = unittest.TextTestRunner(verbosity=2).run(takim)
    if not sonuc.wasSuccessful() or sonuc.skipped or not sonuc.testsRun:
        raise SystemExit(1)
