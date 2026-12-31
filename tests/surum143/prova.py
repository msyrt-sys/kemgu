"""Ayrı yapımları karşılaştır. Ardından yalnız paketlerle yalıtılmış oturum aç."""
from pathlib import Path
import os
import platform
import pwd
import shutil
import subprocess
import sys
import tarfile
import tempfile
from time import monotonic

KOK = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(KOK / "tools/surum"))
from derle import bellek
from paketle import LISTE, arsiv, icerik, paketle

SURUM = "1.0.0-aday1"


def sabotaj(dizin):
    for veri, neden in [(os.fsencode(Path.home()), "Ev dizini"), (b"/home/ornek/yol", "Ev dizini"),
                        (os.fsencode(pwd.getpwuid(os.getuid()).pw_name), "Kullanıcı adı"),
                        (b"deneme@example.org", "E-posta"),
                        ("192.168.0.9".encode("utf-16le"), "Yerel ağ adresi"),
                        (b"172.16.4.20", "Yerel ağ adresi"), (b"10.1.2.3", "Yerel ağ adresi")]:
        try:
            arsiv(dizin / "bozuk.tar.gz", "deneme", {"nesne": (0o644, b"\0" + veri)})
        except ValueError as hata:
            if not str(hata).startswith(neden):
                raise
            print("Ret OK", neden)
        else:
            raise ValueError(f"Sızıntı fark edilmedi: {neden}")
    liste = dizin / "liste"
    for satir, neden in [("eksik\tbulunmayan143", "Eksik"), ("../yol\tREADME.md", "Geçersiz")]:
        liste.write_bytes(f"dil\t644\t{satir}\n".encode())
        try:
            icerik(liste, dizin, SURUM)
        except ValueError as hata:
            if not str(hata).startswith(neden):
                raise
            print("Ret OK", neden)
        else:
            raise ValueError("Bozuk içerik listesi kabul edildi")


def denetle(dizin, diger):
    for tur, kok in [("dil", f"kemgu-{SURUM}-{platform.machine()}-linux"), ("os", f"kemgu-os-{SURUM}")]:
        ad = kok + ".tar.gz"
        if (dizin / ad).read_bytes() != (diger / ad).read_bytes():
            raise ValueError(f"Farklı arşivler: {ad}")
        satirlar = LISTE.read_text(encoding="utf-8").splitlines()
        beklenen = sorted(f"{kok}/{ad}" for tip, _, ad, _ in
                          (s.split("\t") for s in satirlar) if tip == tur)
        with tarfile.open(dizin / ad) as tar:
            if tar.getnames() != beklenen or any(
                    not t.isfile() or t.uid or t.gid or t.uname or t.gname or t.mtime for t in tar):
                raise ValueError(f"Üye sırası, türü veya üstverisi farklı: {ad}")
        print(ad, len(beklenen), "üye, iki arşiv bayt bayt aynı", flush=True)


def oturum(dizin):
    for ad in ("oturum.py", "konuk.py", "kurtarma.py", "duzenleyici.py"):
        shutil.copyfile(Path(__file__).with_name(ad), dizin / ad)
    shutil.copyfile(KOK / "belgeler/Kurulum_Paket.md", dizin / "Kurulum.md")
    arac = dizin / "arac"
    arac.mkdir()
    konak = os.environ.get("SURUM143_YALNIZ_KONAK") == "1"
    for ad in ("python3", "tar", "gzip", "sha256sum", "realpath", "cp", "uname", "clang", "ld.lld",
               "qemu-system-x86_64", "qemu-system-aarch64"):
        if konak and ad.startswith("qemu-system-"):
            continue
        (arac / ad).symlink_to(shutil.which(ad, path=os.defpath))
    ev = dizin / "İlk ev"
    (ev / ".local").mkdir(parents=True)
    bellek()
    subprocess.run(["clang", "-Wall", "-Wextra", "-Werror", Path(__file__).with_name("yalit.c"),
                    "-o", dizin / "yalit"], check=True)
    subprocess.run(["./yalit", "python3", "-B", "oturum.py", KOK / "Makefile",
                    *(["--yalniz-konak"] if konak else [])], cwd=dizin,
                   env=dict(HOME=str(ev), TMPDIR=str(ev), PATH=str(arac), LC_ALL="C.UTF-8",
                            PYTHONDONTWRITEBYTECODE="1"), check=True)


def ana():
    bas = monotonic()
    (KOK / "build").mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory(dir=KOK / "build", prefix="prova143-") as td:
        w = Path(td)
        sabotaj(w)
        bir, iki = w / "ilk üretim", w / "ikinci"
        paketle(SURUM, bir)
        paketle(SURUM, iki)
        denetle(bir, iki)
        oturum(bir)
    print(f"SÜRÜM143 OK · {monotonic()-bas:.1f} sn")


if __name__ == "__main__":
    ana()
