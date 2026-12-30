"""KEMGU kodunu çağırmadan aynı problemleri çöz."""
import csv
import io
import json
import re


def ara(s):
    desen, veri = s.split("\n", 1)
    if not desen:
        raise ValueError
    return "\n".join(f"{i}:{t}" for i, t in enumerate(veri.split("\n"), 1) if desen in t)


def bicim(s):
    return json.dumps(json.loads(s), ensure_ascii=False, indent=2)


def tablo(s):
    baslik, *veri = csv.reader(io.StringIO(s, newline=""), strict=True)
    if any(len(t) != len(baslik) or not re.fullmatch("-?[0-9]+", t[-1]) for t in veri):
        raise ValueError
    d = [int(t[-1]) for t in veri]
    if max(map(abs, d)) > 10**9:
        raise ValueError
    return f"{len(d)},{sum(d)},{min(d)},{max(d)}"


def sun(s):
    ilk = s.split("\r\n")[0].split()
    if len(ilk) != 3:
        durum, veri = "400 Bad Request", "istek"
    elif ilk[0] != "GET":
        durum, veri = "405 Method Not Allowed", "GET"
    elif ilk[1] in ("/", "/durum"):
        durum, veri = "200 OK", "hazır" if ilk[1] == "/durum" else "Merhaba Dünya"
    else:
        durum, veri = "404 Not Found", "yok"
    return (f"HTTP/1.0 {durum}\r\nContent-Type: text/plain; charset=utf-8\r\n"
            f"Content-Length: {len(veri.encode())}\r\nConnection: close\r\n\r\n{veri}")


def depo(s):
    d, cevap = {}, []
    for satir in s.splitlines():
        match satir.split(" "):
            case ["al", k]:
                cevap.append(d.get(k, "-"))
            case ["koy", k, v] if k and v and v != "-":
                d[k] = v
            case ["sil", k]:
                d.pop(k, None)
            case _:
                raise ValueError
    return "\n".join(cevap)


def sik(s):
    from itertools import groupby
    return "".join(f"{len(list(g))}:{x}" for x, g in groupby(s))


def ifade(s):
    import ast
    import operator

    def coz(a):
        if isinstance(a, ast.Constant) and type(a.value) is int:
            x = a.value
        elif isinstance(a, ast.UnaryOp):
            x = {ast.USub: operator.neg, ast.UAdd: operator.pos}[type(a.op)](coz(a.operand))
        elif isinstance(a, ast.BinOp):
            sol, sag = coz(a.left), coz(a.right)
            if isinstance(a.op, ast.Div):
                x = abs(sol) // abs(sag) * (-1 if sol * sag < 0 else 1)
            else:
                x = {ast.Add: operator.add, ast.Sub: operator.sub,
                     ast.Mult: operator.mul}[type(a.op)](sol, sag)
        else:
            raise ValueError
        if abs(x) > 10**9:
            raise ValueError
        return x

    return str(coz(ast.parse(s.strip(), mode="eval").body))


def donustur(s):
    from fractions import Fraction
    x, a, b = s.split()
    x = int(x)
    if a == "C" and b == "F":
        y = Fraction(9 * x, 5) + 32
    elif a == "F" and b == "C":
        y = Fraction(5 * (x - 32), 9)
    elif a == b and a in ("C", "F"):
        y = x
    else:
        d = {"mm": 1, "cm": 10, "m": 1000, "km": 1000000} if a in (
            "mm", "cm", "m", "km") else {"s": 1, "dk": 60, "sa": 3600}
        y = Fraction(x * d[a], d[b])
    return f"{y} {b}"


def isin(s):
    import math
    n = int(s)
    sonuc = ["P2", f"{n} {n}", "255"]
    for j in range(n):
        satir = []
        for i in range(n):
            x, y = (int((k + 0.5) * 256 / n) - 128 for k in (i, j))
            kesim = [(float("inf"), 10)]
            for a, b, z, r in [(-36, 0, 160, 80), (48, 16, 95, 52)]:
                # z ışın parametresi için ikinci dereceden denklemin küçük kökü.
                c = (a-x)**2 + (b-y)**2 + z*z - r*r
                delta = (2*z)**2 - 4*c
                if delta >= 0:
                    t = math.ceil((2*z - math.sqrt(delta)) / 2)
                    kesim.append((t, 35 + 220*(z-t)//r))
            satir.append(str(min(kesim)[1]))
        sonuc.extend(" ".join(satir[i:i+16]) for i in range(0, n, 16))
    return "\n".join(sonuc)


def hamle(s):
    import itertools
    desen, sira, rok, ep = s.split()[:4]
    beyaz = sira == "w"
    d = {}
    for y, satir in enumerate(desen.split("/")):
        x = 0
        for h in satir:
            if h.isdigit():
                x += int(h)
            else:
                d[x, y] = h
                x += 1

    def ad(p):
        return "abcdefgh"[p[0]] + str(8-p[1])

    def vuruslar(tahta, p):
        x, y = p
        h = tahta[p].lower()
        if h == "p":
            for dx in (-1, 1):
                yield x+dx, y+(-1 if tahta[p].isupper() else 1)
            return
        if h == "n":
            for a, b in itertools.product([-2, -1, 1, 2], repeat=2):
                if abs(a) != abs(b):
                    yield x+a, y+b
            return
        for a, b in itertools.product([-1, 0, 1], repeat=2):
            if not (a or b) or h == "r" and a*b or h == "b" and not a*b:
                continue
            u, v = x+a, y+b
            while 0 <= u < 8 and 0 <= v < 8:
                yield u, v
                if h == "k" or (u, v) in tahta:
                    break
                u, v = u+a, v+b

    def tehlike(tahta, p):
        return any(p in vuruslar(tahta, k) for k, h in tahta.items()
                   if h.isupper() != beyaz)

    def adaylar(p, h):
        x, y = p
        for q in vuruslar(d, p):
            if not all(0 <= k < 8 for k in q):
                continue
            if q in d:
                if d[q].isupper() != beyaz and d[q].lower() != "k":
                    yield q, None
            elif h != "p":
                yield q, None
            elif ad(q) == ep and d.get((q[0], y)) == ("p" if beyaz else "P"):
                yield q, (q[0], y)
        dy = -1 if beyaz else 1
        if h == "p" and (x, y+dy) not in d:
            yield (x, y+dy), None
            if y == (6 if beyaz else 1) and (x, y+2*dy) not in d:
                yield (x, y+2*dy), None
        if h == "k" and p == (4, 7 if beyaz else 0) and not tehlike(d, p):
            for hak, kenar, yon in [("K", 7, 1), ("Q", 0, -1)]:
                if ((hak if beyaz else hak.lower()) in rok
                        and d.get((kenar, y)) == ("R" if beyaz else "r")
                        and not any((i, y) in d for i in range(4+yon, kenar, yon))
                        and not tehlike(d, (4+yon, y))):
                    yield (4+2*yon, y), (kenar, y)

    sonuc = []
    for p, h in d.items():
        if h.isupper() != beyaz:
            continue
        for q, sil in sorted(adaylar(p, h.lower()), key=lambda z: z[0][::-1]):
            tahta = d.copy()
            tahta[q] = tahta.pop(p)
            if sil:
                tas = tahta.pop(sil)
                if tas.lower() == "r":
                    tahta[(p[0]+q[0])//2, p[1]] = tas
            kral = next(a for a, t in tahta.items() if t == ("K" if beyaz else "k"))
            if not tehlike(tahta, kral):
                for ek in ("qrbn" if h.lower() == "p" and q[1] in (0, 7) else [""]):
                    sonuc.append(ad(p)+ad(q)+ek)
    return " ".join(sonuc)


ARACLAR = {"hamle": hamle, "isin": isin, "birim": donustur, "ifade": ifade, "sik": sik, "depo": depo, "sun": sun, "ara": ara, "json": bicim, "csv": tablo}
