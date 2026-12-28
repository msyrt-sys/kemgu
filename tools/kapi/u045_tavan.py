#!/usr/bin/env python3
"""C --check'in dosya başına alan gizliliği ihlali sayısını göç tabanıyla karşılaştırır.

[D-926] D7c2 2. adım: U045 uyarısı T045 HATASINA dönüştü; kapı artık `hata[T045]:` sayar (ad tarihî).
Taban boştur: kapsam içinde gizli alana modül dışından erişim çıkarsa kırmızı."""
import argparse
import os
from pathlib import Path, PurePosixPath
import subprocess
import sys

KOK = Path(__file__).resolve().parents[2]
TABAN = Path("test/olcum/u045_taban.tsv")
# Bilerek hatalı örnekler; hükümlerini kendi kapıları ölçer (kural_korpus: calistir_kural_korpus, cli_korpus: calistir_cli_kahin, inceleme: calistir_inceleme).
FIKSTURLER = {"test/moduller", "test/cg_korpus", "test/check_korpus", "test/kural_korpus", "test/cli_korpus", "test/inceleme"}


def kem_dosyalari(kok, *, izlenmeyen=False):
    if (kok / ".git").exists():
        kip = ["--cached", "--others", "--exclude-standard"] if izlenmeyen else []
        cikti = subprocess.check_output(["git", "ls-files", "-z", *kip, "--", "*.kem"], cwd=kok)
        yollar = set(cikti.decode("utf-8").split("\0")) - {""}
    else:
        # Kapı-yüzey haritası arşiv kopyasında da çalışır.
        yollar = {p.relative_to(kok).as_posix() for p in kok.rglob("*.kem")
                  if p.relative_to(kok).parts[0] != "build"}
        yollar.discard("selfhost/konak.kem")
    for yol in sorted(yollar):
        if (FIKSTURLER.isdisjoint(p.as_posix() for p in PurePosixPath(yol).parents)
                and (kok / yol).is_file()):
            yield yol


def tara(derleyici, dosyalar):
    sayilar = {}
    hatali = 0
    for yol in dosyalar:
        kosum = subprocess.run([derleyici, "--check", yol], cwd=KOK, capture_output=True)
        sonuc = kosum.stdout.splitlines()
        # Negatif örnekler ve birleşik derlemeye ait parçalar HATA döndürebilir.
        # Derleyicinin tanı özeti yoksa tarama başarısızdır (çökme, eksik ikili vb.).
        ozet = "OK: " if kosum.returncode == 0 else "HATA: "
        if (kosum.returncode not in (0, 1) or not sonuc
                or not sonuc[-1].startswith(ozet.encode("ascii"))):
            raise RuntimeError(f"{yol}: --check tamamlanmadı (rc={kosum.returncode}): "
                               f"{os.fsdecode(kosum.stderr).strip()}")
        hatali += kosum.returncode
        sayi = sum(satir.startswith(b"hata[T045]:") for satir in kosum.stderr.splitlines())   # [D-926]
        if sayi:
            sayilar[yol] = sayi
    return sayilar, hatali


def tabani_oku(dosya):
    sayilar = {}
    for no, satir in enumerate(dosya.read_text(encoding="utf-8").splitlines(), 1):
        yol, ayir, deger = satir.partition("\t")
        if not ayir or not yol or yol in sayilar or not deger.isascii() or not deger.isdecimal() or int(deger) == 0:
            raise ValueError(f"{TABAN}:{no}: benzersiz dosya ve pozitif U045 sayısı bekleniyor")
        sayilar[yol] = int(deger)
    return sayilar


def karsilastir(taban, simdi):
    fark = False
    for yol in sorted(taban.keys() | simdi.keys()):
        once, sonra = taban.get(yol, 0), simdi.get(yol, 0)
        if sonra > once:
            print(f"{yol}: U045 tavanı aşıldı ({once} → {sonra})", file=sys.stderr)
        elif sonra < once:
            print(f"{yol}: U045 tabanı bayat ({once} → {sonra}); --yaz ile yenileyin", file=sys.stderr)
        else:
            continue
        fark = True
    return int(fark)


def main():
    secenekler = argparse.ArgumentParser(description=__doc__)
    secenekler.add_argument("--derleyici", type=Path, default=Path("build/kemgu"))
    secenekler.add_argument("--yaz", action="store_true")
    secim = secenekler.parse_args()
    try:
        dosyalar = list(kem_dosyalari(KOK, izlenmeyen=True))
        if not dosyalar:
            raise RuntimeError("Taranacak .kem dosyası bulunamadı")
        sayilar, hatali = tara(KOK / secim.derleyici, dosyalar)
        print(f"T045 (alan gizliliği, eski U045): {len(dosyalar)} dosya tarandı, {len(sayilar)} dosyada "
              f"{sum(sayilar.values())} ihlal ({hatali} --check tanı hatası)")
        dosya = KOK / TABAN
        if secim.yaz:
            dosya.write_text("".join(f"{yol}\t{sayi}\n" for yol, sayi in sayilar.items()),
                             encoding="utf-8", newline="\n")
            print(f"Yazıldı: {TABAN}")
            return 0
        return karsilastir(tabani_oku(dosya), sayilar)
    except (OSError, RuntimeError, ValueError, subprocess.CalledProcessError) as hata:
        print(f"U045 taraması başarısız: {hata}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
