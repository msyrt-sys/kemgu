"""Gerçek dosya girdileri. --olc ile Linux CPU ve RSS ortancaları."""

import random
import sys
import tempfile
from pathlib import Path
from statistics import median

from dilsinama110_ortak import EK, derle, karsilastir, kos, oku

KOK = Path("test/programlar110")
ADLAR = ["ifade", "bicim", "depo", "zamanlayici", "sikistir", "renk"]


def veri(ad, uzun):
    r = random.Random(110)
    if ad == "ifade":
        d = [
            "# hesap",
            "a=2^3^2",
            "b=abs(-4)",
            "a=a/0",
            "a",
            "-31%7",
            "a+b*3",
            "eksik",
            "2^-3",
            "-2^2",
        ]
        for _ in range(2500 if uzun else 50):
            a, b, c = r.sample(range(1, 120), 3)
            d += [
                f"x = max({a},b) * ({b} - {c})",
                f"min(x, -{c}) % {a} + abs(x / {b}) # yorum",
            ]
    if ad == "bicim":
        d = [
            ".en 32",
            ".baslik İlk sayfa",
            ".cift Dizin|12",
            ".cift Uzun bir bölümün başlığı|1000",
            ".en 2",
            ".gir 2",
            "..nokta",
        ]
        for i in range(1200 if uzun else 4):
            d += [
                ".hiza " + ["iki", "orta", "sag", "sol"][i % 4],
                "yazı  araçları\tbirkaç sözcükten oluşan paragrafları",
                "satırlara böler.",
                "> bir gün",
                "+ ilk madde",
                "- bir iki üç dört beş altı yedi sekiz dokuz",
                "",
                " .ciz",
            ]
        d += [".sifir", ".ham", "  a < b", ".son", ".br", "bitti"]
    if ad == "depo":
        d = [
            "get 4",
            "rollback",
            "put 1 8589934593",
            "put -2 9",
            "begin",
            "del 1",
            "save",
            "rollback",
            "get 1",
            "begin",
            "add 1 2",
            "commit",
            "save",
            "del 1",
            "load",
            "list -2 3",
        ]
        for i in range(6000 if uzun else 120):
            k = r.randint(-128, 128)
            d.append(
                r.choice(
                    [
                        f"add {k} {i}",
                        f"put {k} {-i}",
                        f"get {k}",
                        f"del {k}",
                        f"sum -12 {k}",
                        f"count {k} 128",
                    ]
                )
            )
        d += ["list -128 128", "begin", "put 333 999"]
    if ad == "zamanlayici":
        d = ["# işler", "2 3 1 4", "2 6 0 7", "15 4 0 18"]
        g = 15
        for _ in range(390 if uzun else 17):
            g += r.randint(0, 4)
            d.append(f"{g} {r.randint(1, 10)} {r.randrange(5)} {g + r.randint(1, 30)}")
    if ad == "sikistir":
        return (
            bytes(range(256))
            + b"aa"
            + b"b" * 3
            + b"c" * 130
            + b"d" * 131
            + b"e" * 260
            + r.randbytes(255)
        ) * (700 if uzun else 1)
    if ad == "renk":
        d = [
            "işlev örnek() -> tam32 {",
            '  değişken a = "ç<&>"; // yorum',
            "/* çok",
            "/* iç */ satır */",
            "ver 0x2A + 1.5e-3;",
            "}",
            "'a' 'x",
            '"bitmedi',
            r'"+\"iç\"+"',
        ]
        d += oku(KOK / "ifade.kem").splitlines() * (12 if uzun else 1)
    return ("\r\n".join(d) + "\r\n").encode()


def c_derle(d, ad):
    x = d / (ad + "_c" + EK)
    kos(
        [
            "clang",
            "-O2",
            "-std=c11",
            "-fwrapv",
            "-Wall",
            "-Wextra",
            "-Werror",
            KOK / (ad + ".c"),
            "-o",
            x,
        ]
    )
    return x


def kosum(d, ad, ikili, girdi, olc=False):
    dosya = d / "girdi"
    dosya.write_bytes(girdi)
    sonuclar = []
    ilk = b""
    sayac = d / "sayac"
    for i, cmd in enumerate(ikili):
        yol = d / f"son{i}"
        arg = [*cmd, dosya]
        if ad in ("depo", "sikistir"):
            arg.append(yol)
        cpu = []
        bellek = []
        for _ in range(5 if olc and i else 1):
            yol.unlink(missing_ok=True)
            komut = [d / "sure_c", sayac, *arg] if olc and i else arg
            sayac.unlink(missing_ok=True)
            sonuc = kos(komut, program=True)
            if olc and i:
                t, b = map(int, oku(sayac).split())
                cpu.append(t)
                bellek.append(b)
            cikti = (sonuc, yol.read_bytes() if yol.exists() else b"")
            if i:
                for j, v in enumerate(cikti):
                    karsilastir(f"{ad}/{i}/{j}", v, sonuclar[0][0][j])
        if ad == "sikistir":
            geri = d / f"geri{i}"
            geri.unlink(missing_ok=True)
            ac = kos([*cmd, yol, geri, "ac"], program=True)
            karsilastir(f"{ad}/aç/{i}", geri.read_bytes(), girdi)
            if i:
                karsilastir(f"{ad}/özet", ac, ilk)
            else:
                ilk = ac
        sonuclar.append((cikti, median(cpu or [0]), median(bellek or [0])))
    if olc:
        _, c, k = sonuclar
        print(
            ad,
            len(girdi),
            *c[1:],
            *k[1:],
            f"{k[1] / c[1]:.2f}",
            f"{k[2] / c[2]:.2f}",
            flush=True,
        )


def ana(d, olc):
    if olc:
        c_derle(d, "sure")
        print("ad bayt C_us C_KiB K_us K_KiB CPU RSS")
    for ad in ADLAR:
        kaynak = oku(KOK / (ad + ".kem"))
        if not 300 <= len(kaynak.splitlines()) <= 800:
            raise ValueError(ad)
        c = c_derle(d, ad)
        kem = derle(d, kaynak, ad)
        ikili = [[sys.executable, "-B", KOK / "es.py", ad], [c], [kem]]
        kosum(d, ad, ikili, b"")
        kosum(d, ad, ikili, veri(ad, olc), olc)
        print(ad, "OK", flush=True)


if __name__ == "__main__":
    with tempfile.TemporaryDirectory(dir="build") as d:
        ana(Path(d), "--olc" in sys.argv)
