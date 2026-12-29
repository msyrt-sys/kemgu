"""Yalnız derlenmiş ana.ll içinde dene0 gövdesini değiştir, ikizi koru."""

import re
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path("tools/matris163").resolve()))

from kapi import denetle
from kos import KIPLER, degerlendir, derle, yurut
from model import matris

# Ad, birleşim, gövdede tam bir kere eşleşmesi gereken parça ve karşılığı.
YAZ = r"  store volatile i64 {}, ptr %\d+"
DAR = r"  %dar = trunc i64 \1 to i32\n  %genis = zext i32 %dar to i64\n  store volatile i64 %genis,"
ADIM = r'  (%\d+) = (call i32 @"adım"\(ptr %rho, i32 \d\))\n'


def ters(m):
    # Çağrıları değiş tokuş et, dönen değerleri eski kullanıcılarına ver.
    # Böylece yalnız günlük değişsin. Numaralı SSA adları sırada kalmalı.
    a, x, b, y, devam = m.groups()
    def degistir(es):
        return {a: b, b: a}.get(es[0], es[0])
    yeni = re.sub(r"%\d+", degistir, devam)
    return f"  {a} = {y}\n  {b} = {x}\n{yeni}"


BOZMALAR = [
    ("yazmayı sil", "çift_değişir/tam64/bütün", YAZ.format(8589934631), ""),
    ("ilk yazmayı sil", "eşleş_başvurusu/tam64/iki_yaz", YAZ.format(29), ""),
    ("geçici adresi oku", "geçici/tam64/f", r"load i64, ptr (%\d+)", r"ptrtoint ptr \1 to i64"),
    ("kopya adresini oku", "tur_başvurusu/tam64/kopyala",
     r"load i64, ptr (%\d+)(?=\n  store i64 %\d+, ptr)", r"ptrtoint ptr \1 to i64"),
    ("32 bite daralt", "alan_başvurusu/tam64/ikinci", r"  store volatile i64 (8589934631),", DAR),
    ("8 bite daralt", "yük_başvurusu/dtam64/bütün", r"  store volatile i64 (17179869217),",
     DAR.replace("i32", "i8")),
    ("argüman sırası", "sıra/yalın/argüman", ADIM + ADIM + r"([\s\S]*)", ters),
    ("alan sırası", "sıra/etiketli/yapı", ADIM + ADIM + r"([\s\S]*)", ters),
    ("komşuyu değiştir", "alıcı_alan/tam64/değiştir", "i32 47, 2", "i32 46, 2"),
]


def boz(kaynak, desen, yerine):
    govde = re.findall(r"^define i64 @dene0\(.*?^}", kaynak, re.M | re.S)
    if len(govde) != 1:
        raise ValueError("tek dene0 gövdesi bekleniyor")
    yeni, sayi = re.subn(desen, yerine, govde[0])
    if sayi != 1 or yeni == govde[0]:
        raise ValueError(f"bozma uygulanamadı: {desen}, eşleşme {sayi}")
    return kaynak.replace(govde[0], yeni, 1)


def dene(d, ad, desen, yerine):
    with tempfile.TemporaryDirectory(prefix="boz165-", dir="build") as yer:
        dizin = Path(yer).resolve()
        derle(dizin, [d])
        dosya = dizin / "ana.ll"
        kaynak = dosya.read_text(encoding="utf-8")
        for kip in KIPLER:
            deger = yurut(dizin, kip, 1)[0]
            denetle([degerlendir(d, kip, deger)], {})
        dosya.write_text(boz(kaynak, desen, yerine), encoding="utf-8", newline="")
        for kip in KIPLER:
            gelen = yurut(dizin, kip, 1)[0]
            sonuc = degerlendir(d, kip, gelen)
            try:
                denetle([sonuc], {})
            except ValueError as hata:
                if "yeni sapma" not in str(hata) or sonuc[2] != "yanlış değer":
                    raise
                print(ad, d.ad, kip, "yakalandı", gelen, flush=True)
            else:
                raise ValueError(f"sessiz bozma: {ad} {d.ad} {kip}")


if __name__ == "__main__":
    durumlar = {d.ad: d for d in matris() if d.sinif == "geçerli"}
    for ad, birlesim, desen, yerine in BOZMALAR:
        dene(durumlar[birlesim], ad, desen, yerine)
    print(f"MATRIS163 LLVM BOZMA OK {len(BOZMALAR)} × {len(KIPLER)}")
