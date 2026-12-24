"""Kurulumun konak adımlarını paket kurmadan, boş bir yerel klonda sına."""
import os
from pathlib import Path
import re
import shlex
import shutil
import subprocess
import tempfile

KILAVUZ = Path("belgeler/KEMGU_Kurulum.md")
ORTAK = {"bash": "bash sh", "coreutils": "uname mkdir cp rm mv head",
         "sed": "sed", "grep": "grep", "diffutils": "cmp", "git": "git"}
UCRT = "mingw-w64-ucrt-x86_64-"
CLANG = "mingw-w64-clang-x86_64-"
PAKET = {
    "linux": dict(ORTAK, make="make", python3="python3", clang="clang", gcc="gcc",
                  binutils="as ld", **{"libc6-dev": ""}),
    "windows": {**ORTAK, UCRT+"make": "mingw32-make", UCRT+"gcc": "gcc as ld",
                UCRT+"python": "python3", CLANG+"clang": "clang", CLANG+"compiler-rt": ""},
}
KUR = {"linux": "sudo apt-get install ", "windows": "pacman -S --needed "}
BLOK = re.compile(r"^<!-- kurulum (\w+) (\w+) -->\n```bash\n(.+?)\n```$", re.M | re.S)


def oku():
    metin = KILAVUZ.read_text(encoding="utf-8")
    bloklar = BLOK.findall(metin)
    if ([(a, b) for a, b, _ in bloklar] !=
            [(a, b) for a in PAKET for b in ("paket", "derle")] + [("ortak", "çalıştır")]
            or metin.count("```bash") != len(bloklar)):
        raise ValueError("Kurulum blokları eksik, işaretsiz veya yinelenmiş")
    kod = {(a, b): c for a, b, c in bloklar}
    for ad, paketler in PAKET.items():
        komut = kod[ad, "paket"]
        if not komut.startswith(KUR[ad]) or sorted(komut[len(KUR[ad]):].split()) != sorted(paketler):
            raise ValueError(f"{ad} paketleri araç listesiyle uyuşmuyor")
    ornek = kod["ortak", "çalıştır"]
    oku_beni = Path("README.md").read_text(encoding="utf-8")
    if ornek.split("\n", 1)[1] != oku_beni.split("```bash\n")[1].split("\n```")[0]:
        raise ValueError("README derleme adımları kılavuzdan farklı")
    return kod


def sinama():
    kod = oku()
    ad = "windows" if os.name == "nt" else "linux"
    Path("build").mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory(dir="build", prefix="tohum-") as td:
        yol = Path(td).resolve()
        depo = yol / "depo"
        arac = yol / "bin"
        arac.mkdir()
        bash = shutil.which("bash")
        for paket, adlar in PAKET[ad].items():
            for isim in adlar.split():
                hedef = shutil.which(isim)
                if not hedef:
                    raise ValueError(f"{paket} aracı eksik: {isim}")
                if os.name == "nt":
                    # MSYS DLL'leri asıl ikilinin yanında kalsın.
                    konum = subprocess.check_output(["cygpath", "-u", hedef], text=True).strip()
                    (arac / isim).write_text('#!/bin/bash\nexec ' + shlex.quote(konum) + ' "$@"\n',
                                              encoding="utf-8", newline="\n")
                else:
                    (arac / isim).symlink_to(hedef)
        subprocess.run(["git", "clone", "--local", "--quiet", ".", depo], check=True)
        if (depo / "build").exists():
            raise ValueError("Temiz klonda build dizini var")
        ortam = {k: os.environ[k] for k in ("HOME", "SystemRoot", "TEMP", "TMP", "MSYSTEM")
                 if k in os.environ}
        ortam.update(PATH=str(arac), LANG="C.UTF-8", PYTHONUTF8="1")
        derle = kod[ad, "derle"]
        if os.name == "nt":
            # Dizinin tamamı yerine yalnız seçilen araçlar öne alınır.
            on = "export PATH=/clang64/bin:/ucrt64/bin:$PATH\n"
            if not derle.startswith(on):
                raise ValueError("Windows araç sırası değişti")
            derle = derle[len(on):]
        for komut in (derle, kod["ortak", "çalıştır"]):
            sonuc = subprocess.run([bash, "--noprofile", "--norc", "-eu", "-o", "pipefail", "-c", komut],
                                   cwd=depo, env=ortam, check=True, stdout=subprocess.PIPE, timeout=420)
        kaynak = (depo / "ilk.kem").read_text(encoding="utf-8")
        if (sonuc.stdout.replace(b"\r\n", b"\n") != b"42\n" or
                f"```kemgu\n{kaynak}```" not in Path("README.md").read_text(encoding="utf-8")):
            raise ValueError(f"İlk program veya çıktı farklı: {sonuc.stdout!r}")
        print(f"Temiz klon {ad}: tohum → ilk.kem → 42")


if __name__ == "__main__":
    sinama()
