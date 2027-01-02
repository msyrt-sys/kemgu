#!/usr/bin/env python3
"""Yerel CA paketi ve hatalı PEM çerçeveleri için iki derleyici kapısı."""

from base64 import b64encode
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory

from cryptography import x509
from cryptography.hazmat.primitives.asymmetric import ed25519

from dalga39_x509_kahin import sertifika

ROOT = Path(__file__).resolve().parents[3]
KONAK = Path("/etc/ssl/certs/ca-certificates.crt")


def pem(der):
    b = b64encode(der)
    satirlar = b"\n".join(b[i:i+64] for i in range(0, len(b), 64))
    return b"-----BEGIN CERTIFICATE-----\n" + satirlar + b"\n-----END CERTIFICATE-----\n"


def main():
    der, _, _ = sertifika(ed25519.Ed25519PrivateKey.from_private_bytes(bytes(range(32))),
                           None, True, 1)
    kok = pem(der)
    paket = KONAK.read_bytes() if KONAK.is_file() else kok + kok
    n = len(x509.load_pem_x509_certificates(paket))
    with TemporaryDirectory(prefix="dalga39_pem_", dir=ROOT / "build") as d:
        w = Path(d)
        program = w / "dalga39_pem_test.kem"
        kaynak = Path(__file__).with_name("dalga39_pem_test.kem.in").read_text(encoding="utf-8")
        for ad, b in (("KOK", kok.replace(b"\n", b"\r\n")),
                      ("PAKET", paket), ("GECERSIZ", pem(b"\x30\x00"))):
            dosya = w / (ad.lower() + ".pem")
            dosya.write_bytes(b)
            kaynak = kaynak.replace(f"@{ad}@", str(dosya.relative_to(ROOT)))
        program.write_text(kaynak.replace("@ADET@", str(n)), encoding="utf-8")
        subprocess.run(["bash", "otomasyon/chatgpt/dogrula.sh", str(program.relative_to(ROOT))],
                       cwd=ROOT, check=True)
    if not KONAK.is_file():
        print("ATLANDI (sistem CA paketi yok): gerçek CA listesi; çift yerel CA ile PEM biçimi doğrulandı")
    print(f"PEM paketi: {n} sertifika, CRLF, bozuk son etiketi ve sertifika olmayan DER")


if __name__ == "__main__":
    main()
