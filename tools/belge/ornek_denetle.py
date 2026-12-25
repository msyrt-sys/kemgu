"""Markdown örneklerini KEMGU ile denetle. Depo kökünden çağrılır."""
import argparse
from dataclasses import dataclass
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile

KOD = r"[A-Z]+[0-9]{3}[a-z]?"


@dataclass
class Ornek:
    yer: str
    kaynak: str
    tur: str
    beklenen: str
    cikti: str = ""


def blok(satirlar, i, yer):
    bas = i + 1
    for son in range(bas, len(satirlar)):
        if satirlar[son].strip() == "```":
            return "".join(satirlar[bas:son]), son + 1
    raise ValueError(f"{yer} kapanmayan blok")


def oku(yol):
    satirlar = yol.read_text(encoding="utf-8").splitlines(keepends=True)
    ornekler = []
    i = 0
    while i < len(satirlar):
        ac = satirlar[i].strip()
        yer = f"{yol}:{i + 1}"
        if not ac.startswith("```"):
            i += 1
            continue
        etiket = satirlar[i - 1].strip() if i else ""
        kaynak, i = blok(satirlar, i, yer)
        if ac == "```cikti":
            raise ValueError(f"{yer} sahipsiz çıktı")
        if ac != "```kemgu":
            continue
        kos = re.fullmatch(r"<!-- kos cikis=(\d+) -->", etiket)
        ret = re.fullmatch(rf"<!-- ret ({KOD}) -->", etiket)
        parca = re.fullmatch(r"<!-- parca (.+) -->", etiket) or re.fullmatch(
            r"<!-- parca --> (.+)", etiket)
        if kos:
            while i < len(satirlar) and not satirlar[i].strip():
                i += 1
            if i == len(satirlar) or satirlar[i].strip() != "```cikti":
                raise ValueError(f"{yer} çıktı bloğu eksik")
            cikti, i = blok(satirlar, i, yer)
            ornekler.append(Ornek(yer, kaynak, "kos", kos[1], cikti))
        elif ret:
            ornekler.append(Ornek(yer, kaynak, "ret", ret[1]))
        elif parca and parca[1].strip():
            ornekler.append(Ornek(yer, kaynak, "parca", parca[1]))
        else:
            raise ValueError(f"{yer} etiket veya parça gerekçesi eksik")
    if not ornekler:
        raise ValueError(f"{yol} KEMGU örneği yok")
    return ornekler


def calistir(komut, **ek):
    return subprocess.run(komut, timeout=30, encoding="utf-8", stdin=subprocess.DEVNULL,
                          stdout=subprocess.PIPE, **ek)


def kaynaklari_yaz(kod, dizin):
    """Çok dosyalı örnekte ilk dosya giriş, kalanı kardeş modüllerdir."""
    parcalar = re.split(r"^// dosya: (.+)$", kod, flags=re.M)
    if len(parcalar) == 1:
        parcalar = ["", "ornek.kem", kod]
    if parcalar[0].strip():
        raise ValueError("Dosya başlığı ilk satırda olmalı")
    adlar = set()
    for ad, metin in zip(parcalar[1::2], parcalar[2::2]):
        if not re.fullmatch(r"[a-z][a-z0-9_]*\.kem", ad) or ad in adlar or not metin.strip():
            raise ValueError(f"Geçersiz dosya başlığı {ad}")
        adlar.add(ad)
        (dizin / ad).write_text(metin.lstrip("\n"), encoding="utf-8")
    return dizin / parcalar[1]


def dene(o, ad, dizin):
    derleyici = shutil.which(f"build/{ad}")
    if not derleyici:
        raise ValueError(f"build/{ad} bulunamadı")
    kaynak = kaynaklari_yaz(o.kaynak, dizin)
    kontrol = calistir([derleyici, "--check", kaynak], stderr=subprocess.STDOUT)
    metin = kontrol.stdout
    if o.tur == "ret":
        # [D-995] İki derleyici de aynı insan-okur çıktıyı ve çıkış kodunu verir.
        if kontrol.returncode != 1 or not re.search(rf"^hata\[{o.beklenen}\]:", metin, re.M):
            raise ValueError(f"{o.beklenen} bekleniyordu, rc={kontrol.returncode} {metin}")
        return
    if kontrol.returncode:
        raise ValueError(f"kontrol rc={kontrol.returncode} {metin}")
    ir = dizin / f"{ad}.ll"
    ikili = dizin / f"{ad}.exe"
    with ir.open("wb") as f:
        subprocess.run([derleyici, "--llvm", kaynak], stdout=f, check=True, timeout=30)
    subprocess.run(["clang", "-x", "ir", ir, "-x", "none", "build/kdl_runtime.o",
                    "-o", ikili], check=True, timeout=30)
    sonuc = calistir([ikili], stderr=subprocess.STDOUT)
    if (sonuc.returncode, sonuc.stdout) != (int(o.beklenen), o.cikti):
        raise ValueError(f"beklenen ({o.beklenen}, {o.cikti!r}), "
                         f"gelen ({sonuc.returncode}, {sonuc.stdout!r})")


def denetle(yollar):
    ornekler = [o for yol in yollar for o in oku(yol)]
    parca = sum(o.tur == "parca" for o in ornekler)
    if not ornekler or 10 * parca > len(ornekler):
        raise ValueError(f"parça sınırı %10, bulunan {parca}/{len(ornekler)}")
    hatalar = []
    for o in ornekler:
        if o.tur == "parca":
            continue
        with tempfile.TemporaryDirectory(dir="build") as td:
            for ad in ("codegen",):
                try:
                    dene(o, ad, Path(td))
                except (ValueError, OSError, subprocess.SubprocessError) as hata:
                    hatalar.append(f"{o.yer} {ad} {hata}")
    if hatalar:
        raise ValueError("\n".join(hatalar))
    ret = sum(o.tur == "ret" for o in ornekler)
    print(f"Kitap geçti: {len(ornekler)-parca-ret} koşum, {ret} ret, {parca} parça")


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("dosyalar", type=Path, nargs="+")
    try:
        dosyalar = p.parse_args().dosyalar
        denetle(dosyalar)
        if Path("belgeler/kitap/15-hatalar.md") in dosyalar:
            subprocess.run([sys.executable, "-B", "-X", "utf8", "tests/belge97/duzyazi.py"],
                           check=True, timeout=180)
        if Path("belgeler/kitap/16-programlar.md") in dosyalar:
            # Bölümdeki komutları gerçek giriş dosyalarıyla da sına.
            subprocess.run([sys.executable, "-B", "-X", "utf8", "tests/programlar/kapi.py"],
                           check=True, timeout=180)
    except (OSError, ValueError) as hata:
        raise SystemExit(str(hata))
