"""Ders eşlemelerini ve çözüm sayfaları dahil bütün kitap örneklerini doğrula."""

import re
import sys
from collections import Counter
from pathlib import Path
from tempfile import TemporaryDirectory

from dilsinama110_ortak import DER, EK, RT, karsilastir, kos, oku

sys.path.insert(0, str(Path("tools/belge").resolve()))
import ornek_denetle as kitap

KOK = Path("belgeler/kitap")


def denetle():
    tanim = oku("belgeler/dil/KEMGU_Dil_Tanimi_1.0.md")
    kurallar = re.findall(r"^### (DT-[A-Z]+-\d+) (.+)$", tanim, re.MULTILINE)
    dizin = oku(KOK / "dizin/kurallar.md")
    if not kurallar or len(kurallar) != len({k for k, _ in kurallar}):
        raise ValueError("Kural listesi boş veya tekrarlı")
    if Counter(re.findall(r"^\[(DT-[A-Z]+-\d+)\]", dizin, re.MULTILINE)) != Counter(
        k for k, _ in kurallar
    ):
        raise ValueError("Kural dizini tanımla uyuşmuyor")
    for kod, ad in kurallar:
        sol = f"[{kod}](../../dil/KEMGU_Dil_Tanimi_1.0.md#{kod.lower()}) | {ad} | "
        satir = next((s for s in dizin.splitlines() if s.startswith(sol)), "")
        es = re.search(r"\[([0-9]{2}-[a-z0-9-]+)\]\(\.\./\1\.md\)$", satir)
        if not es or not kitap.oku(KOK / (es[1] + ".md")):
            raise ValueError(f"{kod} için ders veya örnek eksik")
    ornekler = []
    for p in sorted(KOK.rglob("*.md")):
        s = oku(p)
        if re.search(r"^\s*```(?:kemgu|cikti)\s*$", s, re.MULTILINE):
            ornekler.extend(kitap.oku(p))
    adet = Counter(o.tur for o in ornekler)
    if adet["parca"] or not adet["kos"] or not adet["ret"]:
        raise ValueError(adet)
    print(len(kurallar), "kural", dict(adet), flush=True)
    return ornekler


def dene(o):
    with TemporaryDirectory(dir="build") as td:
        d = Path(td)
        if o.tur == "ret":
            kitap.dene(o, "kemgu", d)
            return
        kaynak = kitap.kaynaklari_yaz(o.kaynak, d)
        kos([DER, "--check", kaynak])
        ll = d / "ornek.ll"
        ll.write_bytes(kos([DER, "--llvm", kaynak]))
        exe = d / ("ornek" + EK)
        kos(["clang", "-O2", ll, RT, "-lm", "-lpthread", "-o", exe])
        sonuc = kos([exe], program=True, beklenen=int(o.beklenen))
        karsilastir(o.yer, sonuc, o.cikti.encode())


if __name__ == "__main__":
    ornekler = denetle()
    if "--kos" in sys.argv:
        for o in ornekler:
            dene(o)
        print("Kitap -O2 OK", len(ornekler))
