"""Küçük sabit örnek kümesi ve beş bağımsız olumsuz sınama."""
import argparse
import contextlib
import io
from pathlib import Path
import tempfile
from unittest.mock import patch

import uret
from denetle import denetle

ORNEK = [Path(ad) for ad in (
    "test/lex_korpus/m1_01_aritmetik.kem",
    "test/parse_korpus/p1_01_aritmetik.kem",
    "test/check_korpus/tc46_01_realtime.kem",
    "test/cg_korpus/cg1_aritmetik.kem",
    "test/moduller/golge_yardimci.kem",
    "test/rt_korpus/bol.kem",
    "test/cli_korpus/ornek.kem",
)]


def reddet(ikili, korpus, tablo, neden):
    with contextlib.redirect_stdout(io.StringIO()) as cikti:
        try:
            denetle(ikili, korpus, tablo)
        except ValueError as hata:
            if neden not in str(hata) + cikti.getvalue():
                raise
        else:
            raise AssertionError(f"sessiz geçti: {neden}")
    print(f"YAKALANDI {neden}")


def sina(ikili):
    denetle(ikili, ORNEK, Path("test/altin/ornek.tsv"))
    with tempfile.TemporaryDirectory(dir="build") as td:
        dizin = Path(td)
        seri, paralel = dizin / "seri.tsv", dizin / "paralel.tsv"
        uret.uret(ikili, ORNEK, seri, is_sayisi=1)
        uret.uret(ikili, ORNEK, paralel, is_sayisi=4)
        if seri.read_bytes() != paralel.read_bytes():
            raise ValueError("seri ve paralel tablo sırası ayrıştı")
        kaynak = dizin / "iki kelime.kem"
        temiz = ORNEK[-1].read_bytes()
        kaynak.write_bytes(temiz)
        tablo = dizin / "tablo.tsv"
        uret.uret(ikili, [dizin], tablo)
        denetle(ikili, [dizin], tablo)
        gercek = uret.calistir
        sayi = 0

        def boz(program, yol, kip):
            nonlocal sayi
            rc, cikti, hata = gercek(program, yol, kip)
            if kip == "--checkdump" and cikti == b"OK\n":
                cikti = b"OX\n"
                sayi += 1
            return rc, cikti, hata

        with patch.object(uret, "calistir", boz):
            reddet(ikili, [dizin], tablo, "çıktı farkı")
        if sayi != 1:
            raise AssertionError("tek bayt değiştirilmedi")
        fazla = dizin / "fazla.kem"
        fazla.write_bytes(temiz)
        reddet(ikili, [dizin], tablo, "fazla dosya")
        kaynak.unlink()
        reddet(ikili, [kaynak], tablo, "eksik dosya")
        fazla.unlink()
        kaynak.write_bytes(temiz + b" ")
        reddet(ikili, [dizin], tablo, "bayat kaynak")
        kaynak.write_bytes(temiz)
        tablo.write_bytes(b"")
        reddet(ikili, [dizin], tablo, "boş tablo")


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--derleyici", required=True)
    sina(p.parse_args().derleyici)
