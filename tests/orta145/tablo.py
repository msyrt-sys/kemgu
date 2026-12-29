from ortak import basla
import csv
import io
import re
import sys

sys.setrecursionlimit(10000)


def sinir(n):
    if abs(n) > 999999999:
        raise ValueError("taşma")
    return n


def bol(x, y):
    if not y:
        raise ValueError("sıfır")
    return (-1 if x*y < 0 else 1) * (abs(x)//abs(y))


def isle(s):
    try:
        tablo = list(csv.reader(io.StringIO(s, newline=""), strict=True))
    except csv.Error:
        raise ValueError("tırnak")
    if not tablo:
        return ""
    tablo = [sat or [""] for sat in tablo]
    en = len(tablo[0])
    if max(map(len, tablo)) > 26 or sum(map(len, tablo)) > 512:
        raise ValueError("boy")
    if any(len(sat) != en for sat in tablo):
        raise ValueError("sütun")
    ham = {chr(65+x)+str(y): a for y, sat in enumerate(tablo, 1) for x, a in enumerate(sat)}
    hazir = {}
    etkin = set()

    def hesap(ad):
        if ad in hazir:
            return hazir[ad]
        if ad in etkin:
            raise ValueError("döngü " + ad)
        if ad not in ham:
            raise ValueError("adres")
        etkin.add(ad)
        t = ham[ad].strip()
        if not t.startswith("="):
            if t and (not re.fullmatch(r"[+-]?[0-9]+", t) or abs(int(t)) > 999999999):
                raise ValueError("metin " + ad)
            n = int(t or 0)
        else:
            simge = re.findall(r"[A-Z][0-9]+|[a-zA-Z]+|[0-9]+|\S", t[1:])[::-1]

            def al():
                return simge.pop() if simge else ""

            def ifade(esik=0, derin=0):
                if derin > 64:
                    raise ValueError("derinlik")
                a = al()
                if a in ("+", "-"):
                    x = (1 if a == "+" else -1)*ifade(3, derin+1)
                elif a == "(":
                    x = ifade(0, derin+1)
                    if al() != ")":
                        raise ValueError("parantez")
                elif re.fullmatch("[0-9]+", a):
                    x = int(a)
                    if x > 999999999:
                        raise ValueError("sayı")
                elif re.fullmatch("[A-Z][0-9]+", a):
                    x = hesap(a[0]+str(int(a[1:])))
                elif a.isalpha() and len(a) > 1:
                    if al() != "(":
                        raise ValueError("işlev")
                    ilk, ayir, son, kapa = al(), al(), al(), al()
                    if (ilk not in ham or son not in ham or ayir != ":" or kapa != ")"
                            or ilk[0] > son[0] or int(ilk[1:]) > int(son[1:])):
                        raise ValueError("aralık")
                    d = [hesap(k) for k in ham if ilk[0] <= k[0] <= son[0]
                         and int(ilk[1:]) <= int(k[1:]) <= int(son[1:])]
                    if a not in ("SUM", "AVG", "MIN", "MAX"):
                        raise ValueError("işlev")
                    x = sinir({"SUM": sum(d), "AVG": bol(sum(d), len(d)),
                               "MIN": min(d), "MAX": max(d)}[a])
                else:
                    raise ValueError("ifade")
                oncelik = {"+": 1, "-": 1, "*": 2, "/": 2}
                while simge and oncelik.get(simge[-1], 0) > esik:
                    op = al()
                    y = ifade(oncelik[op], derin)
                    x = sinir(bol(x, y) if op == "/" else {"+": x+y, "-": x-y, "*": x*y}[op])
                return x

            n = ifade()
            if simge:
                raise ValueError("artık")
        hazir[ad] = n
        etkin.remove(ad)
        return n

    def yaz(ad):
        t = ham[ad]
        if t.strip().startswith("="):
            try:
                return str(hesap(ad))
            except ValueError as e:
                raise ValueError(ad + " " + str(e))
        if any(c in t for c in ',"\r\n'):
            return '"' + t.replace('"', '""') + '"'
        return t

    d = list(map(yaz, ham))
    return "\n".join(",".join(d[i:i+en]) for i in range(0, len(d), en))


yuk = "\n".join(f"{i},=A{i}*2,=SUM(A1:B{i})" for i in range(1, 101))
vakalar = [
    ("=B1+C1*2,4,3", "10,4,3"),
    ('"ç,ı","a""b","a\nb"\r\n1,2,=A2+B2\r\n', '"ç,ı","a""b","a\nb"\n1,2,3'),
    ("-4,1,=AVG(A1:B1)\n3,2,=MAX(A1:B2)-MIN(A1:B2)", "-4,1,-1\n3,2,7"),
    ("=-(2+3)*4/3", "-6"), ("1,,=A1+B1", "1,,1"),
    ("=B1,=A1", "HATA A1 döngü A1"), ("=A2", "HATA A1 adres"),
    ("=1/0", "HATA A1 sıfır"), ("=2+", "HATA A1 ifade"), ('"a', "HATA tırnak"),
    ("1,2\n3", "HATA sütun"), ("x,=A1", "HATA B1 metin A1"),
    ("=90000*90000", "HATA A1 taşma"), ("=SUM(B1:A1),2", "HATA A1 aralık"),
    ("", ""), (yuk, None)
]

# Altın örnekleri denetle: python3 -B tests/orta145/kapi.py tablo
if __name__ == "__main__":
    basla(isle)
