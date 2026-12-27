"""Daha önce test/stdlib eşinde çağrısı bulunmayan işlevler."""

import hashlib
import hmac
import math
import socket
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from tempfile import TemporaryDirectory

from dilsinama110_ortak import derle, karsilastir, kos, oku
from dilsinama110_std import KOK, seri


def uyum(n):
    from cryptography.hazmat.primitives.asymmetric import ed25519, x25519
    from cryptography.hazmat.primitives.ciphers import Cipher, algorithms
    from cryptography.hazmat.primitives.ciphers.aead import ChaCha20Poly1305
    from cryptography.hazmat.primitives.poly1305 import Poly1305
    from cryptography.hazmat.primitives.serialization import Encoding, PublicFormat

    m = bytes(range(n))
    t = bytes(range(32))
    prk = hmac.digest(t, m, "sha256")
    bir = hmac.digest(prk, b"\x01", "sha256")
    iki = hmac.digest(prk, bir + b"\x02", "sha256")
    ed = ed25519.Ed25519PrivateKey.from_private_bytes(t)
    pk = ed.public_key().public_bytes(Encoding.Raw, PublicFormat.Raw)
    x = x25519.X25519PrivateKey.from_private_bytes(t)
    ortak = x.exchange(x25519.X25519PublicKey.from_public_bytes(t))
    ozet = hashlib.sha256(t).digest()
    # Üretici SHA-256'nın sözcüklerini küçük uçlu dizi olarak alır.
    anahtar = b"".join(ozet[i : i + 4][::-1] for i in range(0, 32, 4))
    blok = (
        Cipher(algorithms.ChaCha20(anahtar, bytes(16)), mode=None)
        .encryptor()
        .update(bytes(32))
    )
    kutu = ChaCha20Poly1305(t).encrypt(bytes(12), m, b"")
    return (
        hashlib.sha384(m).digest()
        + hashlib.sha512(m).digest()
        + hmac.digest(t, m, "sha512")
        + prk
        + bir
        + iki[:10]
        + pk
        + ed.sign(m)
        + ortak
        + blok
        + Poly1305.generate_tag(t, m)
        + kutu[:-16]
        + kutu
        + m
        + t[:16]
        + bytes(20)
        + ChaCha20Poly1305(t).encrypt(bytes(12), t[:16], b"")
        + t[:16]
        + bytes(
            v & mask
            for v, mask in zip(t, bytes.fromhex("ffffff0ffcffff0ffcffff0ffcffff0f"))
        )
    )


def yerel(calistir):
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        s.settimeout(5)
        s.listen()

        def yanitla():
            with s.accept()[0] as bag:
                bag.settimeout(5)
                karsilastir("gonder", bag.makefile("rb").read(5), "öğe".encode())
                bag.sendall(b"Y")

        with ThreadPoolExecutor(1) as havuz:
            gorev = havuz.submit(yanitla)
            sonuc = calistir(str(s.getsockname()[1]))
            gorev.result()
            return sonuc


def dene(d):
    exe = derle(d, oku(KOK / "satir.kem"), "satir")
    yol = d / "satirlar"
    for girdi in ("", "öğe", "a\n\n", "1\r\n2", "1203\n" * 200000):
        yol.write_bytes(girdi.encode())
        xs = girdi.splitlines()
        beklenen = "".join(f"{x}\n" for x in [len(xs), *xs])
        karsilastir("satırlar", kos([exe, yol], True), beklenen.encode())
    print("satırlar OK", flush=True)
    for ad in ("opsiyonel", "sonuc", "dizi", "ek", "ag", "uyum"):
        kaynak = "" if ad in ("ek", "uyum") else oku(f"stdlib/{ad}.kem")
        kaynak += oku(KOK / (ad + ".kem"))
        if ad not in ("uyum", "ag"):
            kaynak += oku(KOK / "ortak.kem")
        exe = derle(d, kaynak, ad)
        if ad == "ag":
            karsilastir(
                "al", yerel(lambda port, exe=exe: kos([exe, port], True)), b"Y\n"
            )
        else:
            for n in (0, 1, 30, 31, 65):
                girdi = str(n)
                if ad == "uyum":
                    bekle = uyum(n)
                elif ad == "dizi":
                    xs = list(range(-n, n))
                    girdi = ",".join(map(str, xs))
                    bekle = (
                        seri([x + 1 for x in xs])
                        + seri([x for x in xs if x > 0])
                        + [sum(xs)]
                    )
                elif ad == "opsiyonel":
                    bekle = [n + 1, n or "-", n, 19]
                elif ad == "sonuc":
                    bekle = [
                        1,
                        0,
                        n + 1,
                        n - 1,
                        n,
                        n,
                        1,
                        n,
                        n,
                        1,
                        n,
                        2 * n,
                        "xy",
                        n + 1,
                        n + 1,
                        0,
                    ]
                else:
                    bekle = [
                        2**n if n <= 30 else 0,
                        math.gcd(n, 12),
                        math.lcm(n, 12),
                        2 ** (n % 31),
                        int(n != 1),
                        max(n, 4),
                        0,
                        1,
                        2,
                        0,
                        0,
                        min(n, 8),
                        max(n, 8),
                        n * n,
                        n**3,
                        min(30, max(1, n)),
                        n % 3,
                        1 - n % 2,
                        n % 2,
                        0,
                        int(n > 0),
                        int(n == 0),
                        2 * n,
                        n // 2,
                    ]
                karsilastir(
                    f"{ad}/{n}",
                    kos([exe, girdi], True),
                    "".join(f"{x}\n" for x in bekle).encode(),
                )
        print(ad, "OK", flush=True)


if __name__ == "__main__":
    with TemporaryDirectory(dir="build") as klasor:
        dene(Path(klasor))
