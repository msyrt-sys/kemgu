"""Günlük programların kâhini: python3 -B tests/tutar266/gunluk.py"""
import datetime
from fractions import Fraction
import math
from pathlib import Path
import statistics
import subprocess
import tempfile

from aritmetik import kosum

KOK = Path("ornekler/gunluk")


def vakalar():
    d = [4, 2, 2, 4, 9]
    g = ",".join(map(str, d))
    for ad, f in [("paket", lambda a: math.gcd(*a)), ("ortanca", lambda a: int(statistics.median(a))),
                  ("sik", statistics.mode), ("ortalama", lambda a: sum(a)//len(a)),
                  ("cesit", lambda a: len(set(a))), ("aciklik", lambda a: max(a)-min(a))]:
        vakalar = [(g, f(d)), ("0", f([0])), ("4,x", None)]
        if ad in ("ortanca", "ortalama", "sik"):
            # İlk üç girdide üç ölçü de aynı yanıtı veriyordu.
            ayir = [1, 1, 3, 8, 37]
            # İki ortanca, tam32 dışına taşan toplam, dar aralıkta
            # eşit sıklık ve vektörün hemen iki yanındaki boylar.
            for xs in [ayir, [8, 1, 2, 7], [999999999]*3,
                       *[[6, 5, 5, 6]*(n//4) + [7]*(n%4) for n in (15, 16, 17)]]:
                vakalar.append((",".join(map(str, xs)), f(xs)))
        if ad == "paket":
            vakalar.extend([("1000000000", None), ("3,,6", None), ("", None)])
        yield ad, vakalar
    yield "periyot", [("12,18", math.lcm(12, 18)), ("0,0", math.lcm(0, 0)), ("1", None),
                      ("46340,46339", math.lcm(46340, 46339)), ("46341,1", None)]
    yield "esik", [("59,60,100,60", sum(x >= 60 for x in [59, 60, 100, 60])),
                   ("0", 0), ("101", None)]
    yield "oran", [("6,9", Fraction(6, 9)), ("0,1", "0/1"), ("1,0", None)]
    paylar = [("1,0,1,1", None), ("1,1,1,0", None), ("1,2", None)]
    for a, b, c, d in [(2, 4, 1, 2), (0, 1, 1, 2), (65536, 1, 0, 65536),
                       (900000000, 600000000, 600000000, 400000000)]:
        esit = Fraction(a, b) == Fraction(c, d)
        paylar.append((f"{a},{b},{c},{d}", "eşit" if esit else "farklı"))
    yield "paylar", paylar
    for ad, f in [("hafta", datetime.date.weekday), ("yilgun", lambda x: x.timetuple().tm_yday)]:
        yield ad, [("2024,2,29", f(datetime.date(2024, 2, 29))), ("1,1,1", f(datetime.date.min)),
                   ("1900,2,29", None)]
    for ad, dk in [("mola", 15), ("hazirlik", -30)]:
        def saat(s):
            t = datetime.datetime.strptime(s, "%H:%M") + datetime.timedelta(minutes=dk)
            return t.strftime("%H:%M")
        iyi = ["12:35", "00:00", "23:59"]
        kotu = ["x", "24:00", "07:60", "9:00", "01:a2", "00:00:00"]
        yield ad, [(s, saat(s)) for s in iyi] + [(s, None) for s in kotu]
    yield "etiket", [(" ç ", "ç".zfill(6)), ("1234567", "1234567"), (" ", None)]
    yield "uzanti", [("ş.tar.gz", "ş.tar.gz".rsplit(".", 1)[1]), ("a.x", "x"), (".profil", None)]
    yield "ayna", [("ayışığı", "ayışığı"[::-1]), ("🐟", "🐟"), ("", None)]
    yield "uzunluk", [("gün🐟", len("gün🐟")), ("a", len("a")), ("", None)]
    yield "alan", [("a;b;c", len("a;b;c".split(";"))), (";", len(";".split(";"))), ("", None)]
    yield "liste", [("a, b,ç ", " · ".join(["a", "b", "ç"])), ("a", "a"), ("a,,b", None)]


def kaynaklar():
    yollar = {p.stem: p for p in Path("ornekler/gunluk").glob("*.kem")}
    adlar = {ad for ad, _ in vakalar()}
    if len(adlar) != 20 or yollar.keys() != adlar | {"ortak"}:
        raise ValueError("Günlük program dizini ve kâhin uyuşmuyor")
    return [*yollar.values(), Path("tests/tutar266/sozlesme.kem")]


def oku(yol):
    return yol.read_text(encoding="utf-8")


class Fark(AssertionError):
    """Derlenen ve olağan çıkış yapan programın cevabı farklı."""


def calistir(yer, ad, ortak, girdiler, kod=None):
    (yer / "ortak.kem").write_text(ortak, encoding="utf-8", newline="")
    ikili = kosum.derle(yer, kod or oku(KOK / (ad + ".kem")))
    for girdi, cevap in girdiler:
        r = subprocess.run([ikili, girdi], cwd=yer, timeout=4, capture_output=True,
                           stdin=subprocess.DEVNULL)
        beklenen = (1, "geçersiz") if cevap is None else (0, str(cevap))
        if r.returncode not in (0, 1) or r.stderr:
            raise RuntimeError((ad, girdi, r.returncode, r.stderr))
        if (r.returncode, r.stdout.replace(b"\r\n", b"\n")) != (
                beklenen[0], (beklenen[1] + "\n").encode()):
            raise Fark((ad, girdi, beklenen, r.returncode, r.stdout))


def denetle():
    ortak = oku(KOK / "ortak.kem")
    deneyler = dict(vakalar())
    kaynaklar()
    for ad, girdiler in deneyler.items():
        with tempfile.TemporaryDirectory(dir="build", prefix="gunluk266-") as td:
            calistir(Path(td), ad, ortak, girdiler)
    print(len(deneyler), "program", sum(map(len, deneyler.values())), "girdi")


if __name__ == "__main__":
    denetle()
