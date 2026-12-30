"""Üretilen nesnenin hedefi ve bağlayıcı girdileri."""
from pathlib import Path
import platform
import shutil
import subprocess
import sys
import tarfile
from tempfile import TemporaryDirectory

KOK = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(KOK / "tools/kurulum"))
from capraz import AD, HEDEF, KAYNAKLAR, elf, uret


def dene(yol, ara):
    with tarfile.open(yol) as tar:
        veri = tar.extractfile(AD + "/bin/kemgu.o").read()
        for ad in KAYNAKLAR:
            ad = "runtime/" + ad
            if tar.extractfile(AD + "/" + ad).read() != (KOK / ad).read_bytes():
                raise ValueError(ad)
    elf(veri)
    for bozuk in (veri[:16], veri[:18] + b"\xb7\0" + veri[20:],
                  veri.replace(HEDEF.encode(), b"x" * len(HEDEF))):
        try:
            elf(bozuk)
        except ValueError:
            continue
        raise ValueError("Bozuk ELF kabul edildi")
    nesne = ara / "kemgu.o"
    nesne.write_bytes(veri)
    adlar = subprocess.check_output(["llvm-nm", "--defined-only", nesne]).splitlines()
    if not any(s.endswith(b" T main") for s in adlar):
        raise ValueError("Derleyici girişi bulunamadı")
    print("ELF64 x86_64 Linux OK · main · 3 ret")
    yerli = platform.machine() == "x86_64"
    qemu = shutil.which("qemu-x86_64") or shutil.which("qemu-x86_64-static")
    with tarfile.open(yol) as tar:
        tar.extractall(ara, filter="data")
    kok = ara / AD
    if not yerli:
        ret = subprocess.run([kok / "kur.sh", "--hedef", ara / "hedef"], capture_output=True)
        if ret.returncode != 1 or b"x86_64 Linux" not in ret.stderr or (ara / "hedef").exists():
            raise ValueError("Yanlış konak reddedilmedi")
        if not qemu:
            print("qemu-user yok, ELF ve yanlış konak reddi denetlendi")
            return
    if yerli:
        subprocess.run([kok / "kur.sh", "--hedef", ara / "hedef"], check=True)
        komut = [ara / "hedef/kemgu", "denetle"]
    else:
        gcc = shutil.which("x86_64-linux-gnu-gcc")
        if not gcc:
            raise ValueError("qemu-user denemesi için x86_64-linux-gnu-gcc gerekli")
        subprocess.run([gcc, "-static", "-std=c11", "-pthread", nesne, "runtime/kdl_runtime.c",
                        "-o", "dene"], cwd=kok, check=True)
        komut = [qemu, "./dene", "--check"]
    subprocess.run([*komut, "ornekler/ilk.kem"], cwd=kok, check=True, timeout=10)
    print("x86_64 duman OK")


if __name__ == "__main__":
    with TemporaryDirectory(dir=KOK / "build") as td:
        dene(uret(Path(td)), Path(td))
