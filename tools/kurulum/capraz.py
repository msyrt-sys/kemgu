"""x86_64 Linux için derleyiciyi üret. Son bağı hedefteki libc ile kur."""
from pathlib import Path
import struct
import subprocess
import sys
from tempfile import TemporaryDirectory

sys.path.insert(0, str(Path(__file__).resolve().parent))
from paket import KOK, SURUM, arsiv, denetle, oku, ortak, ozetle

AD = f"kemgu-ilk-{SURUM}-x86_64-linux"
HEDEF = "x86_64-pc-linux-gnu"
KAYNAKLAR = ("kdl_runtime.c", "kdl_bolge.c", "kdl_bolge.h", "kdl_dizi.inc")


def elf(veri):
    # ELF64, küçük uçlu, ET_REL, EM_X86_64. Gömülü varsayılan hedef de Linux olmalı.
    if (veri[:7] != b"\x7fELF\x02\x01\x01" or veri[16:20] != b"\x01\0\x3e\0"
            or HEDEF.encode() + b"\0" not in veri):
        raise ValueError("x86_64 Linux derleyici nesnesi bekleniyor")
    # ELF64 başlığındaki bölüm tablosu dosyanın içinde kalmalı.
    baslik = struct.Struct("<16sHHIQQQIHHHHHH")
    if len(veri) < baslik.size:
        raise ValueError("Eksik ELF başlığı")
    _, _, _, _, _, _, tablo, _, boy, _, _, adim, sayi, adlar = baslik.unpack_from(veri)
    if (boy != baslik.size or tablo < boy or adim != struct.calcsize("<IIQQQQIIQQ")
            or not 0 < adlar < sayi or tablo + adim * sayi > len(veri)):
        raise ValueError("Geçersiz ELF bölüm tablosu")


def nesne(ara):
    # Konak şablonunu yalnız geçici ağaçta aç. --mimari x86_64 Windows seçer.
    kaynak = ara / "selfhost"
    kaynak.mkdir()
    (kaynak / "codegen.kem").write_bytes(oku("selfhost/codegen.kem"))
    sablon = oku("selfhost/konak.kem.in")
    (kaynak / "konak.kem").write_bytes(
        sablon.replace(b"@ARCH@", b"x86_64").replace(b"@TRIPLE@", HEDEF.encode()))
    with (ara / "kemgu.ll").open("wb") as f:
        subprocess.run([KOK / "build/kemgu", "--llvm", "--tahliye", "selfhost/codegen.kem"],
                       cwd=ara, stdout=f, check=True)
    subprocess.run(["clang", "--target=" + HEDEF, "-Wno-override-module", "-fPIC",
                    "-O0", "-c", "kemgu.ll", "-o", "kemgu.o"], cwd=ara, check=True)
    veri = (ara / "kemgu.o").read_bytes()
    elf(veri)
    return veri


def uret(dizin):
    denetle()
    dizin.mkdir(parents=True, exist_ok=True)
    yol = dizin / (AD + ".tar.gz")
    with TemporaryDirectory(dir=dizin) as td:
        ara = Path(td)
        paket = ortak()
        paket["kurucu.sh"] = (0o644, paket["kur.sh"][1])
        paket["kur.sh"] = (0o755, oku("tools/kurulum/kur-capraz.sh"))
        paket["bin/kemgu.o"] = (0o644, nesne(ara))
        for ad in KAYNAKLAR:
            paket["runtime/" + ad] = (0o644, oku("runtime/" + ad))
        paket["bagla.py"] = (0o644, oku("tools/kurulum/bagla.py"))
        arsiv(ara / yol.name, AD, ozetle(paket))
        (ara / yol.name).replace(yol)
    return yol


if __name__ == "__main__":
    print(uret(KOK / "build"))
