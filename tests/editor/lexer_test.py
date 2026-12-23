"""Belirteç dökümünün protokolünü tanınan ve bozuk girdilerle denetle."""
import os
from pathlib import Path
import subprocess
import unittest

KOK = Path(__file__).resolve().parents[2]
KEMGU = KOK / "build" / ("kemgu.exe" if os.name == "nt" else "kemgu")


def dokum(*yol, veri=None):
    sonuc = subprocess.run([KEMGU, "--token", *yol], cwd=KOK, input=veri,
                           capture_output=True, check=True)
    for satir in sonuc.stdout.splitlines():
        tur, _, _, bas, boy = satir.split(b"\t")
        yield tur.decode("ascii"), int(bas), int(boy)


class LexerTest(unittest.TestCase):
    def test_ofset(self):
        # len("işlev".encode("utf-8")) == 6
        self.assertEqual(list(dokum(veri="işlev !".encode())),
                         [("ISLEV", 0, 6), ("HATALI", 7, 1), ("DOSYA_SONU", 8, 0)])
