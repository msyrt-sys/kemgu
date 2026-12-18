"""Gerçek iki lexer ile dosya tavanı ve tek yönlü yenileme."""

import sys
from pathlib import Path
from tempfile import TemporaryDirectory

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "tools/kapi"))
from guvensiz import KOK, denetle, say

for ad in ("kemgu", "codegen"):
    with TemporaryDirectory(dir=KOK / "build") as kok:
        derleyici = KOK / "build" / ad
        dizin = Path(kok)
        dosya = dizin / "a.kem"
        taban = dizin / "taban.tsv"
        taban.write_text("a.kem\t1\n", encoding="utf-8")
        temiz = '''/* /* güvensiz { */ güvensiz {} */ // güvensiz {
"güvensiz {" r##"güvensiz { " "## güvensiz_ad {}
'''
        blok = "güvensiz /* ara */\n{}\n"
        dosya.write_text(temiz + blok, encoding="utf-8")
        assert say(derleyici, dosya) == 1
        assert denetle(derleyici, taban=taban, dizin=dizin) == 0
        dosya.write_text(temiz, encoding="utf-8")
        assert denetle(derleyici, taban=taban, dizin=dizin, yaz=True) == 0
        for p in (dosya, dizin / "yeni.kem.in"):
            p.write_text(blok, encoding="utf-8")
            assert denetle(derleyici, taban=taban, dizin=dizin, yaz=True) == 1
            assert taban.read_text(encoding="utf-8") == "a.kem\t0\n"
            p.write_text(temiz, encoding="utf-8")
