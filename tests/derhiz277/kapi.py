"""Sabit komut bütçeleri. Süre ölçümü ve bütün kaynakların eşliği ayrı koşar."""
from pathlib import Path
import os
import subprocess as sp
import sys
from tempfile import TemporaryDirectory

sys.path.insert(0, str(Path(__file__).resolve().parent))
from dokum import islevler, kur, lig, metin, olc, topla, yaz


def say(d, ir):
    adlar = kur(d, metin(ir))
    _, args = next(lig(d))
    v = olc(d, adlar, args)
    fn = islevler(v)
    # Kısa lig adlarından ayrı olarak çok baytlı uzun adları ve dört farklı
    # son parça uzunluğunu da ölç. CR, CRLF ve LF aynı dosyada bulunur.
    p = d / "ad.kem"
    yaz(p, "".join(
        f"// sıra {i}\rişlev Türkçe_uzun_işlev_adı_{i:03d}{'a' * (i % 4)}() -> tam32 {{\r\n"
        f"    /* dış /* iç */ */ ver {i};\n}}\n" for i in range(128)))
    uzun = islevler(olc(d, adlar, [p]))
    return {"lig": sum(fn.values()), "lex": topla(v["lex"])[0],
            "kb": fn["kb"], "harf": fn["harf_mi"],
            "özet": uzun["fh_ozet"], "yazım": fn["yaz_str"] + fn["yb"]}


# İlk yeşil ölçümden hesapla: [x * 103 // 100 for x in
# (135773140, 13906422, 1627692, 285980, 217849, 6198191)].
# D-1731 döngü sürümleri 01.01.2027: lig 141892933, yazım 6704304 (aynı payla).
TAVAN = {"lig": 146_149_720, "lex": 14_323_614, "kb": 1_676_522,
         "harf": 294_559, "özet": 224_384, "yazım": 6_905_433}


def denetle(v):
    if v.keys() != TAVAN.keys() or min(v.values()) <= 0:
        raise ValueError("Eksik sayaç")
    asan = [ad for ad, n in v.items() if n > TAVAN[ad]]
    if asan:
        raise ValueError("Tavan", asan)


def kapi(d, ir):
    v = say(d, ir)
    print(v, flush=True)
    p = d / "ret.kem"
    # Üçüncü satırdaki 'tanımsız' öncesi 29 UTF-8 baytı.
    yaz(p, "// Türkçe\r\n/* blok */\rişlev main() -> tam32 { ver tanımsız; }\n")
    r = sp.run([d/"say", "--checkdump", p], capture_output=True,
               env=dict(os.environ, D245_RAPOR=str(d/"rapor")))
    if (r.returncode, r.stdout, r.stderr) != (0, b"T002\t3\t30\n", b""):
        raise ValueError((r.returncode, r.stdout, r.stderr))
    denetle(v)


if __name__ == "__main__":
    with TemporaryDirectory(dir="build", prefix="kapi277-") as td:
        kapi(Path(td), Path("build/codegen.ll"))
    print("DERHIZ277 OK 6 tavan, 2 IR, 1 tanı")
