"""Örneklerden bağımsız Python hesapları. Beklentileri yenilemek için --yaz."""
import calendar
import collections
import csv
import datetime
import io
import itertools
import json
import math
from pathlib import Path
import re
import sys
import textwrap

KÖK = Path(__file__).resolve().parent
örnekler = {}


def kaydet(ad, hesap, olağan, uç, büyük, bozuk, neden):
    örnekler[ad] = {
        tip: [s, 0, str(hesap(s)) + "\n"]
        for tip, s in zip(("olağan", "uç", "büyük"), (olağan, uç, büyük))
    }
    örnekler[ad]["bozuk"] = [bozuk, 2, "Hata: " + neden + "\n"]


def sayılar(s):
    return list(map(int, s.split(",")))


def kayıtlar(s, n):
    return zip(*[iter(sayılar(s))] * n, strict=True)


def liste(d):
    return ",".join(map(str, d))


def satır(d):
    return " ".join(map(str, d))


# Yalnız aşağıdaki sabit aritmetik ifadelerini Python sözdizimiyle değerlendir.
def hesap(s):
    import ast
    import operator
    işlem = {ast.Add: operator.add, ast.Sub: operator.sub, ast.Mult: operator.mul,
             ast.Div: lambda a, b: math.trunc(a / b)}

    def çöz(x):
        if isinstance(x, ast.Constant):
            return x.value
        return işlem[type(x.op)](çöz(x.left), çöz(x.right))

    return çöz(ast.parse(s, mode="eval").body)


kaydet("hesap", hesap, "2+3*(8-4)", "(2-9)/3", "1+2*3" + "-2+4*5"*60,
       "7/(5-5)", "sıfıra bölme @1")


def ini(s):
    bölüm = ""
    f = io.StringIO()
    yaz = csv.writer(f, quoting=csv.QUOTE_ALL, lineterminator="\n")
    for t in map(str.strip, s.split("|")):
        if t.startswith("["):
            bölüm = t[1:-1].strip()
        elif t and not t.startswith(("#", ";")):
            ad, x = map(str.strip, t.split("=", 1))
            yaz.writerow([bölüm, ad, json.loads(x) if x.startswith('"') else x])
    return f.getvalue()[:-1]


kaydet("ini", ini, '[iş]|ad=Ali|kent="Van, TR"', 'x=a=b|;yorum|y=a"b',
       "|".join(f"[s{i}]|k={i}|m=çay" for i in range(90)), "[bozuk", "bölüm kapanmadı")


def sar(s):
    n, metin = s.split("|")
    def paragraf(t):
        t = " ".join(t.split())
        önek = re.match(r">*", t)[0]
        if önek:
            önek += " "
        return textwrap.fill(t.removeprefix(önek), width=int(n), initial_indent=önek,
                             subsequent_indent=önek, break_long_words=False, break_on_hyphens=False)
    return "\n\n".join(map(paragraf, metin.split("\n\n")))


kaydet("sar", sar, "9|İzmir çok güzel bugün", "7|> Bir söz\n\nçığ düşer",
       "40|" + "yağmur küçük bir damla "*120, "0|a", "genişlik 1..500")


def sayaç(s):
    d = re.findall(r"[a-zA-Z0-9çğıöşüİ]+(?:[-'][a-zA-Z0-9çğıöşüİ]+)*", s)
    if not d:
        return "0 0"
    c = collections.Counter(d)
    return satır([len(d), len(c), max(d, key=len), *c.most_common(1)[0]])


kaydet("sayac", sayaç, "çay süt çay, Van'da!", "...", "bir iki üç dört "*250,
       "a"*257, "sözcük çok uzun")


def takvim(s):
    return "\n".join(satır([t.timetuple().tm_yday, *t.isocalendar()])
                     for t in itertools.starmap(datetime.date, kayıtlar(s, 3)))


kaydet("takvim", takvim, "2024,2,29,2021,1,1", "1,1,1,9999,12,31",
       ",".join(f"{y},12,31" for y in range(1890, 2110)), "1900,2,29", "geçersiz tarih")


def defter(s):
    n, *hareketler = sayılar(s)
    kabul = []
    kalan = [n]
    for x in hareketler:
        if kalan[-1]+x >= 0:
            kabul.append(x)
            kalan.append(kalan[-1]+x)
    para = [kalan[-1], min(kalan), max(kalan),
            sum(max(x, 0) for x in kabul), sum(max(-x, 0) for x in kabul)]
    return satır([*(f"{x//100}.{x%100:02}" for x in para), len(hareketler)-len(kabul)])


kaydet("defter", defter, "9000000000,-300,10,-9999999999", "0,-1,1,-1",
       "500" + ",10000000000,-500,99"*150, "-1", "açılış negatif")


def stok(s):
    depo = collections.defaultdict(lambda: (0, 0))
    kazanç = 0
    for k, n, f in kayıtlar(s, 3):
        adet, bedel = depo[k]
        fark = n*f if n > 0 else -((-n)*bedel//adet)
        if n < 0:
            kazanç += fark-n*f
        depo[k] = adet+n, bedel+fark
    return satır([kazanç, *(f"{k}:{a}:{b}" for k, (a, b) in sorted(depo.items()) if a)])


kaydet("stok", stok, "3,10,4,2,5,2,3,-4,7", "1,2,7,1,1,9,1,-1,8",
       ",".join(f"{k},7,300,{k},-5,400" for k in range(100, 0, -1)), "1,-1,1", "stok yetersiz")


def plan(s):
    işler = sorted(enumerate(kayıtlar(s, 2), 1), key=lambda p: p[1][0])
    bitiş = list(itertools.accumulate(x[1] for _, x in işler))
    return satır([*(f"{i}@{t}" for (i, _), t in zip(işler, bitiş)), sum(bitiş[:-1])])


kaydet("plan", plan, "2,4,1,2,1,3", "0,1",
       ",".join(f"{i%17},9999" for i in range(800)), "1,0", "süre sıfır")


def rota(s):
    (n, a, b), *yollar = kayıtlar(s, 3)
    # Bellman-Ford, girişteki sıra veya öncelik kuyruğundan bağımsız.
    d = [math.inf]*n
    d[a] = 0
    for _ in range(n-1):
        for i, j, x in yollar:
            d[j] = min(d[j], d[i]+x)
    return "yol yok" if math.isinf(d[b]) else d[b]


kaydet("rota", rota, "4,0,3,0,1,5,1,3,7,0,3,15", "2,0,1",
       "150,0,149" + "".join(f",{i},{i+1},7,{i},149,2000" for i in reversed(range(149))),
       "2,0,2", "düğüm aralık dışı")


def sudoku(s):
    n = math.isqrt(len(s))
    k = math.isqrt(n)
    def grup(i):
        y, x = divmod(i, n)
        return {("y", y), ("x", x), ("k", y//k, x//k)}
    def çöz(t):
        if "0" not in t:
            return t
        i = t.index("0")
        dolu = {c for j, c in enumerate(t) if grup(i) & grup(j)}
        for c in "123456789"[:n]:
            if c not in dolu:
                son = çöz(t[:i]+c+t[i+1:])
                if son:
                    return son
    return çöz(s)


kaydet("sudoku", sudoku, "1004041001404001", "1234341221434321",
       "530070000600195000098000060800060003400803001700020006060000280000419005000080079",
       "1100000000000000", "çakışma")


if __name__ == "__main__":
    for ad, veri in örnekler.items():
        yol = KÖK / ad / "ornek.json"
        if sys.argv[1:] == ["--yaz"]:
            yol.write_text(json.dumps(veri, ensure_ascii=False, indent=2)+"\n", encoding="utf-8")
        elif json.loads(yol.read_text(encoding="utf-8")) != veri:
            sys.exit(f"{ad} kayıtlı örnekler bağımsız hesapla uyuşmuyor")
    print(f"Python karşılığı doğrulanan program sayısı {len(örnekler)}")
