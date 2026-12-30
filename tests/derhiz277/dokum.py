"""Dalga 245'in blok sayacıyla aynı girdileri her derleyicide yeniden ölç."""
import json
from pathlib import Path
import re
import sys
from tempfile import TemporaryDirectory

TEST = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(TEST / t) for t in ("derhiz245", "lig217", "../test")]
from lig import ISLER, kaynak
from olc import EVRE, girdiler, kur, metin, olc, topla, yaz
from olcek import islevler
from x86_heap_bagla import bagla


def kabuk(d):
    betik = metin(Path("test/bm_x86_uefi_harness.sh"))
    rt, = re.findall(r'^RT="([^"]+)"', betik, re.M)
    ek, = re.findall(r'kem_os_x86_kabuk\.kem\) RT="\$RT ([^"]+)"', betik)
    yollar = [*rt.split(), "runtime/kem_tahliye.kem", *ek.split(),
              "test/ornekler/kem_os_x86_kabuk.kem"]
    p = d / "comb.kem"
    p.write_bytes(b"".join(Path(y).read_bytes() for y in yollar))
    bagla(p)
    return ["--tahliye", "--mimari", "x86_64-none", p]


def lig(d):
    s = kaynak()
    p = d / "lig.kem"
    yaz(p, s)
    yield "lig", [p]
    parcalar = re.findall(r"^(işlev (\w+)\(.*?^\})", s, re.M | re.S)
    govde = {ad: kod for kod, ad in parcalar}
    ek = {"sudoku": "doldur", "kara": "ekle_kara", "oncelik": "indir", "olay": "indir"}
    if len(set(ISLER)) != 34 or len(govde) != len(parcalar) or set(govde) != set(ISLER + list(ek.values())):
        raise ValueError(parcalar)
    for ad in ISLER:
        p = d / (ad + ".kem")
        yaz(p, (govde[ek[ad]] + "\n" if ad in ek else "") + govde[ad] + "\n")
        yield ad, [p]


def isler(d, derleyici):
    yield "derleyici", ["--tahliye", derleyici]
    yield "masa", girdiler(d)["masa"]
    yield from lig(d)
    yield "kabuk", kabuk(d)


def dokum(d, ir, derleyici, rapor):
    adlar = kur(d, metin(ir))
    print("girdi", *EVRE, "toplam", sep="\t")
    tum = {}
    for ad, args in isler(d, derleyici):
        veri = olc(d, adlar, args)
        say = [topla(veri[e])[0] for e in EVRE]
        if not all(say) or sum(say) != sum(islevler(veri).values()):
            raise ValueError((ad, say))
        print(ad, *say, sum(say), sep="\t", flush=True)
        tum[ad] = islevler(veri)
    yaz(rapor, json.dumps(tum, ensure_ascii=False))


if __name__ == "__main__":
    with TemporaryDirectory(dir="build", prefix="derhiz277-") as tmp:
        dokum(Path(tmp), *map(Path, sys.argv[1:]))
