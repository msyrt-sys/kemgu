"""x86_64 Linux'ta çalışma zamanını derle ve hazır nesneyi yerel libc ile bağla."""
from hashlib import sha256
from pathlib import Path
import platform
import subprocess
import sys
from tempfile import TemporaryDirectory

KOK = Path(__file__).resolve().parent


def hazirla(ara):
    # Yalnız doğrulanmış üyeleri özel dizine kopyala. Kaynağı değiştirme.
    dosyalar = set()
    for satir in (KOK / "SHA256SUMS").read_text(encoding="utf-8").splitlines():
        ozet, ad = satir.split("  ", 1)
        if (ad in dosyalar or set(ad.split("/")) & {"", ".", ".."}
                or (KOK / ad).resolve() != KOK / ad):
            raise ValueError("Geçersiz paket yolu")
        veri = (KOK / ad).read_bytes()
        if sha256(veri).hexdigest() != ozet:
            raise ValueError("Sağlama hatası: " + ad)
        (ara / ad).parent.mkdir(parents=True, exist_ok=True)
        (ara / ad).write_bytes(veri)
        dosyalar.add(ad)
    (ara / "kurucu.sh").replace(ara / "kur.sh")
    dosyalar.remove("kurucu.sh")
    subprocess.run(["clang", "-std=c11", "-O3", "-c", "runtime/kdl_runtime.c",
                    "-o", "runtime/kdl_runtime.o"], cwd=ara, check=True)
    subprocess.run(["clang", "-fuse-ld=lld", "bin/kemgu.o", "runtime/kdl_runtime.o",
                    "-pthread", "-o", "bin/kemgu"], cwd=ara, check=True)
    dosyalar = {ad for ad in dosyalar if not ad.startswith("runtime/")} - {"bagla.py", "bin/kemgu.o"}
    dosyalar.update(("bin/kemgu", "runtime/kdl_runtime.o"))
    toplam = "".join(f"{sha256((ara / ad).read_bytes()).hexdigest()}  {ad}\n"
                     for ad in sorted(dosyalar))
    (ara / "SHA256SUMS").write_bytes(toplam.encode())


if __name__ == "__main__":
    if platform.system() != "Linux" or platform.machine() != "x86_64":
        sys.exit("Bu arşiv x86_64 Linux gerektirir.")
    try:
        with TemporaryDirectory() as td:
            ara = Path(td)
            hazirla(ara)
            subprocess.run(["sh", ara / "kur.sh", *sys.argv[1:]], check=True)
    except (OSError, ValueError, subprocess.CalledProcessError) as hata:
        sys.exit(str(hata))
