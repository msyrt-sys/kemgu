"""Altı örneği tip, çıkış, stdout ve derlenen tek-kural bozmasıyla dene."""

from collections import OrderedDict
import csv
from io import StringIO
import json
from pathlib import Path
import random
import re
import statistics
import subprocess as sp
import tempfile

from ortak import derle, oku


def arama(r):
    for kip in ("tam", "harf", "say", "sözcük"):
        for s in ["İzmir içinde\nİyi", "göl gölge göl!\ngöl", "aaaaa", "", "ç🐈 a a"]:
            for aranan in ("i", "göl", "aa", "a"):
                cikti, adet, dolu = [], 0, 0
                for no, satir in enumerate(s.split("\n"), 1):
                    t = (
                        satir.translate(str.maketrans("Iİ", "ıi")).lower()
                        if kip == "harf"
                        else satir
                    )
                    once = adet
                    for m in re.finditer(re.escape(aranan), t):
                        if kip == "sözcük" and (
                            re.search(r"\w$", t[: m.start()]) or re.match(r"\w", t[m.end() :])
                        ):
                            continue
                        adet += 1
                        bayt = len(satir[: m.start()].encode()) + 1
                        cikti.append(f"{no}:{m.start()+1}:{bayt}\n")
                    dolu += adet > once
                yield [kip, aranan, s], 0, f"{dolu}/{adet}\n" if kip == "say" else "".join(cikti)
    yield ["tam", "", "x"], 1, "boş sorgu\n"
    yield ["x", "a", "a"], 1, "bilinmeyen kip\n"


def belge(r):
    def yaz(v):
        return json.dumps(v, ensure_ascii=False, separators=(",", ":"))

    for i in range(15):
        d = {"ad": "İpek", "d": [i, None, False]}
        for ad in ["ad", 'a"b', "d"]:
            v = [r.randrange(10**7), {"x": True}]
            yield ["koy", yaz(d), ad, yaz(v)], 0, yaz({**d, ad: v}) + "\n"
        yield ["sil", yaz(d), "ad"], 0, yaz({"d": d["d"]}) + "\n"
        yield ["al", yaz(d), "d"], 0, yaz(d["d"]) + "\n"
        yield ["öğe", yaz(d["d"]), str(i % 3)], 0, yaz(d["d"][i % 3]) + "\n"
    yield ["koy", "{}", "x", "{"], 1, "geçersiz değer\n"
    yield ["al", "{}", "x"], 1, "alan yok\n"
    yield ["sil", '{"x":1,"x":2}', "x"], 1, "yinelenen alan\n"
    yield ["öğe", "[]", "0"], 1, "öğe yok\n"


def tablo(r):
    for n in [0, 1, 2, 7, 30, 101]:
        f = StringIO()
        w = csv.writer(f)
        w.writerow(["ad", "puan"])
        for i in range(n):
            w.writerow(
                [r.choice(["İzmir", "a,b", '"ç"', "iki\nsatır"]), r.randrange(-(2**31), 2**31)]
            )
        s = f.getvalue()
        d = [int(b) for a, b in list(csv.reader(StringIO(s)))[1:]]
        yield [s], 0, (
            f"{n}\n{sum(d)}\n{min(d)}\n{max(d)}\n{int(statistics.median(d))}\n" if d else "0\nboş\n"
        )
    for son, hata in [
        ("a,3,4", "iki sütun gerekli"),
        ("a,xx", "sayı gerekli"),
        ("a,2147483648", "tam32 sınırı"),
        ('"x,1', "tırnak kapanmadı"),
        (",2", "boş ad"),
    ]:
        yield ["a,b\n" + son], 1, hata + "\n"


def onbellek(r):
    for n in [1, 2, 3, 7, 10]:
        komut = [str(n)]
        d = OrderedDict()
        iyi = kotu = 0
        cikti = []
        for i in range(200):
            k = r.randrange(-8, 9)
            op = r.choice(["al", "koy", "koy", "sil", "liste"])
            if op == "koy":
                v = r.randint(-50, 50)
                d[k] = v
                d.move_to_end(k)
                if len(d) > n:
                    d.popitem(last=False)
                komut.append(f"koy {k} {v}")
            elif op == "liste":
                komut.append(op)
                cikti.append("".join(f"{a} " for a in d) + "\n")
            else:
                komut.append(f"{op} {k}")
                if op == "sil":
                    d.pop(k, None)
                elif k in d:
                    iyi += 1
                    d.move_to_end(k)
                    cikti.append(f"{d[k]}\n")
                else:
                    kotu += 1
                    cikti.append("yok\n")
        yield [str(n), "\n".join(komut[1:])], 0, "".join(cikti) + f"{iyi}/{kotu}\n"
    yield ["2", "al 3x"], 1, "komut hatası\n"
    yield ["0"], 2, ""


def ifadeler(r):
    for _ in range(20):
        args, bek = [], []
        for _ in range(25):
            a, b, c = [r.randrange(1, 100) for _ in range(3)]
            args.extend([f"{a} - {b} * {c}", f"-({a}+{b})/{c}", f"{a}-{b}-{c}"])
            bek.extend([a - b * c, int(-(a + b) / c), a - b - c])
        yield args, 0, "".join(f"{x}\n" for x in bek)
    yield ["1/0", "(1", "2 3", "2147483647+1", "22+x"], 1, (
        "sıfıra bölme\nparantez kapanmadı\nartık girdi\ntaşma\nsayı gerekli\n"
    )


def kelime(r):
    for alt in [1, 2, 4, 8]:
        for n in [0, 1, 2, 70]:
            s = "\n".join(
                r.choice(["  ", "çığ ışık", "a\t🐈\t12", "düşünmek\r", "x y z"]) for _ in range(n)
            )
            satir = sum(bool(t.strip()) for t in s.split("\n"))
            say = sum(len(t) >= alt for t in s.split())
            for kip in [[], ["seri"]]:
                yield [str(alt), s, *kip], 0, f"{satir}\n{say}\n"
    # C90-003. Aynı girdi farklı zamanlamalarda da aynı toplamı vermeli.
    for _ in range(50):
        yield ["1", "bir iki üç\n" * 70], 0, "70\n210\n"
    yield ["0", "a"], 1, "uzunluk aralık dışında\n"


DENEY = {
    "arama": (arama, "yaz_tam(sutun + 1);", "yaz_tam(sutun);"),
    "json": (belge, "tut = değil sil;", "tut = doğru;"),
    "csv": (tablo, "toplam + (x olarak tam64)", "toplam - (x olarak tam64)"),
    "lru": (onbellek, "o.isabet + 1", "o.isabet + 2"),
    "ifade": (ifadeler, "daralt(x * y)", "daralt(x + y)"),
    "kelime": (kelime, "ver n >= alt;", "ver n > alt;"),
}


def dene(ad, uret, eski, yeni):
    yol = Path(f"test/ornekler/{ad}90.kem")
    kod = oku(yol)
    if not 150 <= len(kod.splitlines()) <= 400 or kod.count(eski) != 1:
        raise ValueError(yol)
    sp.run(["build/kemgu", "--check", yol], check=True, timeout=30)
    ornekler = list(uret(random.Random(90)))
    with tempfile.TemporaryDirectory(dir="build") as td:
        for boz in (False, True):
            exe = derle(Path(td), kod.replace(eski, yeni) if boz else kod)
            for i, (args, rc, bek) in enumerate(ornekler):
                p = sp.run([exe, *args], cwd=td, stdout=sp.PIPE, timeout=10)
                if (p.returncode, p.stdout) != (rc, bek.encode()):
                    if boz and p.returncode == rc:
                        print(f"{ad} {len(ornekler)} geçti, bozma {i+1}. girdide kırmızı")
                        break
                    raise ValueError(
                        f"{ad} {i+1} rc={p.returncode} bek={rc}, "
                        f"gelen {p.stdout[:120]!r} beklenen {bek[:120]!r}"
                    )
            else:
                if boz:
                    raise ValueError(f"{ad} sabotajı sessiz")


if __name__ == "__main__":
    for ad, ayar in DENEY.items():
        dene(ad, *ayar)
