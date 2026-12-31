"""Bozmalar ve gerçek derleyici aynı süre sınırının içinde çalışır."""
import unittest

from boz import Bozma
from sina import denetle


if __name__ == "__main__":
    takim = unittest.defaultTestLoader.loadTestsFromTestCase(Bozma)
    sonuc = unittest.TextTestRunner().run(takim)
    if not sonuc.testsRun or not sonuc.wasSuccessful() or sonuc.skipped:
        raise SystemExit("Bozma takımı başarısız veya eksik")
    denetle()
