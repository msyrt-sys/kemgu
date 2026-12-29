from ortak import basla
import re


def kare(i):
    return "abcdefgh"[i % 8] + str(8-i//8)


def vurulan(d, a):
    t = d[a].lower()
    x, y = a % 8, a//8
    adim = range(-1, 2)
    if t == "p":
        yon = -1 if d[a].isupper() else 1
        for v in (x-1, x+1):
            if 0 <= v < 8:
                yield (y+yon)*8 + v
        return
    if t == "n":
        for b in range(64):
            if abs((b % 8-x)*(b//8-y)) == 2:
                yield b
        return
    for dx in adim:
        for dy in adim:
            if not (dx or dy) or (dx*dy and t == "r") or (not dx*dy and t == "b"):
                continue
            u, v = x+dx, y+dy
            while 0 <= u < 8 and 0 <= v < 8:
                b = v*8+u
                yield b
                if b in d or t == "k":
                    break
                u, v = u+dx, v+dy


def tehdit(d, beyaz):
    return {b for a, t in d.items() if t.isupper() != beyaz for b in vurulan(d, a)}


def sah(d, beyaz):
    return next(a for a, t in d.items() if t == ("K" if beyaz else "k"))


def isle(s):
    g = s.strip().split(" ")
    if len(g) != 4:
        raise ValueError("FEN")
    fen, renk, hak, ep = g
    d = {}
    sat = fen.split("/")
    if len(sat) != 8:
        raise ValueError("tahta")
    for y, t in enumerate(sat):
        acik = re.sub("[1-8]", lambda m: " "*int(m[0]), t)
        if not re.fullmatch("[ pnbrqkPNBRQK]{8}", acik) or (y in (0, 7) and "p" in acik.lower()):
            raise ValueError("tahta")
        d.update({y*8+x: tas for x, tas in enumerate(acik) if tas != " "})
    if fen.count("k") != 1 or fen.count("K") != 1:
        raise ValueError("tahta")
    if renk not in ("b", "w"):
        raise ValueError("renk")
    if hak != "-" and (not re.fullmatch("[KQkq]+", hak) or len(set(hak)) != len(hak)):
        raise ValueError("rok")
    beyaz = renk == "w"
    if ep != "-" and (not re.fullmatch("[a-h]"+("6" if beyaz else "3"), ep)
                      or ep in map(kare, d)):
        raise ValueError("geçiş")
    if sah(d, not beyaz) in tehdit(d, not beyaz):
        raise ValueError("sıra")
    risk = tehdit(d, beyaz)
    sira = []
    yon = -8 if beyaz else 8
    fiyat = dict(zip("pnbrq", (1, 3, 3, 5, 9)))
    for a in sorted(d):
        tas = d[a]
        if tas.isupper() != beyaz:
            continue
        hedef = set(vurulan(d, a))
        if tas.lower() == "p":
            hedef = {b for b in hedef if b in d or
                     (kare(b) == ep and d.get(b-yon) == tas.swapcase())}
            if a+yon not in d:
                hedef.add(a+yon)
                if a//8 == (6 if beyaz else 1) and a+2*yon not in d:
                    hedef.add(a+2*yon)
        if tas.lower() == "k" and a == (60 if beyaz else 4) and a not in risk:
            for isaret, u, k in [("K", 1, a+3), ("Q", -1, a-4)]:
                if ((isaret if beyaz else isaret.lower()) in hak and a+u not in risk
                        and all(i not in d for i in range(a+u, k, u))
                        and d.get(k) == ("R" if beyaz else "r")):
                    hedef.add(a+2*u)
        for b in sorted(hedef):
            if b in d and d[b].isupper() == beyaz:
                continue
            t = d.copy()
            kazanc = fiyat.get(d.get(b, "").lower(), 0)
            t[b] = t.pop(a)
            if tas.lower() == "p" and kare(b) == ep and a % 8 != b % 8:
                del t[b-yon]
                kazanc = 1
            if tas.lower() == "k" and abs(b-a) == 2:
                t[(a+b)//2] = t.pop(a+3 if b > a else a-4)
            if sah(t, beyaz) in tehdit(t, beyaz):
                continue
            terfi = tas.lower() == "p" and b//8 in (0, 7)
            for ek in ("qrbn" if terfi else [""]):
                sira.append((kazanc + fiyat.get(ek, 1)-1, kare(a)+kare(b)+ek))
    cek = sah(d, beyaz) in risk
    if not sira:
        return "mat" if cek else "pat"
    secim = max(sira, key=lambda p: p[0])[1]
    return f"{'şah' if cek else 'oyun'} {len(sira)} {secim}\n" + " ".join(h for _, h in sira)


yuk = "r3k2r/p1ppqpb1/bn2pnp1/3PN3/1p2P3/2N2Q1p/PPPBBPPP/R3K2R w KQkq -"
vakalar = [
    ("7k/6Q1/6K1/8/8/8/8/8 b - -", "mat"),
    ("7k/5Q2/6K1/8/8/8/8/8 b - -", "pat"),
    ("8/8/8/8/8/8/8/8 b - -", "HATA tahta"), ("", "HATA FEN"),
    ("7k/8/8/8/8/8/8/K7 w - -", "oyun 3 a1a2\na1a2 a1b2 a1b1"),
    ("7k/8/8/8/8/8/8/K7 w - x", "HATA geçiş"),
    ("rnbqkbnr/pppppppp/8/8/8/8/PPPPPPPP/RNBQKBNR w KQkq -", None),
    ("r3k2r/8/8/8/8/8/8/R3K2R b KQkq -", None),
    ("k7/8/8/3pP3/8/8/8/7K w - d6", None),
    ("k7/8/8/r4pPK/8/8/8/8 w - f6", None),
    ("7k/P7/8/8/8/8/8/K7 w - -", None),
    ("k7/8/8/8/8/8/4r3/4K3 w - -", None), (yuk, None)
]

# Altın örnekleri denetle: python3 -B tests/orta145/kapi.py satranc
if __name__ == "__main__":
    basla(isle)
