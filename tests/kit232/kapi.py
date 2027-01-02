"""Döngü süreleri makineye bağlıdır. ARM64 gövde boyları ve eşlik zorunlu."""
from decimal import Decimal
from pathlib import Path
import subprocess as sp
import tempfile
import time

from eslik import Fark, KOD, dene, hazirla, kaynak, lig
from kiyas import BOYLAR, yuk
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "lig215"))
from denetle import denetle as lig_denetle

# Clang 18 -O3, .text içindeki her AArch64 komutu dört bayt.
# Sınır işlev başına, sürüm farkı için yaklaşık yüzde on beş pay.
TAVAN = {
    "dizi": {"tablo_kova": 34, "tablo_koy": 356, "tablo_yokla": 311,
             "benzersiz$i32": 153, "dizi_uye$i32": 126, "dizi_kume_ekle$i32": 647,
             "dizi_kume_ekle$ptr": 463, "eslem_bul_ya_da$i32$i32": 259},
    "metin": {"metin_dort": 5, "metin_dortlu": 33, "metin_yinele": 35,
              "tekrarla": 256, "metin_liste_ekle": 92, "birlestir_liste": 282,
              "metin_ilk_aday": 102, "metin_coklu_indeks": 381, "sozluk_karsilastir": 191},
    "json": {"json_yalin": 252, "ja_yalin_kesir": 145, "ja_uzun_tam": 298,
             "json_ayristir": 372},
    "dosya": {"oku_satirlar": 98, "bayt_satirlari": 340},
}

BOZ = {
    "dizi": [
        ("kova", "ver anahtar & (kapasite - 1);", "ver 1 & (kapasite - 1);"),
        ("küme", "ver sayı != 0;", "ver sayı == 0;"),
        ("küme", "s1 == 0 ve değil (x0 == x1)", "s1 == 0"),
        ("küme", "s2 == 0 ve değil (x0 == x2)", "s2 == 0"),
        ("eşlem", "konum = konum | sıra;", "konum = 0;"),
        ("eşlem", "sayı == 1 { ver vs[konum]; }", "sayı == 1 { ver varsayilan; }"),
    ],
    "metin": [
        ("tekrar", "parça = metin_dort(parça);", "parça = birlestir(parça, parça);"),
        ("tekrar", "r = metin_birlestir(r, s);", 'r = metin_birlestir(r, "");'),
        ("liste", "r = metin_birlestir(r, ayrac);", 'r = metin_birlestir(r, "");'),
        ("sözlük", "ikinci < diğer { ver -1;", "ikinci < diğer { ver 1;"),
        ("indeks", "aday > dizi_boyut(d) - m { ver hiç; }", "aday > dizi_boyut(d) - m { ver değer(0); }"),
        ("indeks", "değil vektor_veya_azalt(vektor_esit(x, a) & vektor_esit(y, b))", "doğru"),
    ],
    "json": [
        ("red", "m = m * 1000 +", "m = m * 100 +"),
        ("tam", "ilk != 0 { m = 0 - m; }", "ilk != 0 { m = m; }"),
        ("değer", "değişken m = tam;", "değişken m: tam64 = 0;"),
        ("denetim", "vektor_min(x) < 32 { ver yanlış; }", "vektor_min(x) < 0 { ver yanlış; }"),
        ("denetim", "ver değil json_ozel(kuyruk, oku);", "ver doğru;"),
    ],
    "dosya": [
        ("satır", "m = m >> 1;\n        }\n        i = bitiş;", "m = 0;\n        }\n        i = bitiş;"),
        ("satır", "vektor_esit(v, lf) | vektor_esit(v, nul)", "vektor_esit(v, lf)"),
    ],
}


def arm(ll):
    o = ll.with_suffix(".arm.o")
    sp.run(["clang", "-target", "aarch64-linux-gnu", "-O3", "-Wno-override-module",
            "-c", ll, "-o", o], timeout=20, check=True)
    satirlar = sp.check_output(["llvm-nm", "-S", "--defined-only", o],
                               timeout=5, encoding="utf-8")
    komut = {}
    for s in satirlar.splitlines():
        alan = s.split()
        if len(alan) == 4 and alan[2] in ("t", "T"):
            boy = int(alan[1], 16)
            if boy % 4:
                raise ValueError(s)
            komut[alan[3]] = boy // 4
    return komut


def sinir(olcum, tavan):
    for ad, en in tavan.items():
        if not 0 < olcum[ad] <= en:
            raise Fark(ad, olcum[ad], en)


def kirmizi(ad, islem, *args):
    try:
        islem(*args)
    except Fark as hata:
        if hata.args[0] != ad:
            raise
        print("KIRMIZI", ad, flush=True)
        return
    raise ValueError("Sessiz bozma " + ad)


def siralama(metin):
    kaynaklar = lig.oku("docs/drivers/codex226_lig.tsv").splitlines()[1:]
    kalan = sorted((s.split("\t") for s in kaynaklar if float(s.split("\t")[5]) < 103),
                   key=lambda x: float(x[5]))
    satirlar = metin.splitlines()[1:]
    if len(kalan) != 40 or len(satirlar) != 40:
        raise Fark("sıra")
    for i, (x, s) in enumerate(zip(kalan, satirlar), 1):
        y = s.split("\t")
        if len(y) != 6 or y[:4] != [str(i), x[0], x[1], x[5]] or not all(y[4:]):
            raise Fark("sıra")


def kucuk_girdi(metin):
    # Süreyi kapıda yeniden ölçme. Kaydedilen ham değerlerle %3 sınırını denetle.
    lig_denetle(metin)
    for s in metin.splitlines()[1:]:
        ad, n, _, once, son, _, _ = s.split("\t")
        if int(n) == yuk(ad, BOYLAR[0]) and 100 * Decimal(son) > 103 * Decimal(once):
            raise Fark("küçük girdi", ad, n, once, son)


def kapi(d):
    s = lig.oku("docs/drivers/codex232_sira.tsv")
    siralama(s)
    kirmizi("sıra", siralama, s.rsplit("\n", 2)[0])
    lig_denetle(lig.oku("docs/drivers/codex232_ilk.tsv"))
    son = lig.oku("docs/drivers/codex232_lig.tsv")
    kucuk_girdi(son)
    # Oranları da güncelle. Ret gerekçesi yalnız küçük girdinin gerilemesi olsun.
    ornek = next(s for s in son.splitlines() if s.startswith("json.tam_oku\t3\t"))
    sinirda = "json.tam_oku\t3\t103\t100\t103\t100.00\t0.971"
    asim = "json.tam_oku\t3\t104\t100\t104\t100.00\t0.962"
    kucuk_girdi(son.replace(ornek, sinirda))
    kirmizi("küçük girdi", kucuk_girdi, son.replace(ornek, asim))
    hazirla(d)
    for ad in KOD:
        kod = kaynak(ad)
        ll = dene(d, ad, kod)
        say = arm(ll)
        tavan = TAVAN[ad]
        sinir(say, tavan)
        print("ARM64", {k: say[k] for k in tavan}, flush=True)
        for k, n in tavan.items():
            kirmizi(k, sinir, {**say, k: n + 1}, tavan)
        for j, (hedef, eski, yeni) in enumerate(BOZ[ad]):
            if kod.count(eski) != 1 or eski == yeni:
                raise ValueError((hedef, eski, kod.count(eski)))
            kirmizi(hedef, dene, d, f"{ad}_{j}", kod.replace(eski, yeni), 64, True)


if __name__ == "__main__":
    bas = time.monotonic()
    lig.sinirla()
    with tempfile.TemporaryDirectory(dir="build", prefix="kit232-") as tmp:
        kapi(Path(tmp))
    print("KIT232 OK", sum(map(len, TAVAN.values())), "tavan,",
          sum(map(len, BOZ.values())), "kaynak bozması,", round(time.monotonic()-bas, 2), "sn")
