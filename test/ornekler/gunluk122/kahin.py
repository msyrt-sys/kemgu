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


def satranç(s):
    taş, ilk, *diğer = s.split(",")
    dolu = {x[1:]: x[0] for x in diğer}
    yönler = list(itertools.product((-1, 0, 1), repeat=2))
    yönler.remove((0, 0))
    if taş == "N":
        yönler = [(x, y) for x in (-2, -1, 1, 2) for y in (-2, -1, 1, 2) if abs(x*y) == 2]
    hedef = []
    for x, y in yönler:
        if (taş == "B" and not x*y) or (taş == "R" and x*y):
            continue
        for k in range(1, 2 if taş in "KN" else 8):
            a, b = ord(ilk[0])+x*k, int(ilk[1])+y*k
            if not 97 <= a <= 104 or not 1 <= b <= 8:
                break
            t = chr(a)+str(b)
            if dolu.get(t) != "+":
                hedef.append(t)
            if t in dolu:
                break
    return satır(sorted(hedef, key=lambda t: t[::-1]))


kaydet("satranc", satranç, "Q,d4,+d5,-f4", "N,a1",
       "B,c1," + ",".join("+"+x+"2" for x in "abcefgh") + "," +
       ",".join("-"+x+str(y) for x in "abcdefgh" for y in (6, 7, 8)),
       "K,e9", "kare hatalı")


def yaşam(s):
    n, a = s.split("|")
    d = a.split("/")
    alan = set(itertools.product(range(len(d)), range(len(d[0]))))
    canlı = {(y, x) for y, x in alan if d[y][x] == "1"}
    for _ in range(int(n)):
        c = collections.Counter((y+j, x+i) for y, x in canlı
                                for i, j in itertools.product(range(-1, 2), repeat=2) if i or j)
        canlı = {p for p in alan if c[p] == 3 or (c[p] == 2 and p in canlı)}
    return "/".join("".join(str(int((y, x) in canlı)) for x in range(len(t)))
                    for y, t in enumerate(d))


kaydet("yasam", yaşam, "1|000/111/000", "2|1",
       "18|" + "/".join(("01001"*6, "00101"*6, "11000"*6)*10), "4|0/11", "satır boyu")


def matris(s):
    from fractions import Fraction
    n, *d = sayılar(s)
    a = [list(map(Fraction, r)) for r in zip(*[iter(d)]*(n+1))]
    # Kesin aritmetik ve geri yerine koyma.
    for i in range(n):
        k = next(j for j in range(i, n) if a[j][i])
        a[i], a[k] = a[k], a[i]
        for j in range(i+1, n):
            q = a[j][i]/a[i][i]
            a[j] = [x-q*y for x, y in zip(a[j], a[i])]
    x = [0]*n
    for i in reversed(range(n)):
        x[i] = (a[i][-1]-sum(p*q for p, q in zip(a[i], x)))/a[i][i]
    return liste(round(1000*t) for t in x)


kaydet("matris", matris, "2,1,1,5,2,-1,1", "2,0,3,1,1,0,-4",
       "20," + liste(30 if i == j else 1 if j < 20 else i*7
                     for i in range(20) for j in range(21)), "2,1,1,3,2,2,6", "tekil matris")

kaydet("buyuk", lambda s: math.prod(map(int, s.split("*"))), "-754312345678901*913123456789",
       "-000*57", "9876543210"*70+"*"+"9"*690, "2*x", "rakam bekleniyor")


def kesir(s):
    from fractions import Fraction
    return sum(itertools.starmap(Fraction, kayıtlar(s, 2)))


kaydet("kesir", kesir, "2,3,1,6", "1,-7,1,7", "1,3,-3,7,5,9,"*120+"1,5", "2,0", "payda sıfır")


def huffman(s):
    import heapq
    f = collections.Counter(s.encode())
    h = [(n, b, [b]) for b, n in f.items()]
    heapq.heapify(h)
    boy = collections.Counter()
    for i in range(len(h)-1):
        n, _, sol = heapq.heappop(h)
        m, _, sağ = heapq.heappop(h)
        boy.update(sol+sağ)
        heapq.heappush(h, (n+m, 256+i, sol+sağ))
    if len(f) == 1:
        boy.update(f.keys())
    return satır([*(f"{x}:{boy[x]}" for x in sorted(f)), sum(f[x]*boy[x] for x in f)])


kaydet("huffman", huffman, "abrakadabra", "aaaa", "çığ Şile abcdefg"*200, "", "simge yok")


def lz(s):
    çıktı = []
    i = 0
    while i < len(s):
        for n in range(min(32, len(s)-i), 2, -1):
            j = s.rfind(s[i:i+n], max(0, i-64), i+n-1)
            if j >= 0:
                çıktı.append(f"{i-j}:{n}")
                i += n
                break
        else:
            çıktı.append(f"0:{ord(s[i])}")
            i += 1
    return satır(çıktı)


kaydet("lz", lz, "abcabc!", "a"*40, "xxyabcdefg "*450, "ç", "ASCII gerekiyor")


def turnike(s):
    # Satırlar kilitli, açık, arızalı. Her hücre yeni durum ve artan sayaç.
    tablo = [[(1, None), (0, 1), (2, 3), (0, None)],
             [(1, 2), (0, 0), (2, 3), (1, None)],
             [(2, 2), (2, 1), (2, None), (0, None)]]
    d, k = [0]*4, 0
    for c in s:
        if k == 1 and c == "A":
            d[2] += 1
        k, alan = tablo[k]["PGAT".index(c)]
        if alan is not None:
            d[alan] += 1
    return satır([["kilitli", "açık", "arızalı"][k], *d])


kaydet("turnike", turnike, "PGGAPPGT", "PAAG", "PAPTGPPG"*500+"P", "PX", "tanımsız olay @1")


def kuyruk(s):
    zaman = [0, 0]
    işler = [[], []]
    fark = []
    for t, x in kayıtlar(s, 2):
        baş, k = min((max(t, n), i) for i, n in enumerate(zaman))
        zaman[k] = baş+x
        işler[k].append(x)
        fark.append(baş-t)
    son = max(zaman)
    return satır([son, sum(fark), max(fark), *(x for d in işler for x in (len(d), son-sum(d)))])


kaydet("kuyruk", kuyruk, "0,5,0,4,1,6,8,1", "0,4,0,2,10,1",
       ",".join(f"{i//4},{i%17+1}" for i in range(600)), "3,1,2,1", "geliş sırası")


def sanal(s):
    import operator
    d = []
    komutlar = iter(s.split())
    for op in komutlar:
        if op == "it":
            d.append(int(next(komutlar)))
        elif op == "kopya":
            d.append(d[-1])
        else:
            sağ = d.pop()
            d.append({"ekle": operator.add, "çıkar": operator.sub, "çarp": operator.mul}[op](d.pop(), sağ))
    return d.pop()


kaydet("sanal", sanal, "it 7 kopya çarp it 3 çıkar", "it -1000000", "it 0"+" it 7 ekle"*350,
       "it 3 ekle", "iki sayı gerekli")


if __name__ == "__main__":
    for ad, veri in örnekler.items():
        yol = KÖK / ad / "ornek.json"
        if sys.argv[1:] == ["--yaz"]:
            yol.write_text(json.dumps(veri, ensure_ascii=False, indent=2)+"\n", encoding="utf-8")
        elif json.loads(yol.read_text(encoding="utf-8")) != veri:
            sys.exit(f"{ad} kayıtlı örnekler bağımsız hesapla uyuşmuyor")
    print(f"Python karşılığı doğrulanan program sayısı {len(örnekler)}")
