"""Tohumu aç: karma sabitine uymayan ya da listede olmayan tohum REDDEDİLİR. Kullanım: ac.py tohum.ll.gz SHA256 çıktı.ll"""
import gzip
import hashlib
from pathlib import Path
import sys


def main(tohum, liste, cikti):
    kayit = {}
    for satir in Path(liste).read_text(encoding="utf-8").splitlines():
        if satir.strip() and not satir.startswith("#"):
            karma, ad = satir.split()
            kayit[ad] = karma
    ir = gzip.decompress(Path(tohum).read_bytes())
    ad = Path(tohum).name.removesuffix(".gz")
    olculen = hashlib.sha256(ir).hexdigest()
    if kayit.get(ad) != olculen:
        raise SystemExit(f"🔴 tohum karması uyuşmuyor: {ad}\n  beklenen {kayit.get(ad)}\n  ölçülen  {olculen}")
    Path(cikti).write_bytes(ir)


if __name__ == "__main__":
    main(*sys.argv[1:])
