"""Kapıdan bağımsız ek havuz. Sabit tohumla her uygulama için 32 girdi."""
from pathlib import Path
from random import Random
from tempfile import TemporaryDirectory
import importlib
import sys

from kapi import KOK, MODULLER, derle, kos


def uret(ad):
    r = Random(145)
    for i in range(32):
        x, y = r.randint(1, 90), r.randint(1, 90)
        if ad == "tablo":
            yield f'{x},=A1*B2,A\n{y},=A1+A2,={r.choice(["SUM","AVG","MIN","MAX"])}(A1:B2)'
        elif ad == "markdown":
            ac = r.choice(["## ", "> ", "- [x] ", "1. ", ""])
            metin = r.choice(["İzmir", "&", "<em>", "a+b", "🐈"])
            yield f"{ac}*{metin}* [sayfa](/k?x={x}&y={y})\n\n```\n{metin}\n```"
        elif ad == "satranc":
            tahta = ["8"]*8
            tahta[0], tahta[7] = "7k", "K7"
            k = r.randrange(8)
            tas = r.choice("rnbqp")
            tahta[r.randrange(2, 6)] = (str(k) if k else "") + tas + (str(7-k) if k < 7 else "")
            yield "/".join(tahta) + " w - -"
        elif ad == "defter":
            if i % 4 == 0:
                yield f"ekle 2026-01-{i//4+1:02} Market Kasa {x}.{y:02} alışveriş"
            else:
                yield ["", "mizan", "hesap Kasa", f"ters {i//4+1}"][i % 4]
        elif ad == "yorum":
            yield f": iki 2 * ; {x} !a {y} tekrar $a 1 + !a son $a @iki {x} %"
        elif ad == "rota":
            sat = ["".join(r.choices("...#123456<>^v", k=11)) for _ in range(8)]
            sat[0], sat[-1] = "S"+sat[0][1:], sat[-1][:-1]+"H"
            yield "\n".join(sat)
        elif ad == "duzen":
            t = "".join(r.choices("şüğa😀", k=100))
            yield f"{t}\nkes\t{x}\t3\nyapıştır\t{y}\ngeri\nileri\nara\tü\ndeğiştir\t😀\t!"
        elif ad == "ders":
            yield "4 15 20 25\n" + "\n".join(
                f"D{j} O{r.randrange(5)} G{r.randrange(4)} {r.randint(8, 22)} {r.randint(1, 15):04b}"
                for j in range(4+i % 6))


def sinama(ad, tmp):
    ikili, _ = derle(ad, tmp, False)
    py = Path(importlib.import_module(ad).__file__)
    a, b = tmp/"kem", tmp/"py"
    a.mkdir()
    b.mkdir()
    for i, girdi in enumerate(uret(ad)):
        kem = kos([ikili, girdi], a)[0]
        diger = kos([sys.executable, "-B", "-X", "utf8", py, girdi], b)[0]
        if kem != diger:
            raise SystemExit(f"EK145 {ad} #{i} {girdi!r}\n{kem!r}\n{diger!r}")
        if ad == "defter" and (a/"defter.txt").read_bytes() != (b/"defter.txt").read_bytes():
            raise SystemExit(f"EK145 defter #{i} dosyalar farklı")
    print(f"EK145 OK {ad} {i+1}", flush=True)


if __name__ == "__main__":
    for ad in MODULLER:
        with TemporaryDirectory(prefix="ek145-", dir=KOK / "build") as dizin:
            sinama(ad, Path(dizin))
