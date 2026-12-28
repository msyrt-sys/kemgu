"""Duvar saatinden bağımsız büyüme kapısı. Yalnız geçici IR kopyasına sayaç ekler."""
from collections import Counter
from pathlib import Path
import re
import subprocess
import sys
from tempfile import TemporaryDirectory
from time import monotonic

from aile import ikililer, kaynak, yaz

# İşlev girişi ve geri dallar. Dört kat genişliğe karşı derinlikte dört ek çağrı.
ORNEK = {
    "işlev": ("llvm", 400, None),
    "çeşit": ("check", 200, {"tanim_tipleri", "boy_gez"}),
    "iç_dizi": ("llvm", 200, {"ky_gecen_topla"}),
    "çağrı": ("check", 16, {"kontrol_dugum"}),
}


def bilinenler(yol):
    liste = {}
    for satir in yol.read_text(encoding="utf-8").splitlines():
        ad, kod, neden = satir.split("\t")
        if ad in liste or ad not in ORNEK or not kod or not neden.strip():
            raise ValueError(satir)
        liste[ad] = kod
    return liste


def kur(d, ir):
    adlar = []

    def ekle(m):
        govde = m[0]
        etiketler = {"entry"}
        for dal in re.finditer(r"label %(bb\d+)", govde):
            if "\n" + dal[1] + ":" in govde[:dal.start()]:
                etiketler.add(dal[1])

        def say(s):
            if s[1] not in etiketler:
                return s[0]
            adlar.append(m[1])
            return s[0] + f"\n  call void @say124(i32 {len(adlar)-1})"

        return re.sub(r"^(entry|bb\d+):", say, govde, flags=re.M)

    kod = re.sub(r"^define [^\n]+?@([^ (]+)\(.*?^}", ekle, ir.read_text(encoding="utf-8"),
                 flags=re.M | re.S)
    gereken = set().union(*(a or set() for _, _, a in ORNEK.values()))
    if gereken.difference(adlar):
        raise ValueError(f"sayaç eksik {gereken.difference(adlar)}")
    (d / "say.ll").write_text(kod + "\ndeclare void @say124(i32)\n", encoding="utf-8", newline="")
    (d / "say.c").write_text(r"""
#include <stdio.h>
static unsigned long long s[%d];
void say124(int i) { ++s[i]; }
__attribute__((destructor)) static void dok(void) {
    for (int i = 0; i < %d; i++) if (s[i]) fprintf(stderr, "%%d %%llu\n", i, s[i]);
}
""" % (len(adlar), len(adlar)), encoding="utf-8", newline="")
    x = d / ("say.exe" if sys.platform == "win32" else "say")
    subprocess.run(["clang", "-O0", d / "say.ll", d / "say.c", "build/kdl_runtime.o",
                    "-lm", "-lpthread", "-o", x], check=True, timeout=30)
    return x, adlar


def olc(x, adlar, kip, yol, sec):
    r = subprocess.run([x, "--" + kip, yol], capture_output=True, timeout=8, check=True)
    if not r.stdout.startswith(b"OK: " if kip == "check" else b"target triple"):
        raise ValueError((kip, yol, r.stdout[:120]))
    sayilar = Counter()
    for satir in r.stderr.splitlines():
        i, adet = map(int, satir.split())
        sayilar[adlar[i]] += adet
    if not sayilar["parse_program"]:
        raise ValueError("ayrıştırma sayacı boş")
    return sum(sayilar.values()) if sec is None else sum(sayilar[k] for k in sec)


def karar(ad, oran, liste):
    if ad in liste:
        if oran < 7:
            raise ValueError(f"{liste[ad]} giderilmiş, bilinen.tsv kaydını kaldır")
        if oran > 48:
            raise ValueError(f"bilinen sınırı aşıldı {ad}")
    elif oran > (2 if ad == "çağrı" else 4**1.3):
        raise ValueError(f"yeni gerileme {ad}")


def ana(ir, liste):
    bas = monotonic()
    cift = set(ikililer())
    if len(cift) != 1230 or any(b + "+" + a not in cift for a, b in (x.split("+") for x in cift)):
        raise ValueError("karışık aile sayısı veya sırası değişti")
    hatalar = []
    with TemporaryDirectory(dir="build", prefix="buyume124-") as td:
        d = Path(td)
        x, adlar = kur(d, ir)
        for ad in ("kutu", "sınır", "modüller", "kullan", "dizi+çağrı", "kapanış+eşleş"):
            for hata in (False, True):
                program = kaynak(ad, 12, True, hata)
                satir = len(program["ana.kem"].splitlines()) - 1
                beklenen = f"T020\t{satir}\t1\n".encode() if hata else b"OK\n"
                r = subprocess.run([x, "--checkdump", yaz(d, program)], capture_output=True,
                                   timeout=5, check=True)
                if r.stdout != beklenen:
                    raise ValueError((ad, beklenen, r.stdout))
        for ad, (kip, n, sec) in ORNEK.items():
            derin = ad == "çağrı"
            ust = n + 4 if derin else 4 * n
            a, b = [olc(x, adlar, kip, yaz(d, kaynak(ad, boy, derin)), sec) for boy in (n, ust)]
            if min(a, b) <= 0:
                raise ValueError(f"{ad} sayacı boş")
            print(f"{ad} {kip} {n}→{ust} sayaç {a}→{b} oran {b/a:.3f}", flush=True)
            try:
                karar(ad, b/a, liste)
            except ValueError as e:
                hatalar.append(str(e))
    if hatalar:
        raise ValueError(", ".join(hatalar))
    print(f"BÜYÜME124 OK · 12 ikiz örneği, 4 oran, {len(liste)} bekleyen, {monotonic()-bas:.2f} s")


if __name__ == "__main__":
    ana(Path(sys.argv[1]), bilinenler(Path(__file__).with_name("bilinen.tsv")))
