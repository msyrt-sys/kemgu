"""Yalnız yerel kâhin paketleriyle üret: PYTHONPATH=build/kahin90 python3 -B tests/hiz180/vektor.py"""
import hashlib
from blake3 import blake3
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms
from cryptography.hazmat.primitives.poly1305 import Poly1305

for n in (0, 1, 15, 16, 17, 55, 56, 63, 64, 65, 111, 112, 127, 128, 129, 1023, 1024, 1025,
          1280, 2049, 4096, 4097, 40960):
    veri = bytes(i % 251 for i in range(n))
    anahtar = bytes(range(32))
    akis = Cipher(algorithms.ChaCha20(anahtar, (1).to_bytes(16, "little")), None)
    sifreli = akis.encryptor().update(veri)
    print(n, blake3(veri).hexdigest(), hashlib.sha256(sifreli).hexdigest(),
          Poly1305.generate_tag(anahtar, veri).hex(), sep="\t")
