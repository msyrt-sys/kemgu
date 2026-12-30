"""Hazır konak derleyicisiyle çevrimdışı Linux ilk saat arşivini üret."""
import argparse
from hashlib import sha256
from io import BytesIO
from zipfile import ZipFile
import os
from pathlib import Path
import platform
import re
import subprocess
import sys
from tempfile import TemporaryDirectory

KOK = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(KOK / "tools/kurulum"), str(KOK / "tools/surum")]
from clang_denetle import denetle
from paketle import arsiv
from vsix import vsix

SURUM = "1.0.0-aday1"
AD = f"kemgu-ilk-{SURUM}-{platform.machine()}-linux"


def oku(ad):
    yol = KOK / ad
    if yol.resolve() != yol or not yol.is_file() or not yol.stat().st_size:
        raise ValueError(f"Eksik, boş veya bağlı girdi: {ad}")
    return yol.read_bytes()


def ornek(ad):
    return re.findall(rb"^```kemgu\n(.*?)^```$", oku(ad), re.M | re.S)[0]


def uzanti():
    # Depodaki bağımsız VSIX'i değiştirmeden kurulu oturuma iki sağlayıcı ekle.
    cikti = BytesIO()
    with ZipFile(BytesIO(vsix())) as giris, ZipFile(cikti, "w") as hedef:
        for uye in giris.infolist():
            veri = giris.read(uye)
            if uye.filename == "extension/istemci.js":
                nokta = b"    baslat();\n    let kapanis;"
                if veri.count(nokta) != 1:
                    raise ValueError("İstemci başlangıcı değişmiş")
                veri = veri.replace(nokta, oku("tools/kurulum/saglayicilar.js") + nokta)
            hedef.writestr(uye, veri)
    return cikti.getvalue()


def icerik(ara):
    # Kök yapımın hata ayıklama bilgili nesnesinde yerel yollar bulunabilir.
    denetle()
    nesne = ara / "kdl_runtime.o"
    subprocess.run(["clang", "-std=c11", "-O3", "-c", "runtime/kdl_runtime.c",
                    "-o", nesne], cwd=KOK, check=True)
    paket = ortak()
    paket["bin/kemgu"] = (0o755, oku("build/kemgu"))
    paket["runtime/kdl_runtime.o"] = (0o644, nesne.read_bytes())
    return ozetle(paket)


def ortak():
    paket = {
        "Kurulum.md": (0o644, oku("tools/kurulum/Kurulum.md")),
        "SURUM": (0o644, (SURUM + "\n").encode()),
        "kemgu": (0o755, oku("tools/kurulum/kemgu")),
        "kur.sh": (0o755, oku("tools/surum/kur.sh")),
        "clang_denetle.py": (0o644, oku("tools/kurulum/clang_denetle.py")),
        "komut.py": (0o644, oku("tools/surum/kemgu")),
        "kemgu_sozcukler.json": (0o644, oku("tools/editor/kemgu_sozcukler.json")),
        **{ad: (0o644, oku("tools/lsp/" + ad)) for ad in ("sunucu.py", "belge.py", "sorgu.py")},
        "bicim.py": (0o644, oku("tools/arac222/bicim.py")),
        "editor/settings.json": (0o644, oku("tools/kurulum/settings.json")),
        "editor/kemgu.vsix": (0o644, uzanti()),
        "ornekler/ilk.kem": (0o644, ornek("README.md")),
        "ornekler/sirala.kem": (0o644, ornek("belgeler/kitap/12-stdlib.md")),
    }
    # Öğreticideki iki dosya aynı kod bloğunda. Başka örneğe kaymayı reddet.
    bas, ana, tutar = re.split(rb"^// dosya: [a-z]+\.kem\n",
                              ornek("belgeler/kitap/14-proje.md"), flags=re.M)
    if bas or not ana or not tutar:
        raise ValueError("Proje örneği değişmiş.")
    paket["ornekler/proje/ana.kem"] = (0o644, ana)
    paket["ornekler/proje/tutar.kem"] = (0o644, tutar)
    # Yerel denemeleri ve izlenmeyen dosyaları pakete alma.
    yollar = subprocess.check_output(["git", "ls-files", "-z", "--", "stdlib/*.kem",
                                      "kütüphane/*.kem"], cwd=KOK)
    for ad in yollar.decode().rstrip("\0").split("\0"):
        paket[ad] = (0o644, oku(ad))
    return paket


def ozetle(paket):
    toplam = "".join(f"{sha256(veri).hexdigest()}  {ad}\n"
                     for ad, (_, veri) in sorted(paket.items()))
    paket["SHA256SUMS"] = (0o644, toplam.encode())
    return paket


def paketle(hedef):
    hedef = hedef.resolve()
    hedef.mkdir(exist_ok=True, parents=True)
    yol = hedef / (AD + ".tar.gz")
    with TemporaryDirectory(dir=hedef) as td:
        ara = Path(td)
        arsiv(ara / yol.name, AD, icerik(ara))
        os.replace(ara / yol.name, yol)
    return yol


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--cikti", type=Path, default=KOK / "build")
    print(paketle(p.parse_args().cikti))
