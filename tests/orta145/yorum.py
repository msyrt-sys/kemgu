from ortak import basla
import re
import operator


def dogrula(ad):
    if not re.fullmatch("[a-zA-Z_][a-zA-Z_0-9]*", ad):
        raise ValueError("ad")


def oku(s):
    g = re.sub(r"(?<!\S)#[^\n]*", "", s).split()
    kok, tanim, acik = [], {}, []
    d = kok
    it = iter(g)
    for t in it:
        if t == ":":
            if acik or (ad := next(it, None)) is None:
                raise ValueError("tanım")
            dogrula(ad)
            if ad in tanim:
                raise ValueError("ad")
            acik.append((t, d))
            d.append(":")
            tanim[ad] = d = []
        elif t in ("ise", "tekrar"):
            acik.append((t, d))
            d.append((t, [], []))
            d = d[-1][1]
        elif t in ("son", ";", "yoksa"):
            if not acik:
                raise ValueError("kapanış")
            tur, d = acik.pop()
            if t == "yoksa":
                if tur != "ise":
                    raise ValueError("yoksa")
                acik.append((t, d))
                d = d[-1][2]
            elif (tur == ":") != (t == ";"):
                raise ValueError("kapanış")
        else:
            d.append(t)
    if acik:
        raise ValueError("açık")
    return kok, tanim


def bol(x, y):
    if y == 0:
        raise ValueError("sıfır")
    return int(x/y)


def isle(s):
    kok, fn = oku(s)
    hesap = {"+": operator.add, "-": operator.sub, "*": operator.mul,
             "/": bol, "%": lambda x, y: x - bol(x, y)*y,
             "<": operator.lt, ">": operator.gt, "=": operator.eq}
    ortam, d, yaz = {}, [], []
    kalan = 20000

    def adim():
        nonlocal kalan
        kalan -= 1
        if kalan < 0:
            raise ValueError("bütçe")

    def cek():
        if not d:
            raise ValueError("yığın")
        return d.pop()

    def kos(g, derin):
        if derin > 48:
            raise ValueError("derinlik")
        for t in g:
            adim()
            if isinstance(t, tuple):
                tur, evet, hayir = t
                x = cek()
                if tur == "ise":
                    kos(evet if x else hayir, derin)
                    if x or hayir:
                        adim()
                else:
                    if x < 0:
                        raise ValueError("tekrar")
                    for _ in range(x):
                        adim()
                        kos(evet, derin+1)
            elif t == ":":
                continue
            elif t in hesap:
                y, x = cek(), cek()
                z = int(hesap[t](x, y))
                if abs(z) > 999999999:
                    raise ValueError("taşma")
                d.append(z)
            elif t[0] in "0123456789-":
                if not re.fullmatch("-?[0-9]+", t) or abs(int(t)) > 999999999:
                    raise ValueError("sayı")
                d.append(int(t))
            elif t[0] == "@":
                if t[1:] not in fn:
                    raise ValueError("işlev")
                kos(fn[t[1:]], derin+1)
            elif t[0] in "!$":
                ad = t[1:]
                dogrula(ad)
                if t[0] == "!":
                    ortam[ad] = cek()
                elif ad not in ortam:
                    raise ValueError("değişken")
                else:
                    d.append(ortam[ad])
            elif t == "at":
                cek()
            elif t == "kopya":
                d.extend([cek()]*2)
            elif t == "takas":
                d.extend([cek(), cek()])
            elif t == "boy":
                d.append(len(d))
            elif t == "yaz":
                yaz.append(cek())
            else:
                raise ValueError("sözcük")
            if len(d) > 1024:
                raise ValueError("kapasite")

    kos(kok, 0)
    return " ".join(map(str, yaz+d))


yuk = ": artir $x 1 + !x ; 0 !x 3000 tekrar @artir son $x"
vakalar = [
    ("0 !n 5 tekrar $n 2 + !n son $n", "10"),
    ("4 @kare : kare kopya * ;", "16"),
    (": faktor kopya 1 > ise kopya 1 - @faktor * son ; 6 @faktor", "720"),
    ("# yorum\n0 ise 1 yoksa 2 son 3 takas yaz", "2 3"),
    ("-7 3 / -7 3 %", "-2 -1"), ("1 0 /", "HATA sıfır"), ("$", "HATA ad"),
    ("1 ise", "HATA açık"), ("son", "HATA kapanış"), ("@yok", "HATA işlev"),
    ("$a", "HATA değişken"), ("+", "HATA yığın"), ("1 2 3 boy", "1 2 3 3"),
    ("999999999 1 +", "HATA taşma"), (": f @f ; @f", "HATA derinlik"),
    ("99999999 tekrar son", "HATA bütçe"), ("1025 tekrar 0 son", "HATA kapasite"),
    (yuk, "3000")
]

# Altın örnekleri denetle: python3 -B tests/orta145/kapi.py yorum
if __name__ == "__main__":
    basla(isle)
