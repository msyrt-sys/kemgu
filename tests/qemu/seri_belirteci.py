"""QEMU seri akışını kaydet ve konuk belirteci geldiğinde işlemi bitir."""

from pathlib import Path
import subprocess
import sys
from threading import Timer


def bekle(seri, belirtec, sure, komut):
    with seri.open("wb") as dosya, subprocess.Popen(
        komut, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL
    ) as qemu:
        # Konuk panikten sonra HLT ile bekler. Sınır dolunca boru okuması da sonlanır.
        sinir = Timer(sure, qemu.kill)
        sinir.start()
        try:
            sonek = b""
            while parca := qemu.stdout.read1(4096):
                dosya.write(parca)
                veri = sonek + parca
                if belirtec in veri and qemu.poll() is None:
                    return True
                sonek = veri[max(0, len(veri) - len(belirtec) + 1):]
            return False
        finally:
            sinir.cancel()
            qemu.kill()
            qemu.wait()
            sinir.join()


if __name__ == "__main__":
    if len(sys.argv) < 6 or sys.argv[4] != "--":
        raise SystemExit("Kullanım: seri_belirteci.py DOSYA BELIRTEC SÜRE -- QEMU [SEÇENEKLER]")
    raise SystemExit(not bekle(Path(sys.argv[1]), sys.argv[2].encode(), float(sys.argv[3]), sys.argv[5:]))
