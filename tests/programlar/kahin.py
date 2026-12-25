"""Bağımsız küçük modeller. Bütün çiftlerde ilk alan girdi, ikincisi tam çıktıdır."""
import heapq
from html import escape
import json
from math import isqrt
import random
import re


def belge(r, n):
    for i in range(n):
        ad = r.choice(["çay", "a/b", "a~b", "🐈", 'a"b'])
        yol = ad.replace("~", "~0").replace("/", "~1")
        v = {ad: [r.randrange(-10**10, 10**10), False, None, {"x": i}]}
        komut = ["yaz", "girinti", f"al /{yol}/0", f"al /{yol}/3/x"][i % 4]
        x = [v, v, v[ad][0], i][i % 4]
        sec = {"indent": 2} if i % 4 == 1 else {"separators": (",", ":")}
        yield komut + "\n" + json.dumps(v, ensure_ascii=False), json.dumps(x, ensure_ascii=False, **sec)
    yield 'yaz\n[1.20e-2, -0,"\\u0061"]', '[1.20e-2,-0,"\\u0061"]'
    yield "yaz\n[1,]", (1, "sayı")
    yield 'al /a\n{"a":2}x', (1, "artık")
    yield "yaz\n1.", (1, "kesir")
    yield "al /x\n{}", (1, "yok")


def markdown(r, n):
    for i in range(n):
        x = str(i) + r.choice(["&", "ç", "a < b", '"', ">"])
        t = escape(x)
        h = r.randrange(1, 7)
        yield ("#" * h + f" {x}\n\n- **{x}**\n- `{x}`\n\n> *{x}*",
               f"<h{h}>{t}</h{h}>\n<ul>\n<li><strong>{t}</strong></li>\n"
               f"<li><code>{t}</code></li>\n</ul>\n<blockquote><p><em>{t}</em></p></blockquote>\n")
    yield "```\n<x>\n```", "<pre><code>&lt;x&gt;\n</code></pre>\n"
    yield "[a](b)", '<p><a href="b">a</a></p>\n'
    yield "a\nb", "<p>a\nb</p>\n"
    yield "```", (1, "açık kod")


def desen(r, n):
    for i in range(n):
        p = "".join(r.choice(["a", "b", ".", "[a-c]", "[^b-d]", r"\*"])
                    + r.choice(["*", "+", "?", ""]) for _ in range(r.randrange(1, 9)))
        s = "".join(r.choices("abc*x", k=r.randrange(12)))
        yield p + "\n" + s, str(int(re.fullmatch(p, s) is not None))
    yield "a*\n", "1"
    yield "a**\na", (1, "tekrar")
    yield "[z-a]\nj", (1, "aralık")


def tablo(r, n):
    for i in range(n):
        a, b, c = r.sample(range(1000), 3)
        yield (f"C1=(A1+B1)*{c}-B1\nB1={b}\nA1={a}",
               f"A1={a}\nB1={b}\nC1={(a+b)*c-b}")
    yield "A1=B1\nB1=A1", (1, "döngü A1")
    yield "A2=2*3+8/4", "A2=8"
    yield "A1=1/0", (1, "sıfır bölen")
    yield "A1=A2", (1, "yok A2")


def betik(r, n):
    for i in range(n):
        a, b = r.randrange(40), r.randrange(-10000, 10000)
        yield f"{b} !s {a} [ kopya $s + !s 1 - ] at $s", str(b + sum(range(a+1)))
    yield "1 [ ]", (1, "adım sınırı")
    yield "3 4 * 5 -", "7"
    yield "1 [", (1, "eksik ]")
    yield "1 0 /", (1, "sıfır bölen")
    yield "$x", (1, "tanımsız")


def depo(r, n):
    d = {}
    for i in range(n):
        k = str(r.randrange(12))
        v = str(r.randrange(1000000))
        d[k] = v
        yield f"K {k} {v}", "ok"
        if i % 4 == 0:
            yield "D", "ok"
        if i % 5 == 0:
            del d[k]
            yield f"S {k}", "ok"
        yield f"A {k}", d.get(k, (1, "yok"))
        j = str(r.randrange(12))
        yield f"A {j}", d.get(j, (1, "yok"))
    yield "K", (1, "anahtar")


def zaman(r, n):
    for _ in range(n):
        x, adet = r.randrange(1, 2147483647), r.randint(1, 500)
        girdi = f"{x} {adet}"

        def cek(m):
            nonlocal x
            x = x * 48271 % 2147483647
            return x % m

        gelis = saat = iz = islem = toplam = enuzun = kuyruk = 0
        olay = []
        for i in range(adet):
            gelis += cek(8)
            sure = 1 + cek(9)
            olay.append((gelis, cek(5), i, sure))
        bekleyen = []
        while olay or bekleyen:
            if not bekleyen:
                saat = max(saat, olay[0][0])
            while olay and olay[0][0] <= saat:
                g, on, i, sure = olay.pop(0)
                heapq.heappush(bekleyen, (on, i, g, sure))
            kuyruk = max(kuyruk, len(bekleyen))
            _, i, g, sure = heapq.heappop(bekleyen)
            toplam += saat - g
            enuzun = max(enuzun, saat - g)
            saat += sure
            islem += sure
            iz = (iz * 131 + i) % 1000000007
        yield girdi, f"{saat} {islem} {toplam} {enuzun} {kuyruk} {iz}"
    yield "0 2", (1, "sınır")


def piksel(n, kay, i):
    y, x = (2 * u + 1 - n for u in divmod(i, n))
    kesisim = []
    for j, (a, b, c) in enumerate([(kay, 0, n), (n//3, n//4, n+n//3)]):
        d = (n//2)**2 - (x-a)**2 - (y-b)**2
        if d >= 0:
            z = c - isqrt(d)
            nokta = sum(u*v for u, v in zip((x-a, y-b, z-c), (-1, -2, -2)))
            l = 24 + max(0, nokta)*231//(3*(n//2))
            renk = (l, l//2, l//4)
            kesisim.append((z, j, renk[::-1] if j else renk))
    return min(kesisim)[2] if kesisim else (12, 22, 40 + (i//n)*80//n)


def isin(r, n):
    for i in range(n):
        boy = 2 + i % 21
        kay = r.randint(-boy, boy)
        p = ["P3", f"{boy} {boy}", "255"]
        for j in range(boy**2):
            p.append("%d %d %d" % piksel(boy, kay, j))
        yield f"{boy} {kay}", "\n".join(p)
    yield "0 1", (1, "sınır")


def fark(r, n):
    for i in range(n):
        a = list(map(str, r.sample(range(10000), r.randint(4, 15))))
        b, c = a[:], a[:]
        j, k = sorted(r.sample(range(len(a)), 2))
        b[j] = "sol"
        c[k] = "sağ"
        t = [" " + x for x in a]
        t[j] = "-" + a[j] + "\n+sol"
        yield "\n".join(a) + "\x1e" + "\n".join(b), "\n".join(t)
        girdi = "\x1e".join("\n".join(x) for x in [a, b, c])
        b[k] = c[k]
        yield girdi, "\n".join(b)
    yield "a\x1eb\x1ec", (1, "çakışma 1")
    yield "a\x1eb\x1eb", "b"
    yield "a\x1e", "-a"
    yield "\x1ea", "+a"
    yield "a\na\x1ea", " a\n-a"


def satranc(r, n):
    # İki şah için geometrik komşuluk kâhini. Kare numaraları FEN sırasındadır.
    def cevre(i):
        return {j for j in range(64) if max(abs(i//8-j//8), abs(i%8-j%8)) == 1}

    for _ in range(n):
        a = r.randrange(64)
        b = r.choice(sorted(set(range(64)) - cevre(a) - {a}))
        d = ["1"] * 64
        d[a], d[b] = "K", "k"
        fen = "/".join(re.sub("1+", lambda m: str(len(m[0])), "".join(d[i:i+8]))
                       for i in range(0, 64, 8))
        adet = sum(len(cevre(b) - cevre(j)) for j in cevre(a) - cevre(b))
        yield "2\n" + fen + " w - -", str(adet)
    bas = "rnbqkbnr/pppppppp/8/8/8/8/PPPPPPPP/RNBQKBNR w KQkq -"
    for i, sayi in enumerate([1, 20, 400, 8902]):
        yield f"{i}\n{bas}", str(sayi)
    yield "2\nr3k2r/p1ppqpb1/bn2pnp1/3PN3/1p2P3/2N2Q1p/PPPBBPPP/R3K2R w KQkq -", "2039"
    yield "a1\n7k/P7/8/8/8/8/8/K7 w - -", "a7a8q 900"
    yield "1\n8/8/8/8/8/8/8/8 w - -", (1, "şah")


def ornekler(ad, n):
    r = random.Random(9400)
    modeller = dict(json=belge, markdown=markdown, desen=desen, tablo=tablo,
                    betik=betik, depo=depo, zaman=zaman, isin=isin, fark=fark, satranc=satranc,
                    takvim=takvim, oyun=oyun, sanal=sanal)
    if ad == "sikistir":
        for i in range(n):
            s = "".join(r.choices("aaabcğ🐈\n", k=r.randint(1, 48))) * (1 + i % 8)
            yield "+" + s, None
        yield "+", "0"
        yield "-0", ""
        yield "-xyz", (1, "onaltılık")
        yield "-ff", (1, "başlık")
    elif ad == "http":
        for i in range(n):
            ad = str(r.randrange(1000000)) + ".txt"
            yield ad, f"çay {i}\n" * (1 + 2500 * (i % 50 == 0))
    else:
        yield from modeller[ad](r, n)


def takvim(r, n):
    import calendar
    from datetime import date

    gunler = "Pzt Sal Çar Per Cum Cmt Paz".split()
    for i in range(n):
        y, a = r.randint(1, 9999), r.randint(1, 12)
        g = r.randint(1, calendar.monthrange(y, a)[1])
        yield f"{y} {a} {g}", gunler[date(y, a, g).weekday()]
        if i % 8 == 0:
            bas = "".join(f"<th>{ad}</th>" for ad in gunler)
            satirlar = []
            for hafta in calendar.monthcalendar(y, a):
                satirlar.append("<tr>" + "".join(f"<td>{x or ''}</td>" for x in hafta) + "</tr>")
            yield (f"{y} {a}", f"<table><caption>{y}-{a}</caption><thead><tr>{bas}</tr></thead>"
                   f"<tbody>{''.join(satirlar)}</tbody></table>")
    yield "2000 2 29", "Sal"
    yield "1900 2 29", (1, "gün")


def oyun(r, n):
    for i in range(n):
        tas, x = r.randint(3, 60), r.randint(1, 10000)
        komut, s = f"{tas} {x}", []
        for _ in range(r.randrange(1, 10)):
            hamle = r.randint(1, min(tas, 3))
            komut += f" {hamle}"
            tas -= hamle
            s.append(f"sen {hamle} {tas}")
            if not tas:
                s.append("kazandın")
                break
            aday = [j for j in range(1, 4) if (tas-j) % 4 == 0]
            if not aday:
                x = x * 48271 % 2147483647
                aday = [1 + x % 3]
            tas -= aday[0]
            s.append(f"ben {aday[0]} {tas}")
            if not tas:
                s.append("kaybettin")
                break
        else:
            s.append(f"sıra sende {tas}")
        yield komut, "\n".join(s)
    yield "incele 8 1 2 3", "\n".join(f"{j} {j%4}" for j in range(1, 9))
    yield "incele 4 1 1", (1, "tekrar")
    yield "5 7 4", (1, "hamle 1")


def sanal(r, n):
    for i in range(n):
        a, b = r.randint(0, 60), r.randint(-5000, 5000)
        yield (f"it {a}\nkoy 0\nit {b}\nkoy 1\n:dön\nal 0\nsıfır son\nal 1\nal 0\n"
               "topla\nkoy 1\nal 0\nit 1\nçıkar\nkoy 0\ngit dön\n:son\nal 1\nyaz\ndur",
               str(b + a * (a+1)//2))
    yield "git yok", (1, "komut git yok")
    yield ":dön\ngit dön", (1, "adım sınırı")
    yield "it 3\nit 7\nçarp\nyaz\ndur", "21"
    yield "yaz", (1, "boş yığın")
    yield "it 5", (1, "dur eksik")
