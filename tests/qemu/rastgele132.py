"""Donanım var ve yok yollarını aynı çekirdek görüntüsüyle çalıştır."""
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory

from bekle import bekle
from kesirli132 import konuk


def dene(w, ad, imaj, cpu, var):
    seri = w / "seri"
    seri.write_bytes(b"")
    if ad == "arm":
        komut = ["qemu-system-aarch64", "-M", "virt,gic-version=2"]
    else:
        komut = ["qemu-system-x86_64", "-M", "q35"]
    komut += ["-accel", "tcg", "-m", "256M", "-cpu", cpu, "-nic", "none",
              "-display", "none", "-monitor", "none", "-no-reboot",
              "-kernel", str(imaj), "-serial", f"file:{seri}"]
    with subprocess.Popen(komut, stdin=subprocess.DEVNULL) as p:
        try:
            veri = bekle(ad+" "+cpu, seri.read_bytes, lambda s: s.count(b"\n") >= 2,
                         surec=p, sure=12)
        finally:
            p.terminate()
    sonuc = "DONANIM" if var else "donanım rastgelelik kaynağı yok"
    if veri.replace(b"\r", b"") != f"K132\n{sonuc}\n".encode():
        raise ValueError((ad, cpu, veri))
    print(ad, cpu, sonuc, flush=True)


if __name__ == "__main__":
    kod = Path("test/kesirli132/rastgele.kem").read_text(encoding="utf-8")
    for mim, cpular in (("x86", ["max,-rdrand,-rdseed", "max,+rdrand,-rdseed", "max,-rdrand,+rdseed"]),
                        ("arm", ["cortex-a72", "max"])):
        with TemporaryDirectory(dir="build", prefix="rng132-") as td:
            kok = Path(td).resolve()
            dosya = konuk(kok, mim, kod)
            for i, model in enumerate(cpular):
                dene(kok, mim, dosya, model, i != 0)
