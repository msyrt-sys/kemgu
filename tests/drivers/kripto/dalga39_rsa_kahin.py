#!/usr/bin/env python3
"""Python büyük tamsayı ve OpenSSL RSA doğrulama kâhini."""

import hashlib
from pathlib import Path
import random
import subprocess
import tempfile

from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.asymmetric import padding, rsa

ROOT = Path(__file__).resolve().parents[3]


def sabit(b):
    return "hex(" + repr(b.hex()).replace("'", '"') + ")"


def kodla(x, boy=None):
    return x.to_bytes(boy or max(1, (x.bit_length() + 7) // 8), "big")


def main():
    kaynak = Path(__file__).with_name("dalga39_rsa_test.kem.in").read_text(encoding="utf-8")
    rng = random.Random(3902)
    durumlar = []
    for i, (a, b, m) in enumerate([(2, 3, 5), (65535, 65537, 65537), (0, 1 << 32, 3)] + [
        (rng.randrange(2**64), rng.randrange(2**24), rng.randrange(2**64) | 3)
        for _ in range(8)
    ], 1):
        n = len(kodla(m))
        x = a % m
        a, b, m, us, carp, beklenen = map(sabit, (
            kodla(x, n), kodla(b), kodla(m), kodla(b), kodla(x*b, 2*((n+1)//2)+len(kodla(b))+1),
            kodla(pow(x, b, m), n)))
        durumlar.append(f"    eğer değil aritmetik({a},{b},{m},{us},{carp},{beklenen}) {{ ver {i}; }}")
    for i, bit in enumerate((2048, 2049), 1):
        key = rsa.generate_private_key(public_exponent=65537, key_size=bit)
        pub = key.public_key()
        n, e = pub.public_numbers().n, pub.public_numbers().e
        mesaj = bytes([i]) + "Dalga 39 RSA".encode()
        digest = hashlib.sha256(mesaj).digest()
        for j, tus in enumerate((None, 0, 32, ((n.bit_length()-1+7)//8)-34)):
            kip = padding.PKCS1v15() if tus is None else padding.PSS(mgf=padding.MGF1(hashes.SHA256()), salt_length=tus)
            imza = key.sign(mesaj, kip, hashes.SHA256())
            pub.verify(imza, mesaj, kip, hashes.SHA256())
            args = ",".join(map(sabit, (kodla(n), kodla(e), imza, digest)))
            if tus is None:
                durumlar.append(f"    eğer değil v15({args}) {{ ver {20+i*4+j}; }}")
            else:
                durumlar.append(f"    eğer değil pss({args},{tus}) {{ ver {20+i*4+j}; }}")
    kaynak = kaynak.replace("    // VEKTORLER", "\n".join(durumlar))
    with tempfile.TemporaryDirectory(prefix="dalga39_rsa_", dir=ROOT / "build") as dizin:
        program = Path(dizin) / "dalga39_rsa_test.kem"
        program.write_text(kaynak, encoding="utf-8")
        subprocess.run(["bash", "otomasyon/chatgpt/dogrula.sh", str(program.relative_to(ROOT))],
                       cwd=ROOT, check=True)
    print(f"RSA ve Montgomery: {len(durumlar)} vektör, RFC 8017 v1.5 ve PSS")


if __name__ == "__main__":
    main()
