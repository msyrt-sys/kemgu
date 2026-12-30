"""KEMGU belirteçleri arasındaki yatay boşluğu ve blok girintisini düzenle."""
from pathlib import Path
import argparse
import os
import subprocess
import sys

KOK = Path(__file__).resolve().parents[2]
KEMGU = KOK / "build" / ("kemgu.exe" if os.name == "nt" else "kemgu")
ARALI = frozenset(b"= += -= *= /= %= == != <= >= -> => + % | ^ ve veya".split())


def belirtecler(veri):
    sonuc = subprocess.run([KEMGU, "--token"], input=veri, capture_output=True,
                           check=True, timeout=90)
    for satir in sonuc.stdout.splitlines():
        tur, _, _, i, n = satir.split(b"\t")
        yield tur, int(i), int(n)


def ara(bos, sol, sag, kat):
    # Yorum ve satır sonu dahil, son satırın başına kadar her şeyi koru.
    i = max(bos.rfind(b"\n"), bos.rfind(b"\r")) + 1
    if bos[i:].strip(b" \t"):
        return bos
    if i or not sol:
        return bos[:i] + b"    " * kat
    if sag in (b",", b";", b":", b")", b"]") or sol in (b"(", b"["):
        return b""
    if sol == b"{" and sag == b"}":
        return b""
    if (sol in ARALI or sag in ARALI or sol in (b",", b":", b";", b"{")
            or sag in (b"{", b"}") or sol == b"}"):
        return b" "
    return b" " if bos else b""


def bicimle(veri):
    cikti = bytearray()
    kat = son = 0
    sol = b""
    for tur, i, n in belirtecler(veri):
        if tur == b"HATALI":
            return veri
        if tur == b"DOSYA_SONU":
            cikti.extend(veri[son:])
            return bytes(cikti)
        sag = veri[i:i+n]
        if sag == b"}":
            kat = max(0, kat - 1)
        cikti.extend(ara(veri[son:i], sol, sag, kat))
        cikti.extend(sag)
        if sag == b"{":
            kat += 1
        son, sol = i + n, sag
    raise ValueError("Belirteç çıktısı yarım kaldı")


def ana():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("dosya", type=Path)
    grup = p.add_mutually_exclusive_group()
    grup.add_argument("--yaz", action="store_true")
    grup.add_argument("--denetle", action="store_true")
    sec = p.parse_args()
    eski = sec.dosya.read_bytes()
    yeni = bicimle(eski)
    if sec.denetle:
        return int(yeni != eski)
    if sec.yaz:
        if sec.dosya.is_symlink():
            p.error("Simgesel bağ üzerine yazılamaz")
        if yeni != eski:
            sec.dosya.write_bytes(yeni)
    else:
        sys.stdout.buffer.write(yeni)
    return 0


if __name__ == "__main__":
    sys.exit(ana())
