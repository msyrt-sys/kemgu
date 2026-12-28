"""Her değişiklik geçici kaynağa bir kez uygulanmalı ve değer farkı üretmeli."""
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory

from eslik import KAYNAK, derle, oku, yarimlar

KURALLAR = [
    ("eksi sıfır", "hane==0 { ver isaret;", "hane==0 { ver 0;"),
    ("sonlu taşma", "ks_mutlak(bit)>=KS_SON", "ks_mutlak(bit)>KS_SON"),
    ("yarım çift", "(m&1)!=0", "(m&1)==0"),
    ("kuyruk", "atik = doğru;", "atik = yanlış;"),
    ("üs işareti", "eksi = c==45;", "eksi = c==43;"),
    ("alt çizgi", "ks_bayt(q)==95", "ks_bayt(q)==94"),
    ("bilimsel eşik", "e < -4 veya", "e < -3 veya"),
    ("geri okuma", "adet==17 veya", "adet>=15 veya"),
    ("seri hassasiyet", "eğer ilk==6 {", "eğer ilk==5 {"),
]


def dene():
    metin = oku(KAYNAK)
    veri = "\n".join(yarimlar()).encode()
    for ad, eski, yeni in KURALLAR:
        if metin.count(eski) != 1:
            raise ValueError(ad)
        bozuk = metin.replace(eski, yeni)
        adet = bozuk.count(yeni) - metin.count(yeni)
        if adet != 1 or eski in bozuk:
            raise ValueError("Uygulanmadı "+ad)
        with TemporaryDirectory(dir="build", prefix="boz132-") as td:
            exe = derle(Path(td), bozuk)
            r = subprocess.run([exe, "1000"], input=veri, capture_output=True, timeout=30)
            if r.returncode != 3 or not r.stderr.startswith(b"FARK "):
                raise ValueError(f"{ad} rc={r.returncode} {r.stderr[:200]}")
            print(ad, adet, r.stderr[:60].decode(), flush=True)


if __name__ == "__main__":
    dene()
