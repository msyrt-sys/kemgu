"""Linux arşivinin üretimini ve depodan bağımsız kullanımını sına."""
from hashlib import sha256
from pathlib import Path
import platform
import subprocess
import sys
import tarfile
from tempfile import TemporaryDirectory

KOK = Path(__file__).resolve().parents[2]
AD = f"kemgu-ilk-1.0.0-aday1-{platform.machine()}-linux"


def dogrula(kosul, neden):
    if not kosul:
        raise ValueError(neden)


def uret(dizin):
    subprocess.run([sys.executable, "-IB", KOK / "tools/kurulum/paket.py",
                    "--cikti", dizin], check=True)
    return dizin / (AD + ".tar.gz")


def ac(ilk, diger, dizin):
    dogrula(ilk.read_bytes() == diger.read_bytes(), "İki arşiv farklı")
    with tarfile.open(ilk) as tar:
        adlar = tar.getnames()
        dogrula(adlar == sorted(set(adlar)), "Sıra veya tekrar")
        for uye in tar:
            dogrula(uye.isfile() and uye.name.startswith(AD + "/")
                    and ".." not in Path(uye.name).parts and not any(
                        (uye.uid, uye.gid, uye.uname, uye.gname, uye.mtime)), uye.name)
        tar.extractall(dizin, filter="data")
    kok = dizin / AD
    dosyalar = {p.relative_to(kok).as_posix() for p in kok.rglob("*") if p.is_file()}
    ozet = "".join(f"{sha256((kok / ad).read_bytes()).hexdigest()}  {ad}\n"
                   for ad in sorted(dosyalar - {"SHA256SUMS"}))
    dogrula(ozet.encode() == (kok / "SHA256SUMS").read_bytes(), "Özet veya liste farklı")
    kitaplik = {p.relative_to(KOK).as_posix() for d in ("stdlib", "kütüphane")
                for p in (KOK / d).rglob("*.kem")}
    gerekli = {"bin/kemgu", "kemgu", "runtime/kdl_runtime.o", "editor/kemgu.vsix",
               "bicim.py", "ornekler/ilk.kem", "ornekler/sirala.kem",
               "ornekler/proje/ana.kem", "ornekler/proje/tutar.kem"}
    dogrula(gerekli | kitaplik <= dosyalar, (gerekli | kitaplik) - dosyalar)
    print(f"Arşiv OK · {len(dosyalar)} dosya · {len(kitaplik)} modül · {ilk.stat().st_size} bayt")
    return kok


def ana():
    with TemporaryDirectory(prefix="kurulum244-") as td:
        dizin = Path(td).resolve()
        kok = ac(uret(dizin / "a"), uret(dizin / "b"), dizin)
        print("KURULUM244 OK", kok.name)


if __name__ == "__main__":
    ana()
