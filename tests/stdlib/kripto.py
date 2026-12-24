"""Yalnız sabit tohumlu test baytlarında kitaplıklar arası uyumluluk."""

import hashlib
import hmac
import struct

from blake3 import blake3
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms
from nacl.bindings import crypto_scalarmult_base
from ortak import kutuphane, oku


def akis(k, sayac):
    v = sayac.to_bytes(16, "little")
    return Cipher(algorithms.ChaCha20(k, v), mode=None).encryptor().update(bytes(64))


def hesap(a, b):
    m = bytes([a // 256, b // 256] + [(a + b * i + i * i) % 256 for i in range(2, 32)])
    prk = hmac.digest(b"", m, "sha256")
    ozet = hashlib.sha256(m).digest()
    anahtar = struct.pack("<8I", *struct.unpack(">8I", ozet))
    x = a * 10000 + b
    x ^= x << 13
    x ^= x >> 7
    x ^= x << 17
    return [
        prk,
        prk,
        ozet,
        blake3(m).digest(),
        hashlib.sha384(m).digest(),
        hashlib.sha512(m).digest(),
        str(a ^ b),
        str(x),
        akis(m, 0),
        akis(m, 1),
        akis(anahtar, 0)[:32],
        crypto_scalarmult_base(m),
    ]


def dogrula(td, ciftler, dene):
    bek = "".join(
        (v if isinstance(v, str) else v.hex()) + "\n" for a, b in ciftler for v in hesap(a, b)
    )
    dene(
        td,
        "kripto (12 modül)",
        kutuphane("kripto") + "\n" + oku("tests/stdlib/kripto.kem"),
        bek.encode(),
    )
