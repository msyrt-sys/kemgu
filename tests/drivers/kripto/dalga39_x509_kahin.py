#!/usr/bin/env python3
"""Yerel OpenSSL sertifikaları ve tohumlu DER/X.509 ayrıştırma kapısı."""

from datetime import datetime, timezone
from pathlib import Path
import subprocess
import tempfile

from cryptography import x509
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import ec, ed25519, rsa
from cryptography.x509.oid import NameOID

ROOT = Path(__file__).resolve().parents[3]


def sertifika(anahtar, karma, ca, seri):
    ad = x509.Name([x509.NameAttribute(NameOID.COMMON_NAME, "dalga39.test")])
    ilk = datetime(2024, 2, 29, 12, 0, tzinfo=timezone.utc)
    son = datetime(2050, 3, 1, 12, 0, tzinfo=timezone.utc)
    cert = (x509.CertificateBuilder().subject_name(ad).issuer_name(ad)
            .public_key(anahtar.public_key()).serial_number(seri)
            .not_valid_before(ilk).not_valid_after(son)
            .add_extension(x509.BasicConstraints(ca=ca, path_length=1 if ca else None), True)
            .add_extension(x509.KeyUsage(True, False, False, False, False, ca, ca, False, False), True)
            .add_extension(x509.SubjectAlternativeName([x509.DNSName("dalga39.test"), x509.DNSName("*.alt.test")]), False)
            .sign(anahtar, karma))
    return cert.public_bytes(serialization.Encoding.DER), int(ilk.timestamp()), int(son.timestamp())


def main():
    fixtures = (
        (rsa.generate_private_key(public_exponent=65537, key_size=2048), hashes.SHA256(), True, 1, 4, 256, 134),
        (ec.derive_private_key(3904, ec.SECP256R1()), hashes.SHA384(), False, 2, 8, 65, 128),
        (ed25519.Ed25519PrivateKey.from_private_bytes(bytes(range(32))), None, False, 3, 3, 32, 128),
    )
    kaynak = Path(__file__).with_name("dalga39_x509_test.kem.in").read_text(encoding="utf-8")
    satir = []
    for i, (key, h, ca, kt, it, ab, ku) in enumerate(fixtures, start=1):
        der, ilk, son = sertifika(key, h, ca, i)
        satir.append(f'    eğer değil sertifika(hex("{der.hex()}"),{kt},{it},{ab},{ku},{ilk},{son}) {{ ver {i}; }}')
        if i == 3:
            satir.append(f'    eğer değil bulanik(hex("{der.hex()}")) {{ ver 23; }}')
    kaynak = kaynak.replace("    // SERTIFIKALAR", "\n".join(satir))
    with tempfile.TemporaryDirectory(prefix="dalga39_der_", dir=ROOT / "build") as dizin:
        program = Path(dizin) / "dalga39_x509_test.kem"
        program.write_text(kaynak, encoding="utf-8")
        subprocess.run(["bash", "otomasyon/chatgpt/dogrula.sh", str(program.relative_to(ROOT))],
                       cwd=ROOT, check=True)
    print("DER/X.509: RSA, ECDSA, Ed25519; kesin TLV şekilleri ve 10.000 tohumlu girdi")


if __name__ == "__main__":
    main()
