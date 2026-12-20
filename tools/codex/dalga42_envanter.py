"""Dalga 42 mutasyon envanterini, kapı adlarını ve ekran örneklerini denetle."""
import argparse
from pathlib import Path
import re


KOK = Path(__file__).resolve().parents[2]
SATIR = re.compile(r"^\| (?:[0-9]+|Ek [1-4]) \| .*? \|$")


def surucu_tarifleri(makefile):
    metin = makefile.read_text(encoding="utf-8")
    if "include $(sort $(wildcard tests/drivers/mk/*.mk))" in metin:
        parcalar = sorted((makefile.parent / "mk").glob("*.mk"), key=lambda p: p.name)
        metin += "\n".join(p.read_text(encoding="utf-8") for p in parcalar)
    return metin


def denetle(envanter, ekranlar, makefile):
    tablodaki = []
    hedefler = surucu_tarifleri(makefile)
    for satir in envanter.read_text(encoding='utf-8').splitlines():
        if not SATIR.fullmatch(satir):
            continue
        bolum, kapi, mutasyon, gozlem, gunluk = (v.strip() for v in satir.split('|')[1:-1])
        assert mutasyon and gozlem and gunluk, f'{bolum}. bölümde eksik mutasyon kaydı'
        assert kapi.startswith(chr(96)) and kapi.endswith(chr(96)), (bolum, kapi)
        ad = kapi.strip(chr(96))
        assert re.search(rf'(?<![\w-]){re.escape(ad)}(?![\w-])', hedefler), (bolum, ad)
        tablodaki.append(bolum)
    cekirdek = [str(i) for i in range(1, 19)]
    ekler = [f'Ek {i}' for i in range(1, 5)]
    assert tablodaki[:18] == cekirdek and tablodaki[18:] == ekler[:len(tablodaki)-18], tablodaki
    dosyalar = sorted(ekranlar.glob('[0-9][0-9]_*.png'))
    assert [f.name[:2] for f in dosyalar] == [f'{i:02}' for i in range(1, 19)], dosyalar
    ek_dosyalari = sorted(ekranlar.glob('ek[0-9][0-9]_*.png'))
    ek_sayisi = len(tablodaki) - len(cekirdek)
    assert [f.name[2:4] for f in ek_dosyalari] == [f'{i:02}' for i in range(1, ek_sayisi + 1)], ek_dosyalari
    dosyalar += ek_dosyalari
    for f in dosyalar:
        with f.open('rb') as d:
            assert d.read(8) == b'\x89PNG\r\n\x1a\n', f
    print(f'Dalga 42 envanteri {len(tablodaki)} mutasyon kaydı ve {len(dosyalar)} bölüm ekranıyla eşleşti', flush=True)


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--envanter', type=Path, default=KOK/'docs/drivers/codex42_mutasyon.md')
    a = p.parse_args()
    denetle(a.envanter, KOK/'docs/drivers/dalga42_ekranlar', KOK/'tests/drivers/Makefile.drivers')
