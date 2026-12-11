#!/usr/bin/env python3
"""SHA-384 karması ve P-256 ECDSA için OpenSSL tabanlı kâhin."""

import hashlib
from pathlib import Path
import random
import subprocess
import tempfile

from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import ec, utils

ROOT = Path(__file__).resolve().parents[3]


def dizi(b):
    if not b:
        return "bos"
    return "[" + ",".join(f"sabitsüre_olustur({x} olarak dtam8)" for x in b) + "]"


def sha_durumlari(rng):
    for boy in (0, 1, 111, 112, 113, 127, 128, 129, 256, 1024):
        b = rng.randbytes(boy)
        yield f"karsilastir(sha384_ozet({dizi(b)}),{dizi(hashlib.sha384(b).digest())})"


def p256_durumlari(rng):
    # RFC 6979 A.2.5, P-256/SHA-256, "sample".
    pub = bytes.fromhex("04"
                        "60fed4ba255a9d31c961eb74c6356d68c049b8923b61fa6ce669622e60f29fb6"
                        "7903fe1008b8bc99a41ae9e95628bc64f2f1b20c2d7e9f5177a3c294d4462299")
    r = int("efd48b2aacb6a8fd1140dd9cd45e81d69d2c877b56aaf991c34d0ea84eaf3716", 16)
    s = int("f7cb1c942d657c41d436c7a1b6e29f65f3e900dbb9aff4064dc4ab2f843acda8", 16)
    key = ec.EllipticCurvePublicKey.from_encoded_point(ec.SECP256R1(), pub)
    key.verify(utils.encode_dss_signature(r, s), b"sample", ec.ECDSA(hashes.SHA256()))
    yield pub, hashlib.sha256(b"sample").digest(), r, s
    for karma in (hashes.SHA256(), hashes.SHA384(), hashes.SHA512()):
        key = ec.derive_private_key(rng.randrange(1, 2**255), ec.SECP256R1())
        pub = key.public_key().public_bytes(serialization.Encoding.X962, serialization.PublicFormat.UncompressedPoint)
        digest = hashlib.new(karma.name, rng.randbytes(128)).digest()
        imza = key.sign(digest, ec.ECDSA(utils.Prehashed(karma)))
        key.public_key().verify(imza, digest, ec.ECDSA(utils.Prehashed(karma)))
        yield pub, digest, *utils.decode_dss_signature(imza)


def main():
    rng = random.Random(3903)
    kaynak = [
        "kullan stdlib::kripto::sha384::{ sha384_ozet };",
        "kullan drivers::kripto::p256::{ p256_dogrula };",
        """işlev karsilastir(a: Dizi<sabitsüre<dtam8>>, b: Dizi<sabitsüre<dtam8>>) -> mantıksal {
    eğer dizi_boyut(a)!=dizi_boyut(b) { ver yanlış; }
    değişken i: tam32 = 0;
    iken i<dizi_boyut(a) {
        eğer ifşa(a[i]^b[i])!=0 { ver yanlış; }
        i=i+1;
    }
    ver doğru;
}
işlev main() -> tam32 {
    değişken bos: Dizi<sabitsüre<dtam8>> = [];""",
    ]
    for i, kosul in enumerate(sha_durumlari(rng), 1):
        kaynak.append(f"    eğer değil {kosul} {{ ver {i}; }}")
    for i, (pub, digest, r, s) in enumerate(p256_durumlari(rng), 20):
        r, s = r.to_bytes(32, "big"), s.to_bytes(32, "big")
        a = ",".join(map(dizi, (pub, digest, r, s)))
        b = ",".join(map(dizi, (pub, bytes([digest[0] ^ 1]) + digest[1:], r, s)))
        kaynak.append(f"    eğer değil p256_dogrula({a}) {{ ver {i}; }}")
        kaynak.append(f"    eğer p256_dogrula({b}) {{ ver {i+20}; }}")
    kaynak.append("    ver 0;\n}")
    with tempfile.TemporaryDirectory(prefix="dalga39_sha384_", dir=ROOT / "build") as dizin:
        program = Path(dizin) / "dalga39_sha384_p256_test.kem"
        program.write_text("\n".join(kaynak) + "\n", encoding="utf-8")
        subprocess.run(["bash", "otomasyon/chatgpt/dogrula.sh", str(program.relative_to(ROOT))],
                       cwd=ROOT, check=True)
    print("SHA-384: 10 vektör. P-256: 4 geçerli ve 4 değiştirilmiş imza.")


if __name__ == "__main__":
    main()
