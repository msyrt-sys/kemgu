"""Altı dosya programının bağımsız Python eşleri."""

import ast
import html
import operator
import re
import struct
import sys
import zlib
from pathlib import Path


def ifade(ss):
    ortam = {}

    def hesap(e):
        if isinstance(e, ast.Constant) and type(e.value) == int:
            return e.value
        if isinstance(e, ast.Name):
            if e.id not in ortam:
                raise ValueError("ad")
            return ortam[e.id]
        if isinstance(e, ast.UnaryOp):
            return {ast.UAdd: operator.pos, ast.USub: operator.neg}[type(e.op)](
                hesap(e.operand)
            )
        if isinstance(e, ast.BinOp):
            a, b = hesap(e.left), hesap(e.right)
            if isinstance(e.op, (ast.Div, ast.Mod)):
                if not b:
                    raise ValueError("sifir")
                q = abs(a) // abs(b) * (-1 if (a < 0) != (b < 0) else 1)
                return q if isinstance(e.op, ast.Div) else a - q * b
            if isinstance(e.op, ast.Pow) and b < 0:
                raise ValueError("us")
            return {
                ast.Pow: pow,
                ast.Mult: operator.mul,
                ast.Add: operator.add,
                ast.Sub: operator.sub,
            }[type(e.op)](a, b)
        if isinstance(e, ast.Call) and isinstance(e.func, ast.Name):
            if e.func.id not in ("abs", "min", "max"):
                raise ValueError("islev")
            return {"abs": abs, "min": min, "max": max}[e.func.id](*map(hesap, e.args))
        raise ValueError("deger")

    for s in ss:
        s = s.partition("#")[0].strip()
        if not s:
            continue
        ad, _, s = s.rpartition("=")
        try:
            x = hesap(ast.parse(s.strip().replace("^", "**"), mode="eval").body)
            if ad:
                ortam[ad.strip()] = x
            print(x)
        except ValueError as e:
            print("!" + str(e))


def bicim(ss):
    en, gir, kip, baslik, madde = 40, 0, "sol", 0, 0
    ham = False
    ilk = devam = ""
    d = []

    def dok(son=True):
        nonlocal ilk, devam
        if d:
            alan = en - gir - len(ilk)
            s = " ".join(d)
            bos = max(0, alan - len(s))
            if kip == "orta":
                s = " " * (bos // 2) + s
            if kip == "sag":
                s = s.rjust(alan)
            if kip == "iki" and not son and len(d) > 1:
                k, r = divmod(bos, len(d) - 1)
                s = d[0] + "".join(
                    " " * (1 + k + (i < r)) + v for i, v in enumerate(d[1:])
                )
            print(" " * gir + ilk + s)
            d.clear()
            ilk = devam
        if son:
            ilk = devam = ""

    for no, s in enumerate(ss, 1):
        if ham:
            if s == ".son":
                ham = False
            else:
                print(s)
            continue
        s = s.strip()
        if not s:
            dok()
            print()
            continue
        alinti = False
        if s.startswith(".."):
            s = s[1:]
        elif s.startswith("."):
            dok()
            k, _, a = s.partition(" ")
            if k == ".ham":
                ham = True
            elif k == ".br":
                pass
            elif k == ".sifir":
                en, gir, kip, madde = 40, 0, "sol", 0
            elif k == ".en" and a.isdigit() and gir + 8 <= int(a) <= 200:
                en = int(a)
            elif k == ".gir" and a.isdigit() and 0 <= int(a) <= en - 8:
                gir = int(a)
            elif k == ".hiza" and a in ("sol", "iki", "sag", "orta"):
                kip = a
            elif k == ".ciz":
                print(" " * gir + "-" * (en - gir))
            elif k == ".baslik":
                baslik += 1
                madde = 0
                print(" " * gir + f"{baslik}. {a}")
                print(" " * gir + "=" * (en - gir))
            elif (
                k == ".cift"
                and a.count("|") == 1
                and all(t.strip() for t in a.split("|"))
            ):
                x, y = map(str.strip, a.split("|"))
                n = en - gir - len(x) - len(y)
                print(
                    " " * gir
                    + x
                    + (
                        " " + "." * (n - 2) + " " + y
                        if n >= 3
                        else "\n" + " " * gir + y.rjust(en - gir)
                    )
                )
            else:
                print("!" + str(no))
            continue
        elif s.startswith(("- ", "+ ", "> ")):
            dok()
            if s[0] == "+":
                madde += 1
            ilk = {"-": "* ", "+": str(madde) + ". ", ">": "| "}[s[0]]
            alinti = s[0] == ">"
            devam = ilk if alinti else " " * len(ilk)
            s = s[2:]
        for v in s.split():
            if d and len(" ".join(d + [v])) + gir + len(ilk) > en:
                dok(False)
            d.append(v)
        if alinti:
            dok()
    dok()
    if ham:
        print("!son")


def depo(ss, yol):
    d = {}
    eski = None

    def sakla():
        yol.write_text(
            "K110\n" + "".join(f"{k} {v}\n" for k, v in sorted(d.items())),
            encoding="utf-8",
        )

    for s in ss:
        if not s:
            continue
        ad, *xs = s.split()
        try:
            if ad == "begin" and eski is None:
                eski = d.copy()
            elif ad == "commit" and eski is not None:
                eski = None
            elif ad == "rollback" and eski is not None:
                d, eski = eski, None
            elif ad == "save" and eski is None:
                sakla()
            elif ad == "load" and eski is None:
                satir = yol.read_text(encoding="utf-8").splitlines()
                if satir[0] != "K110":
                    raise ValueError
                d = dict(tuple(map(int, v.split())) for v in satir[1:])
            elif ad in ("del", "get") and len(xs) == 1:
                k = int(xs[0])
                if ad == "get":
                    print(d.get(k, "?"))
                else:
                    d.pop(k, None)
            elif len(xs) == 2:
                k, v = map(int, xs)
                if ad == "put":
                    d[k] = v
                elif ad == "add":
                    d[k] = d.get(k, 0) + v
                else:
                    sec = [x for x in sorted(d) if k <= x <= v]
                    if ad == "sum":
                        print(sum(d[x] for x in sec))
                    elif ad == "count":
                        print(len(sec))
                    elif ad == "list":
                        for x in sec:
                            print(x, d[x])
                        print(".")
                    else:
                        raise ValueError
            else:
                raise ValueError
        except (OSError, ValueError):
            print("!")
    if eski is not None:
        d = eski
    sakla()


def zamanlayici(ss):
    isler = [tuple(map(int, s.split())) for s in ss if s and not s.startswith("#")]
    for kip in ("FCFS", "SJF", "PRI", "EDF", "RR2", "RR5"):
        print(kip)
        saat = bosta = gecis = sonraki = 0
        once = None
        ilk = {}
        son = {}
        hazir = []
        kalan = [j[1] for j in isler]

        def al(saat, hazir):
            nonlocal sonraki
            while sonraki < len(isler) and isler[sonraki][0] <= saat:
                hazir.append(sonraki)
                sonraki += 1

        while len(son) < len(isler):
            al(saat, hazir)
            if not hazir:
                t = isler[sonraki][0]
                bosta += t - saat
                saat = t
                once = None
                al(saat, hazir)
            if kip in ("SJF", "PRI", "EDF"):
                hazir.sort(
                    key=lambda i: (isler[i][{"SJF": 1, "PRI": 2, "EDF": 3}[kip]], i)
                )
            i = hazir.pop(0)
            ilk.setdefault(i, saat)
            if once is not None and once != i:
                gecis += 1
            once = i
            n = min(kalan[i], int(kip[-1])) if kip.startswith("RR") else kalan[i]
            saat += n
            kalan[i] -= n
            al(saat, hazir)
            if kalan[i]:
                hazir.append(i)
            else:
                son[i] = saat
        bek = []
        yan = []
        don = []
        gec = 0
        for i, (g, n, _, sinir) in enumerate(isler):
            bek.append(son[i] - g - n)
            yan.append(ilk[i] - g)
            don.append(son[i] - g)
            gec += son[i] > sinir
            print(i, yan[-1], bek[-1], son[i])
        print(
            saat, bosta, gecis, sum(bek), sum(yan), sum(don), gec, max(bek, default=0)
        )


def sikistir(d, yol, ac):
    out = bytearray()
    i = 0
    duz = tekrar = en = 0
    if ac:
        imza, boy, toplam = struct.unpack("<4sII", d[:12])
        if imza != b"K110":
            raise ValueError
        i = 12
    else:
        out.extend(struct.pack("<4sII", b"K110", len(d), zlib.adler32(d)))
    while i < len(d):
        if ac:
            et = d[i]
            i += 1
            r = et >= 128
            n = et - 125 if r else et + 1
            if r:
                out.extend(d[i : i + 1] * n)
                i += 1
            else:
                out.extend(d[i : i + n])
                i += n
        else:
            m = re.match(rb"(.)\1{2,129}", d[i : i + 130], re.DOTALL)
            r = m is not None
            if r:
                n = len(m[0])
                out.extend([n + 125, d[i]])
            else:
                m = re.search(rb"(.)\1\1", d[i : i + 130], re.DOTALL)
                n = m.start() if m else min(128, len(d) - i)
                out.append(n - 1)
                out.extend(d[i : i + n])
            i += n
        tekrar += r
        duz += not r
        en = max(en, n)
    if ac and (len(out) != boy or zlib.adler32(out) != toplam):
        raise ValueError
    yol.write_bytes(out)
    print(len(d), len(out), duz, tekrar, en, sep="\n")


def renk(ss):
    ana = {
        "işlev",
        "yapı",
        "çeşit",
        "değişken",
        "sabit",
        "kullan",
        "genel",
        "eğer",
        "değilse",
        "iken",
        "için",
        "ver",
        "eşleş",
        "uygula",
        "olarak",
        "doğru",
        "yanlış",
        "ve",
        "veya",
        "değil",
        "hiç",
        "değer",
        "tamam",
        "hata",
    }
    tur = {
        "tam8",
        "tam16",
        "tam32",
        "tam64",
        "dtam8",
        "dtam16",
        "dtam32",
        "dtam64",
        "kesirli32",
        "kesirli64",
        "metin",
        "karakter",
        "mantıksal",
        "Dizi",
        "sonuç",
        "seçimlik",
    }
    token = re.compile(
        r"""[ \t]+|//.*|/\*|[a-zA-Z_\x80-\U0010ffff][a-zA-Z0-9_\x80-\U0010ffff]*|0[xX][0-9a-fA-F_]*|[0-9][0-9_]*(?:\.[0-9]+)?(?:[eE][-+]?[0-9]+)?|"(?:\\.|[^"\\])*"?|'[^']*'?|[=!<>]=|[-=]>|::|."""
    )
    derin = 0
    ad = False
    print("<pre class=kemgu>")
    for no, s in enumerate(ss, 1):
        satir = f"<a id=L{no} href=#L{no}>{no}</a> "
        i = 0
        while i < len(s):
            v = token.match(s, i)[0]
            if derin or v == "/*":
                j = i
                while j < len(s):
                    if s.startswith("/*", j):
                        derin += 1
                        j += 2
                    elif s.startswith("*/", j):
                        derin -= 1
                        j += 2
                        if not derin:
                            break
                    else:
                        j += 1
                v = s[i:j]
                c = "yorum"
            elif v.startswith("//"):
                c = "yorum"
            elif v.isspace():
                c = ""
            elif v[0].isalpha() or v[0] == "_" or ord(v[0]) >= 128:
                c = (
                    "ad"
                    if ad
                    else "anahtar"
                    if v in ana
                    else "tur"
                    if v in tur
                    else "cagri"
                    if s.startswith("(", i + len(v))
                    else "isim"
                )
                ad = c == "anahtar" and v in ("işlev", "yapı", "çeşit")
            else:
                ad = False
                if v[0] in ("'", '"'):
                    c = (
                        ("metin" if v[0] == '"' else "karakter")
                        if len(v) > 1 and v[-1] == v[0]
                        else "eksik"
                    )
                else:
                    c = "sayi" if v[0].isdigit() else "im"
            i += len(v)
            h = html.escape(v).replace("&#x27;", "&#39;")
            satir += f"<span class={c}>{h}</span>" if c else h
        print(satir)
    print("</pre>")


if __name__ == "__main__":
    ad = sys.argv[1]
    yol = Path(sys.argv[2])
    if ad == "sikistir":
        sikistir(yol.read_bytes(), Path(sys.argv[3]), len(sys.argv) > 4)
    else:
        ss = yol.read_text(encoding="utf-8").splitlines()
        if ad == "depo":
            depo(ss, Path(sys.argv[3]))
        else:
            {"ifade": ifade, "zamanlayici": zamanlayici, "renk": renk, "bicim": bicim}[
                ad
            ](ss)
