"""Kılavuzdaki tek oturumu yalıtılmış yollarla, kabuksuz çalıştır."""
from pathlib import Path
import shlex
import shutil
import subprocess
import tempfile


def oturum(metin, dizin):
    sonuc = []
    for satir in metin.splitlines():
        if not satir.startswith("$ "):
            continue
        komut = [str(dizin / a[6:]) if a.startswith(("build/hesap", "build/ornek")) else a
                 for a in shlex.split(satir[2:])]
        if komut[0] == "printf":
            if komut[2:] != [">", f"{dizin}/ornek/kutup.kem"]:
                raise ValueError(komut)
            with Path(komut[-1]).open("wb") as f:
                subprocess.run(komut[:2], stdout=f, check=True)
            continue
        if komut[0] not in ("python3", "node", "make", f"{dizin}/ornek/build/ornek"):
            raise ValueError(komut)
        p = subprocess.run(komut, check=True, capture_output=True, encoding="utf-8", timeout=90)
        sonuc.append(p.stdout)
    if (len(sonuc) != 10 or "Eklendi hesap" not in sonuc[3] or sonuc[7] != "42\n"
            or "GEÇTİ dene_sayi" not in sonuc[8] or "10000 " not in sonuc[9]
            or b"() -> tam32 {" not in (dizin / "ornek/kutup.kem").read_bytes()):
        raise ValueError(sonuc)
    print("Kılavuzdaki 11 komut geçti. Program 42 yazdı.")


if __name__ == "__main__":
    if not shutil.which("node"):
        print("ATLANDI (node yok): arac222 kılavuz")
        raise SystemExit(0)
    metin = Path("belgeler/araclar.txt").read_bytes().decode()
    with tempfile.TemporaryDirectory(dir="build") as td:
        oturum(metin, Path(td))
    with tempfile.TemporaryDirectory(dir="build") as td:
        try:
            oturum(metin.replace("hesap::sayi()", "hesap::yok()"), Path(td))
        except subprocess.CalledProcessError as e:
            if "derle" not in e.cmd or "Kitaplık derlenemedi" not in e.stderr:
                raise
            print("Kılavuzun hatalı çağrısı derleme adımında reddedildi.")
        else:
            raise ValueError("Bozuk örnek kabul edildi")
