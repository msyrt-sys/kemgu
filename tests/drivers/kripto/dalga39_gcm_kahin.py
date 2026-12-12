#!/usr/bin/env python3
"""SP 800-38D ve konak AESGCM sonuçlarını iki KEMGU derleyicisine ver."""

from pathlib import Path
import random
import subprocess
import tempfile

from cryptography.hazmat.primitives.ciphers.aead import AESGCM

ROOT = Path(__file__).resolve().parents[3]
KAYNAK = Path(__file__).with_name("dalga39_gcm_test.kem.in")


def vektorler():
    # GCMVS: sıfır anahtar/IV, boş ve bir blok ileti, 128 ve 256 bit anahtar.
    sifir = [
        (16, 0, "58e2fccefa7e3061367f1d57a4e7455a"),
        (16, 16, "0388dace60b6a392f328c2b971b2fe78ab6e47d42cec13bdf53a67b21257bddf"),
        (32, 0, "530f8afbc74536b9a963b4f1c4cb738b"),
        (32, 16, "cea7403d4d606b6e074ec5d3baf39d18d0d1c8a799996bf0265b98b5d48ab919"),
    ]
    for anahtar, boy, beklenen in sifir:
        girdi = bytes(anahtar), bytes(12), b"", bytes(boy)
        olculen = AESGCM(girdi[0]).encrypt(girdi[1], girdi[3], girdi[2])
        if olculen.hex() != beklenen:
            raise ValueError("Konak kâhini ve GCMVS farklı")
        yield *girdi, olculen

    rng = random.Random(3901)
    for anahtar, iv, aad, boy in [
        (16, 12, 1, 0), (32, 12, 31, 17), (16, 8, 20, 60),
        (32, 61, 33, 15), (16, 12, 17, 4113),
    ]:
        k, nonce, baglam, mesaj = (rng.randbytes(n) for n in (anahtar, iv, aad, boy))
        yield k, nonce, baglam, mesaj, AESGCM(k).encrypt(nonce, mesaj, baglam)


def main():
    kosullar = []
    for i, vektor in enumerate(vektorler(), start=1):
        argumanlar = ",".join(f'"{b.hex()}"' for b in vektor)
        kosullar.append(f"    eğer değil vektor({argumanlar}) {{ ver {i}; }}")
    kaynak = KAYNAK.read_text(encoding="utf-8").replace("    // VEKTOREKLE", "\n".join(kosullar))
    (ROOT / "build").mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory(prefix="dalga39_gcm_", dir=ROOT / "build") as dizin:
        program = Path(dizin) / "dalga39_gcm_test.kem"
        program.write_text(kaynak, encoding="utf-8")
        subprocess.run(["bash", "otomasyon/chatgpt/dogrula.sh", str(program.relative_to(ROOT))],
                       cwd=ROOT, check=True)
    print(f"AES-GCM: {len(kosullar)} vektör, geçersiz etiket ve boyut denetimleri")


if __name__ == "__main__":
    main()
