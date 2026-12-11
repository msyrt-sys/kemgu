#!/usr/bin/env python3
"""Aynı kripto duman testini gerçek QEMU x86_64 ve ARM konuklarında çalıştır."""

import argparse
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory

from dalga36_kripto_kahin import arm_komutu

DUMAN = Path(__file__).resolve().parents[1] / "ag/tls_kripto_test.kem"


def kos(mimari, derleyici):
    govde = DUMAN.read_text(encoding="utf-8")
    giris = "işlev main() -> tam32 {"
    assert govde.count(giris) == 1
    govde = govde.replace(giris, "işlev k39_kripto_sina() -> tam32 {")
    govde += """
işlev main() -> tam32 {
    değişken c: tam32 = k39_kripto_sina();
    eğer c==0 { kem_uart_bayt(89); }
    değilse { kem_uart_bayt(48+c); }
    kem_uart_bayt(10);
    kem_qemu_cik(c);
    ver c;
}
"""
    with TemporaryDirectory(prefix="dalga39_kripto_", dir="build") as gecici:
        w = Path(gecici)
        kaynak = w / "kripto.kem"
        kaynak.write_text(govde, encoding="utf-8")
        if mimari == "arm64":
            komut = arm_komutu(w, derleyici, kaynak)
            beklenen = 0
        else:
            subprocess.run(["bash", str(Path(__file__).with_name("dalga36_kripto_derle.sh")),
                            str(w), derleyici, str(kaynak)], check=True, timeout=180)
            komut = ["qemu-system-x86_64", "-M", "q35", "-m", "256M", "-no-reboot",
                     "-device", "isa-debug-exit,iobase=0xf4,iosize=0x04",
                     "-kernel", str(w / "k.elf")]
            beklenen = 1
        sonuc = subprocess.run([*komut, "-display", "none", "-monitor", "none", "-serial", "stdio",
                                "-nic", "none"], stdout=subprocess.PIPE,
                               stderr=subprocess.STDOUT, timeout=120)
        if sonuc.returncode != beklenen or b"Y" not in sonuc.stdout.splitlines():
            raise RuntimeError((mimari, derleyici, sonuc.returncode, sonuc.stdout))
    print(f"Kripto QEMU {mimari} {derleyici}: AES-GCM, RSA, SHA-384, DER, X.509 ve 10.000 hatalı TLS iletisi geçti")


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("mimari", choices=("x86_64", "arm64"))
    p.add_argument("derleyici")
    a = p.parse_args()
    kos(a.mimari, a.derleyici)
