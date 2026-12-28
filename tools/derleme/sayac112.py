"""Kararlı olay sayıları ve ayrı, sayaçsız bir ikiliden CPU örnekleri."""

import argparse
from bisect import bisect_right
from collections import Counter
from pathlib import Path
import re
import subprocess
from tempfile import TemporaryDirectory

from deney112 import EKLER, KOK, RT, bagla, degistir, ir, kos, nesne, oku
from dilsinama110_ortak import SINIR
from dilsinama110_program import ADLAR, veri
from konum112 import konumlar, satirlar
from kucuk112 import BOY, kucuk
from olcum112 import buyut


def sayacli(d):
    # Önişlemci aynı adlı yerel dosyaya öncelik verir. Asıllar salt okunur.
    s = oku(RT)
    b = oku(Path("runtime/kdl_bolge.c"))
    z = oku(Path("runtime/kdl_dizi.inc"))
    def ekle(kod, imza, ek):
        return degistir(kod, imza, imza + "\n    " + ek)

    b = ekle(b, "void *kdl_bolge_ayir_dene(KdlBolge *b, uint64_t n) {", "ayir++; bayt += n;")
    b = ekle(b, "void kdl_bolge_serbest(KdlBolge *b) {", "birak++;")
    z = ekle(z, "static void kdl_dizi_buyut(KdlBolge *rho, KdlDizi *d, int32_t yeni_kap, size_t eb) {", "buyu++;")
    z = ekle(z, "char *r = (char *)kdl_bolge_ayir(b, (size_t)uz + 1);", "metin += uz;")
    z = ekle(z, "memcpy(d->veri, s, (size_t)n);", "metin += n;")
    s = ekle(s, "int32_t kdl_dosya_bayt_oku(uint64_t h) {", "okuma++;")
    s = ekle(s, "int32_t kdl_dosya_parca_oku(KdlBolge *rho, uint64_t h, KdlDizi *d, int32_t en, int32_t satir) {",
             "okuma++;")
    s = ekle(s, "int8_t kdl_metin_bayt(const char *s, int32_t i) {", "onek++;")
    s = ekle(s, "static const char *kdl_metin_kes_b(KdlBolge *kdl_b, const char *s, int32_t baslangic, int32_t uzunluk) {", "kes++;")
    yol = d / "sayac"
    yol.mkdir()
    (yol / "kdl_bolge.c").write_text(b, encoding="utf-8")
    (yol / "kdl_dizi.inc").write_text(z, encoding="utf-8")
    isim = "ayir bayt birak buyu metin kes onek okuma sinir hizli".split()
    ek = ", ".join(isim)
    rapor = " ".join(["%llu"] * len(isim))
    s = f"static unsigned long long {', '.join(isim[:-2])};\nunsigned long long sinir, hizli;\n" + s + f"""
__attribute__((destructor)) static void say112(void) {{
    fprintf(stderr, "{rapor}\\n", {ek});
}}
"""
    return nesne(yol, "olay", s)


def say(d, ll, rt, args):
    # Ölçülen sayı IR'daki erişim sayısıdır. LLVM'in elediği sınamalar dahildir.
    # D-1272 aynı erişimi göze boyunu yeniden sormayan alh/yazh yoluna taşıyabilir.
    for ek, ad in (("", "sinir"), ("h", "hizli")):
        ll = re.sub(rf"(define internal [^\n]+ @kdl\.(?:al|yaz){ek}\.\w+\([^\n]+\n\w+:\n)",
                    rf"\1  %adet112 = load volatile i64, ptr @{ad}\n  %yeni112 = add i64 %adet112, 1\n  store volatile i64 %yeni112, ptr @{ad}\n", ll)
        ll += f"\n@{ad} = external global i64\n"
    x = bagla(d, "say", ll, rt)
    p = calistir(x, args)
    sonuc = tuple(map(int, p.stderr.split()))
    if len(sonuc) != 10:
        raise ValueError(p.stderr)
    return p.stdout, sonuc


def calistir(x, args, cpu=None):
    cmd = [SINIR] if SINIR.is_file() else []
    if cpu is not None:
        cmd += ["taskset", "-c", str(cpu)]
    return subprocess.run([*cmd, x, *args], capture_output=True, check=True, timeout=300)


def profil(d, ll, args, rt, cpu):
    isaretli, sinif = konumlar(ll)
    x = bagla(d, "ornek", isaretli, rt, "-no-pie", EKLER / "ornek112.c")
    pc = [int(s, 16) for s in calistir(x, args, cpu).stderr.splitlines()]
    satirlar(sinif, x, pc)
    tablo = {}
    for satir in kos(["nm", "-nS", x]).decode().splitlines():
        a = satir.split()
        if len(a) == 4 and a[2] in ("t", "T"):
            tablo[int(a[0], 16)] = (int(a[1], 16), a[3])
    bas = sorted(tablo)
    komut = {}
    for satir in kos(["objdump", "-d", x]).decode().splitlines():
        m = re.match(r"\s*([0-9a-f]+):\s+[0-9a-f]+\s+(\S+)", satir)
        if m:
            komut[int(m[1], 16)] = m[2]
    adet = Counter()
    for adres in pc:
        i = bisect_right(bas, adres)-1
        boy, isim = tablo[bas[i]]
        if i < 0 or adres >= bas[i]+boy:
            isim = "dis"
        adet[isim] += 1
    print("PC", len(pc), "çağrı", sum(komut.get(a) in ("bl", "blr", "call") for a in pc),
          "koşullu", sum(komut.get(a, "").startswith(("b.", "cb", "tb", "j")) for a in pc), adet, flush=True)


def profil_kos(cpu, adlar):
    with TemporaryDirectory(dir="build", prefix="pc112-") as td:
        kok = Path(td)
        rt = nesne(kok, "rt", oku(RT))
        sayac = sayacli(kok)
        for ad in adlar:
            d = kok / ad
            d.mkdir()
            g = d / "g"
            if ad in ADLAR:
                g.write_bytes(buyut(ad))
                ll = ir(d, oku(KOK / (ad+".kem")))
                ek = [d / "son"] if ad in ("sikistir", "depo") else []
            else:
                _, ek = kucuk(d, ad, rt, g, True)
                ll = oku(d / "temel.ll")
            print(ad, *say(d, ll, sayac, [g, *ek])[1], flush=True)
            profil(d, ll, [g, *ek], rt, cpu)
            g.unlink()


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--cpu", type=int, required=True)
    ap.add_argument("adlar", nargs="*")
    a = ap.parse_args()
    profil_kos(a.cpu, a.adlar or [*ADLAR, *BOY])
