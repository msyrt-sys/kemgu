"""Dil tanımındaki her kuralı iki ayrı derleyiciyle sına."""
from pathlib import Path
import re
import subprocess
import tempfile

from ornek_denetle import Ornek, dene, calistir, KOD

DIZIN = Path("belgeler/dil")
TANIM = DIZIN / "KEMGU_Dil_Tanimi_1.0.md"
KIMLIK = r"DT-(?:SOZ|SOZDIZIM|TIP|MOD|BEL|ES|CAL|YER)-\d{3}"
BASLIK = re.compile(rf"^### ({KIMLIK}) (.+)$", re.M)
ORNEK = re.compile(
    rf"^<!-- (?:kos cikis=(\d+)|ret ({KOD}) satir=([1-9]\d*)) -->\n"
    r"^\x60{3}kemgu\n((?:(?!^\x60{3}).+\n|^\n)+?)^\x60{3}$"
    r"(?:\n^\x60{3}cikti\n((?:(?!^\x60{3}).*\n)*?)^\x60{3}$)?", re.M)


def oku(metin):
    kurallar = {}
    for parca in re.split(r"(?=^### )", metin, flags=re.M):
        baslik = BASLIK.match(parca)
        if not baslik and not parca.startswith("### ") and "\x60\x60\x60kemgu" not in parca:
            continue
        if not baslik or baslik[1] in kurallar:
            raise ValueError(f"Kimlik eksik veya yinelenmiş: {parca.splitlines()[0]}")
        kimlik = baslik[1]
        ornekler = kurallar[kimlik] = []
        for cikis, kod, satir, kaynak, cikti in (m.groups() for m in ORNEK.finditer(parca)):
            if (cikis is None) != (cikti is None):
                raise ValueError(f"{kimlik} çıktı bloğu yanlış")
            ornekler.append((Ornek(kimlik, kaynak, "ret" if kod else "kos", kod or cikis, cikti), satir))
        if (len(ornekler) != parca.count("\x60\x60\x60kemgu")
                or {o.tur for o, _ in ornekler} != {"kos", "ret"}):
            raise ValueError(f"{kimlik} geçerli ve geçersiz örnek gerekli")
    if not kurallar:
        raise ValueError("Kural yok")
    return kurallar


def denetle():
    kurallar = oku(TANIM.read_text(encoding="utf-8"))
    hatalar = []
    sayi = 0
    for kimlik, ornekler in kurallar.items():
        for o, satir in ornekler:
            for ad in ("kemgu", "codegen"):
                with tempfile.TemporaryDirectory(dir="build") as td:
                    try:
                        dene(o, ad, Path(td))
                        if satir:
                            sonuc = calistir([f"build/{ad}", "--checkdump", Path(td) / "ornek.kem"],
                                             stderr=subprocess.STDOUT)
                            if not re.search(rf"^{o.beklenen}\t{satir}\t\d+$", sonuc.stdout, re.M):
                                raise ValueError(f"{o.beklenen}:{satir} bekleniyor, gelen {sonuc.stdout!r}")
                        sayi += 1
                    except (ValueError, OSError, subprocess.SubprocessError) as hata:
                        hatalar.append(f"{kimlik} {ad} {hata}")
    if hatalar:
        raise ValueError("\n".join(hatalar))
    print(f"Dil tanımı geçti. {len(kurallar)} kural, {sayi} doğrulama (kemgu + codegen).")


if __name__ == "__main__":
    try:
        denetle()
    except ValueError as hata:
        raise SystemExit(str(hata))
