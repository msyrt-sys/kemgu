"""Çalışan çağrıları LLVM giriş ve dönüş noktalarında ölç. Çıktı TSV, süre ns."""

import re
import subprocess
import sys
from collections import defaultdict
from pathlib import Path
from tempfile import TemporaryDirectory

from dilsinama110_ek import yerel
from dilsinama110_ortak import DER, RT, SINIR, kos, oku
from dilsinama110_std import KOK, MODULLER, girdiler

SIFIR = [
    "json",
    "metin",
    "opsiyonel",
    "karsilastir",
    "sayisal",
    "dosya",
    "kilit",
    "semafor",
    "bariyer",
    "regex",
    "ag",
    "sonuc",
]
ADLAR = [
    (str(p.with_suffix("")).replace("/", "."), ad)
    for p in sorted(Path("stdlib").rglob("*.kem"))
    for ad in re.findall(r"^genel\s+(?:\w+\s+)*?işlev\s+(\w+)", oku(p), re.MULTILINE)
]


def ekle(ir, modul):
    sira = None
    for satir in ir.splitlines():
        if satir.startswith("define "):
            ad = satir.split("@")[1].split("(")[0].split("$")[0]
            yol, _, islev = ad.rpartition(".")
            anahtar = (yol or modul, islev)
            sira = ADLAR.index(anahtar) if anahtar in ADLAR else None
        if sira is not None and satir.lstrip().startswith("ret "):
            yield f"  call void @ekle110(i32 {sira}, i64 %bas110)"
        yield satir
        if sira is not None and satir == "entry:":
            yield "  %bas110 = call i64 @simdi110()"
    yield "declare i64 @simdi110()"
    yield "declare void @ekle110(i32, i64)"


def programlar():
    for p in sorted(Path("stdlib").rglob("*.kem")):
        if "kripto" in str(p):
            continue
        test = Path("test/stdlib") / ("test_" + p.name)
        if p.stem == "bariyer":
            continue  # İki görevli örnek yerine tek katılımcılı ölçüm aşağıda.
        yield p, test, oku(p) + oku(test), [], 0 if p.stem in SIFIR else 42
    for ad in MODULLER + ["dizi", "opsiyonel", "sonuc", "ek", "uyum", "bariyer", "ag"]:
        test = KOK / (ad + ".kem")
        p = Path("stdlib") / test.name
        kaynak = (oku(p) if p.exists() else "") + oku(test)
        if ad in MODULLER:
            xs = list(girdiler(ad, 8))
            arg = [x if isinstance(x, str) else ",".join(map(str, x)) for x in xs]
        else:
            arg = ["0", "1", "30"]
        if ad not in ("uyum", "bariyer", "ag"):
            kaynak += oku(KOK / "ortak.kem")
        yield p, test, kaynak, arg, 0


def olc(d, p, test, kaynak, arg, bekle):
    f = d / "ornek.kem"
    f.write_text(kaynak, encoding="utf-8")
    ir = kos([DER, "--llvm", f]).decode()
    ll = d / "olc.ll"
    ll.write_text(
        "\n".join(ekle(ir, str(p.with_suffix("")).replace("/", "."))) + "\n",
        encoding="utf-8",
    )
    x = d / "olc"
    kos(
        [
            "clang",
            "-O2",
            ll,
            KOK / "saat.c",
            f"-DADET={len(ADLAR)}",
            RT,
            "-lm",
            "-lpthread",
            "-o",
            x,
        ]
    )
    print(test, file=sys.stderr, flush=True)
    for tur in range(8):

        def calistir(*args):
            cmd = [x.resolve(), *args]
            return subprocess.run(
                [SINIR, *cmd] if SINIR.is_file() else cmd,
                capture_output=True,
                check=False,
                timeout=20,
                cwd=d,
            )

        r = yerel(calistir) if test == KOK / "ag.kem" else calistir(*arg)
        if r.returncode != bekle:
            raise RuntimeError((test, r.returncode, r.stdout[:300], r.stderr[:300]))
        for i, n, ns in re.findall(rb"STD110 (\d+) (\d+) (\d+)", r.stderr):
            yield int(i), tur, int(n), int(ns)


def tablo(d):
    kayit = defaultdict(lambda: [0] * 8)
    testler = defaultdict(set)
    sayi = defaultdict(int)
    for p, t, kaynak, arg, bekle in programlar():
        for i, tur, n, ns in olc(d, p, t, kaynak, arg, bekle):
            testler[i].add(t.relative_to("test/stdlib").as_posix())
            kayit[i][tur] += ns
            sayi[i] += n
    # Panik dönüş sayacına ulaşmaz. Aynı testin belgelenmiş ayrı girişini ölç.
    from time import perf_counter_ns

    from dilsinama110_ortak import derle

    x = derle(
        d,
        oku("stdlib/temel/denetli.kem") + oku("test/stdlib/test_denetli.kem"),
        "panik",
    )
    i = ADLAR.index(("stdlib.temel.denetli", "panikle"))
    for tur in range(8):
        cmd = [x.resolve(), "1"]
        bas = perf_counter_ns()
        r = subprocess.run(
            [SINIR, *cmd] if SINIR.is_file() else cmd,
            capture_output=True,
            check=False,
            timeout=20,
            cwd=d,
        )
        kayit[i][tur] = perf_counter_ns() - bas
        if r.returncode not in (-6, 134) or b"PANIK: elle istendi" not in r.stderr:
            raise RuntimeError("denetli: panik doğrulanamadı")
        testler[i].add("test_denetli.kem")
        sayi[i] += 1
    print(
        "modül",
        "işlev",
        "ölçülen test",
        "sınır tanığı",
        "çağrı",
        "1",
        "2",
        "4",
        "8",
        sep="\t",
    )
    for i, (mod, ad) in enumerate(ADLAR):
        if not sayi[i]:
            raise RuntimeError(f"Çalışmayan işlev: {mod}.{ad}")
        test = sorted(testler[i])
        sinir = []
        for t in test:
            if t.startswith("dalga110/"):
                sinir.append(t.split("/")[-1])
            else:
                s = re.sub("//.*", "", oku(Path("test/stdlib") / t))
                for numara, satir in enumerate(s.splitlines(), 1):
                    if re.search(rf"\b{ad}\s*(?:::<.*?>)?\(", satir) and re.search(
                        r'""|\[\]|\b(?:0|1|2147483647|2147483648)\b|hiç|"(?:[^"]*)[ÇĞİÖŞÜçğıöşü][^"]*"',
                        satir,
                    ):
                        sinir.append("satır " + str(numara))
                        break
        print(
            mod,
            ad,
            ",".join(test) or "-",
            ",".join(sinir) or "-",
            sayi[i],
            *(sum(kayit[i][:k]) for k in [1, 2, 4, 8]),
            sep="\t",
        )


if __name__ == "__main__":
    with TemporaryDirectory(dir="build") as klasor:
        d = Path(klasor)
        (d / "build").mkdir()
        # test_dosya kendi kaynağını okuyup kapatılan tutamacı da denetler.
        kaynak = Path("test/stdlib/test_dosya.kem")
        (d / kaynak).parent.mkdir(parents=True)
        (d / kaynak).write_bytes(kaynak.read_bytes())
        (d / "Makefile").touch()
        tablo(d)
