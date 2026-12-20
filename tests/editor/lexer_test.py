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
    if yol and os.environ.get("EDITOR_SELF") == "1":
        ikili = KEMGU.with_name("codegen" + KEMGU.suffix)
        aday = subprocess.run([ikili, "--token", *yol], cwd=KOK,
                              capture_output=True, check=True)
        if aday.stdout != sonuc.stdout:
            raise ValueError(f"C/self --token farkı: {yol}")
    for satir in sonuc.stdout.splitlines():
        tur, _, _, bas, boy = satir.split(b"\t")
        yield tur.decode("ascii"), int(bas), int(boy)


class LexerTest(unittest.TestCase):
    def test_ofset(self):
        # len("işlev".encode("utf-8")) == 6
        self.assertEqual(list(dokum(veri="işlev !".encode())),
                         [("ISLEV", 0, 6), ("HATALI", 7, 1), ("DOSYA_SONU", 8, 0)])
