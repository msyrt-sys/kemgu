"""Kapının dış gereklerini ara. Kullanım: gerek.py <kapı> komut:ad dosya:yol modul:ad ...

Çıkış 0: hepsi var. 3: eksikler ATLANDI satırında adıyla yazıldı. Başka her kod kapının hatasıdır."""
from importlib import import_module
from pathlib import Path
import os
import shutil
import sys


def var(gerek):
    tur, _, ad = gerek.partition(":")
    if tur == "komut":
        return shutil.which(ad) is not None
    if tur == "dosya":
        return os.access(Path(ad), os.R_OK)
    if tur == "modul":
        try:
            import_module(ad)
        except ImportError:
            return False
        return True
    raise ValueError(f"Bilinmeyen gerek {gerek!r}")


def main(kapi, *gerekler):
    if not gerekler:
        raise ValueError("Gerek listesi boş")
    eksik = ["Windows"] if os.name == "nt" else [g for g in gerekler if not var(g)]
    if eksik:
        print(f"ATLANDI ({', '.join(eksik)}{'' if os.name == 'nt' else ' yok'}): {kapi}")
        return 3
    return 0


if __name__ == "__main__":
    sys.exit(main(*sys.argv[1:]))
