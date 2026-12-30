"""Linux arşivinin üretimini ve depodan bağımsız kullanımını sına."""
from hashlib import sha256
from pathlib import Path
import os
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


def kos(dizin, ortam, *komut, hata=None):
    r = subprocess.run(komut, cwd=dizin, env=ortam, capture_output=True,
                       stdin=subprocess.DEVNULL, timeout=10)
    if hata is None:
        dogrula(r.returncode == 0, (komut, r.returncode, r.stderr.decode()))
    else:
        dogrula(r.returncode == 1 and hata in r.stderr.decode() and not r.stdout,
                (komut, hata, r.returncode, r.stderr.decode()))
    return r.stdout


def kurulum(kok, dizin, ortam):
    hedef = Path(ortam["HOME"]) / ".local/kemgu"
    giris = hedef / "kemgu"
    kur = (kok / "kur.sh", "--hedef", hedef)
    kaldir = (*kur, "--kaldir")
    kos(dizin, ortam, *kur)
    dogrula(kos(dizin, ortam, giris, "surum") == b"1.0.0-aday1\n", "Sürüm")
    kos(dizin, ortam, *kaldir)
    dogrula(not hedef.exists(), "Boş kurulum kaldı")
    hedef.mkdir()
    giris.write_bytes(b"benim")
    kos(dizin, ortam, *kur, hata="kullanıcı dosyası")
    dogrula(giris.read_bytes() == b"benim", "Kullanıcı dosyası ezildi")
    giris.unlink()
    giris.symlink_to("olmayan")
    kos(dizin, ortam, *kur, hata="Yabancı kurulum bağı")
    dogrula(os.readlink(giris) == "olmayan", "Kullanıcı bağı ezildi")
    giris.unlink()
    kos(dizin, ortam, *kur)
    kos(dizin, ortam, *kur)
    dosya = giris.resolve().parent / "ornekler/ilk.kem"
    eski = dosya.read_bytes()
    dosya.write_bytes(b"benim")
    for islem in (kur, kaldir):
        kos(dizin, ortam, *islem, hata="Sağlama hatası")
        dogrula(dosya.read_bytes() == b"benim", "Düzenleme kayboldu")
    dosya.write_bytes(eski)
    notum = dosya.with_name("notum")
    notum.write_bytes(b"kal")
    kos(dizin, ortam, *kaldir)
    dogrula(notum.read_bytes() == b"kal" and not os.path.lexists(giris), "Kaldırma")
    print("Kurma ve kaldırma OK · dosya, bağ, düzenleme ve ek dosya korundu")


def araclar(kok, dizin, ortam):
    yol = dizin / "araç"
    yol.mkdir()
    (yol / "python3").symlink_to(sys.executable)
    dar = dict(ortam, PATH=str(yol))
    kemgu = kok / "kemgu"
    kaynak = kok / "ornekler/ilk.kem"
    program = dizin / "program"
    program.write_bytes(b"eski")
    dogrula(kos(dizin, dar, kemgu, "denetle", kaynak).startswith(b"OK:"), "Clang olmadan denetim")
    clang = yol / "clang"
    for surum, hata in [(None, "clang bulunamadı"), ("14.0", "Clang 14 eski"),
                        ("?", "clang sürümü okunamadı")]:
        if surum:
            clang.write_bytes(f"#!/bin/sh\necho 'Ubuntu clang version {surum}'\n".encode())
            clang.chmod(0o755)
        for komut in [("derle", kaynak, "-o", program), ("--gelistir", "calistir", kaynak)]:
            kos(dizin, dar, kemgu, *komut, hata=hata + ". Clang 15 veya yenisini")
            dogrula(program.read_bytes() == b"eski", "Önceki çıktı değişti")
    clang.unlink()
    clang.symlink_to("/usr/bin/clang")
    kos(dizin, dar, kemgu, "calistir", kaynak, hata="ld.lld bulunamadı")
    print("Araçlar OK · eksik, eski, okunamayan Clang ve eksik LLD")


def ana():
    with TemporaryDirectory(prefix="kurulum244-") as td:
        dizin = Path(td).resolve()
        kok = ac(uret(dizin / "a"), uret(dizin / "b"), dizin)
        ev = dizin / "İlk ev"
        ev.mkdir()
        ortam = {"HOME": str(ev), "PATH": os.defpath, "LC_ALL": "C.UTF-8", "TMPDIR": str(dizin)}
        kurulum(kok, dizin, ortam)
        araclar(kok, dizin, ortam)
        print("KURULUM244 OK", kok.name)


if __name__ == "__main__":
    ana()
