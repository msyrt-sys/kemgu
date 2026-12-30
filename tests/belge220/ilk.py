"""İlk programı kaynak kopyasında, boş ev dizini ve yeni ürünlerle çalıştır."""
from pathlib import Path
import argparse
import os
import re
import shutil
import subprocess
import sys
import tempfile

sys.path[:0] = [str(Path(__file__).resolve().parent), str(Path("tools/kapi").resolve())]
from kitap import kirmizi
import kurulum

KOK = Path("README.md")


def plan(beni, kilavuz):
    kaynak, = re.findall(r"^```kemgu\n(.*?)^```$", beni, re.M | re.S)
    ilk, = re.findall(r"^```cikti\n(\d+)\n```$", beni, re.M)
    eski, yeni = re.search(r"Şimdi `(\d+)` yerine `(\d+)` yaz", beni).groups()
    son, = re.findall(r"Bu kez `(\d+)` görmelisin", beni)
    sonuc = re.search(r"önce `(\d+)`, örnekteki değişiklikten\s+sonra `(\d+)`", kilavuz)
    if (not sonuc or sonuc.groups() != (ilk, son) or ilk == son
            or f"ekrana `{ilk}` yazar" not in beni):
        raise ValueError("Yazılı çıktılar uyuşmuyor")
    if kaynak.count(f"= {eski};") != 1 or eski == yeni or len(kaynak.splitlines()) != 5:
        raise ValueError("İlk düzenleme uygulanamıyor")
    return [(kaynak, ilk), (kaynak.replace(f"= {eski};", f"= {yeni};"), son)]


def temiz(depo):
    for ad in ("build", "ilk.kem"):
        if (depo / ad).exists():
            raise ValueError("Kirli başlangıç " + ad)


def dene(depo, ev, tarif, ornekler):
    temiz(depo)
    konak = "windows" if os.name == "nt" else "linux"
    ortam = {k: os.environ[k] for k in ("PATH", "SystemRoot", "TEMP", "TMP", "MSYSTEM") if k in os.environ}
    ortam.update(HOME=str(ev), USERPROFILE=str(ev), PYTHONUTF8="1", LANG="C.UTF-8")
    for paket, araclar in kurulum.PAKET[konak].items():
        for arac in araclar.split():
            if not shutil.which(arac):
                raise ValueError(f"{paket} için {arac} eksik")
    komut = tarif[konak, "derle"]
    if konak == "linux" and komut != "make all build/kdl_runtime.o":
        raise ValueError("Linux kurulum komutu farklı")

    def kos(satir):
        return subprocess.run(["bash", "--noprofile", "--norc", "-eu", "-o", "pipefail", "-c", satir],
                              cwd=depo, env=ortam, stdout=subprocess.PIPE, check=True,
                              timeout=600).stdout.replace(b"\r\n", b"\n")

    kos(komut)
    if not (depo / "build/tohum.ll").stat().st_size or not (depo / "build/kdl_runtime.o").stat().st_size:
        raise ValueError("Tohum veya çalışma zamanı boş")
    for kaynak, bekle in ornekler:
        for ad in ("ilk.ll", "ilk.exe"):
            (depo / "build" / ad).unlink(missing_ok=True)
        (depo / "ilk.kem").write_bytes(kaynak.encode())
        gelen = kos(tarif["ortak", "çalıştır"])
        if gelen != (bekle + "\n").encode():
            raise ValueError(f"Çıktı farklı {bekle} {gelen!r}")
        print(f"Temiz kopya · {konak} · {bekle}")
    kurulum.sunucu(tarif["ortak", "sunucu"], depo, ortam)
    print("Dil sunucusu açıldı ve kapandı")


if __name__ == "__main__":
    komut = argparse.ArgumentParser(description=__doc__)
    komut.add_argument("--metin", action="store_true", help="Yalnız tarif ve bozmalar")
    ayar = komut.parse_args()
    beni = KOK.read_text(encoding="utf-8")
    belge = kurulum.GIRIS.read_text(encoding="utf-8")
    ornekler = plan(beni, belge)
    tarif = kurulum.oku()
    kirmizi(lambda: plan(beni.replace("Bu kez `21`", "Bu kez `42`"), belge), "Yazılı çıktılar")
    kirmizi(lambda: plan(beni.replace("Şimdi `6`", "Şimdi `5`"), belge), "İlk düzenleme")
    with tempfile.TemporaryDirectory(dir="build", prefix="ilk220-") as td:
        kok = Path(td).resolve()
        depo, ev = kok / "depo", kok / "ev"
        ev.mkdir()
        depo.mkdir()
        (depo / "build").mkdir()
        kirmizi(lambda: temiz(depo), "Kirli başlangıç")
        (depo / "build").rmdir()
        if ayar.metin:
            print("Kurulum tarifi ve ilk düzenleme tutarlı")
            sys.exit(0)
        subprocess.run(["git", "checkout-index", "--all", "--prefix=" + depo.as_posix() + "/"],
                       check=True, timeout=120)
        for p in (KOK, kurulum.GIRIS):
            if (depo / p).read_bytes() != p.read_bytes():
                raise ValueError(f"Kurulum kaynağı dizinden farklı {p}")
        dene(depo, ev, tarif, ornekler)
