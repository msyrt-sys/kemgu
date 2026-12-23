"""Gerçek derleyici ve build altındaki geçici tabloyla olumsuz denetimler."""
import argparse
import io
from contextlib import redirect_stdout
from pathlib import Path
from tempfile import TemporaryDirectory
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "tools/altin"))
from sonuc import TABLO, calistir


def reddet(a, neden):
    cikti = io.StringIO()
    with redirect_stdout(cikti):
        try:
            calistir(a)
        except ValueError as hata:
            if neden not in str(hata):
                raise
            print("Yakalandı", neden, file=sys.stderr)
            return cikti.getvalue().splitlines()
    raise AssertionError("Sessiz geçti: " + neden)


def sina(ikili, dizin):
    tablo = dizin / TABLO.name
    a = argparse.Namespace(derleyici=ikili, tablo=tablo, yenile=False, onay=False, isci=4)
    acik = "sonuc_acik_kaynak.tsv"
    (dizin / acik).write_bytes((TABLO.parent / acik).read_bytes())
    satirlar = TABLO.read_text(encoding="utf-8").splitlines()
    i, = [i for i, s in enumerate(satirlar) if s.startswith("test/ornekler/hello.kem\t")
          and "\tçalışma\t" in s]

    def kaydet(veri):
        tablo.write_bytes(("\n".join(veri) + "\n").encode("utf-8"))

    kaydet(satirlar[:i] + satirlar[i+1:])
    reddet(a, "dosya kümesi")
    kaydet(satirlar + [satirlar[i]])
    reddet(a, "çift kayıt")
    bozuk = satirlar.copy()
    bozuk[i] = bozuk[i].replace("hello.kem", "olmayan82.kem")
    kaydet(bozuk)
    reddet(a, "silindi")
    bozuk[i] = satirlar[i].replace("\t", "\t0", 1)
    kaydet(bozuk)
    reddet(a, "değişti")
    # Başka bir dosyanın karmasıyla başlayan zincir kabul edilmemeli.
    alan = satirlar[i].split("\t")
    if len(alan[1]) != 64:
        raise AssertionError("ilk karma yok")
    alan[1] = "="
    bozuk[i] = "\t".join(alan)
    kaydet(bozuk)
    reddet(a, "ilk kaynak karması eksik")
    bozuk = satirlar.copy()
    for ad, kip, eski, yeni in [
        ("cg1_bolme.kem", "çalışma", "\tboş\t", "\t-\t"),
        ("cg1_aritmetik.kem", "çalışma", "\t42\t", "\t41\t"),
        ("hello.kem", "çalışma", "Merhaba", "MerhabX"),
        ("tc120_05_bom.kem", "tanı", "T002:2:30", "T002:2:31"),
        ("cg1_aritmetik.kem", "yapı", '"volatile":0', '"volatile":1'),
        ("cg8_boyut.kem", "bölge", '"dizi":"Y"', '"dizi":"C"'),
        ("cg_sabitsure.kem", "bariyer", '"csdb":10', '"csdb":11'),
        ("birim/os", "çıplak", '"noredzone":0', '"noredzone":1'),
    ]:
        j, = [j for j, s in enumerate(satirlar) if s.split("\t")[0].endswith(ad)
              and s.split("\t")[2] == kip]
        if satirlar[j].count(eski) != 1:
            raise AssertionError(ad)
        bozuk[j] = satirlar[j].replace(eski, yeni)
    kaydet(bozuk)
    fark = reddet(a, "tazele")
    degisen = {"-" + b for b, s in zip(bozuk, satirlar) if s != b}
    if len(degisen) != 8 or degisen != {s for s in fark if s.startswith("-") and not s.startswith("---")}:
        raise AssertionError(fark[:8])
    print("5 üyelik/kaynak ve 8 ayrı sonuç bozulması yakalandı")


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--derleyici", required=True)
    with TemporaryDirectory(dir="build") as d:
        sina(p.parse_args().derleyici, Path(d))
