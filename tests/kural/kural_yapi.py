"""Satır kaymasında kimlik kararlılığı ve çalışma zamanı denetiminin IR kanıtı."""
import os
import subprocess

from isaretle import KAYNAK, isaretle


def kararlilik(noktalar):
    s = KAYNAK.read_text(encoding="utf-8")
    # Yorumdaki sahte yardımcı ne numara almalı ne de sırayı kaydırmalı.
    _, kaymis = isaretle('\n// sekil_hata(p, x, "T001");\n' + s)
    if noktalar != kaymis:
        raise ValueError("Yorum eklenince kural kimliği değişti")


def ir_denetle(der, noktalar, durum):
    sayi = 0
    for n, p in noktalar.items():
        if p.tur != "çalışma":
            continue
        aday = [d for d, h in durum[n].items() if h == "yakalandı"]
        if not aday:
            raise ValueError(f"IR tanığı yok {n}")
        d = min(aday, key=lambda d: (d.yol.stat().st_size, d.ad))
        for kip in ("", f",{n},"):
            rc, ir, hata = d.kos(der, kip)
            if rc or not ir:
                raise ValueError(f"{d.ad} {n} {hata[:180]!r}")
            # Silinmiş bir dal, etiketsiz bir hedef veya tanımsız çağrı geçemez.
            subprocess.run(["clang", "-Wno-override-module", "-target", "aarch64-unknown-none-elf", "-x", "ir",
                            "-c", "-", "-o", os.devnull], input=ir, check=True, timeout=30)
        sayi += 1
    print(f"{sayi} korumanın asıl ve değiştirilmiş LLVM çıktısı nesneye çevrildi.")
