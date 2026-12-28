"""B — Geçerli derleme birimleri. Modül kurma süresi ölçümün dışındadır."""
import math
import subprocess
from statistics import mean, median

from ortak import KEM, dizin, kaydet, olc
from sekiller import bol


def govde(s):
    return "işlev f() {" + s + "}"


DERIN = {
    "yay": lambda n: govde("değişken a = " + "(" * n + "1" + ")" * n + ";"),
    "blok": lambda n: govde("{" * n + "ver;" + "}" * n),
    "tip": lambda n: "işlev f(a:" + "işlev(" * n + "tam32" + ")->tam32" * n + "){}",
    "generic": lambda n: "işlev f(a:" + "Dizi<" * n + "tam32" + ">" * n + "){}",
    "zincir": lambda n: govde("eğer yanlış {} değilse " * n + "{}"),
    "ifade": lambda n: govde("değişken a = " + "1+" * n + "0;"),
    "dizi": lambda n: govde("değişken a = " + "[" * n + "1" + "]" * n + ";"),
    "yorum": lambda n: "/*" * n + "a" + "*/" * n + govde(""),
}
BUYUK = {
    "ad": (1048576, lambda n: "işlev " + "a"*n + "(){}"),
    "satir": (1048576, lambda n: "//" + "a"*(n-2) + "\n" + govde("")),
    "yerel": (100000, lambda n: govde("".join(f"değişken x{i} = {i};\n" for i in range(n)))),
    "alan": (100000, lambda n: "yapı A {" + "".join(f"x{i}:tam32;\n" for i in range(n)) + "}"),
    "islev": (50000, lambda n: "".join(f"işlev f{i}(){{}}\n" for i in range(n))),
    "cesit": (20000, lambda n: "".join(f"çeşit R{r} {{" + ",\n".join(f"A{i}" for i in range(b)) + "}\n" for r, b in bol(n))),
    "modul": (10000, lambda n: "".join(f"kullan m{i};\n" for i in range(n)) + govde("")),
}


def us(noktalar, alan):
    # log(y) = a + b log(n), tüm noktalarda en küçük kareler.
    x = [math.log(p["n"]) for p in noktalar]
    y = [math.log(p[alan]) for p in noktalar]
    mx, my = mean(x), mean(y)
    return sum((a-mx)*(b-my) for a, b in zip(x, y)) / sum((a-mx)**2 for a in x)


def seri(d, ad, boylar, uret):
    yol = d / "ana.kem"
    noktalar = []
    for n in boylar:
        if ad == "modul":
            for i in range(n):
                (d / f"m{i}.kem").write_text(f"genel işlev d{i}() {{}}\n", encoding="utf-8")
        yol.write_text(uret(n), encoding="utf-8")
        a = olc(yol, d, 300)
        olcumler = [a]
        if a["us"] < 250000:
            olcumler.extend(olc(yol, d, 300) for _ in range(2))
        if any(r["rc"] for r in olcumler):
            raise ValueError((ad, n, a["ilk"]))
        if ad == "modul":
            liste = subprocess.check_output([KEM, "--bagimliliklar", yol], timeout=300)
            if len(set(liste.splitlines())) != n:
                raise ValueError("Modül sayısı")
        nokta = dict(ad=ad, n=n, ham=olcumler,
                     **{k: median(r[k] for r in olcumler) for k in ("us", "kib")})
        kaydet(d / "boyut.jsonl", nokta)
        noktalar.append(nokta)
        print(ad, n, nokta["us"], nokta["kib"], flush=True)
    print("Üs", ad, *(round(us(noktalar, k), 3) for k in ("us", "kib")), flush=True)


if __name__ == "__main__":
    d = dizin("b")
    for ad, uret in DERIN.items():
        seri(d, ad, [20, 40, 60, 80, 100, 120], uret)   # iç içelik sınırı 128
    for ad, (son, uret) in BUYUK.items():
        seri(d, ad, [son // i for i in (32, 16, 8, 4, 2, 1)], uret)


def kisa(k):
    # Gürültüye karşı süreyi duvar saati yerine tek çocuğun CPU süresinden al.
    import resource
    import tempfile
    from pathlib import Path

    def cpu():
        r = resource.getrusage(resource.RUSAGE_CHILDREN)
        return r.ru_stime + r.ru_utime

    with tempfile.TemporaryDirectory(dir="build") as tmp:
        d = Path(tmp)
        yol = d / "b.kem"
        for ad, taban in [("ad", 32768), ("yerel", 2000), ("alan", 2000),
                          ("tip", 20), ("generic", 20), ("dizi", 20)]:
            derin = ad in DERIN
            uret = DERIN[ad] if derin else BUYUK[ad][1]
            noktalar = []
            for n in (range(3*taban, 7*taban, taban) if derin else range(taban, 5*taban, taban)):
                yol.write_text(uret(n), encoding="utf-8")
                seri_cpu, rss = [], []
                for _ in range(3):
                    bas = cpu()
                    r = olc(yol, d)
                    seri_cpu.append(cpu() - bas)
                    if r["rc"]:
                        raise ValueError((ad, r["ilk"]))
                    rss.append(r["kib"])
                noktalar.append(dict(n=n, y=median(rss if derin else seri_cpu)))
            b = us(noktalar, "y")
            print(f"B · {ad} üs {b:.2f}", flush=True)
            k.dene("buyume-" + ad, ("bellek" if derin else "süre") if b > 1.25 else None)
