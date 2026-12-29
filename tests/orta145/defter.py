from ortak import basla
from datetime import date
from decimal import Decimal
from pathlib import Path
import re

yol = Path("defter.txt")


def tutar(s):
    if not re.fullmatch(r"[0-9]+(?:\.[0-9]{2})?", s) or Decimal(s) > Decimal("9999999.99"):
        raise ValueError("tutar")
    return Decimal(s)


def tarih(s, ileti):
    try:
        if len(s) == 10 and s[4] == s[7] == "-":
            date.fromisoformat(s)
            return
    except ValueError:
        pass
    raise ValueError(ileti)


def denetle(s):
    if len(s.encode()) > 512 or "\r" in s:
        raise ValueError("satır")
    g = s.split(" ", 4)
    if len(g) < 5:
        raise ValueError("alan")
    t, a, b, n, notum = g
    tarih(t, "tarih")
    if any(len(x.encode()) > 40 or not re.fullmatch(r"[a-zA-Z0-9_-]+|(?:[a-zA-Z0-9_-]|[^\x00-\x7f])+", x)
           for x in [a, b]):
        raise ValueError("hesap")
    if a == b:
        raise ValueError("aynı")
    if not tutar(n):
        raise ValueError("tutar")
    if not notum.strip():
        raise ValueError("açıklama")


def rapor(d, komut):
    if komut == "liste":
        return "\n".join(d)
    if komut == "mizan" or (komut.startswith("ay ") and komut.count(" ") == 1):
        if komut != "mizan":
            tarih(komut[3:]+"-01", "ay")
            d = [s for s in d if s.startswith(komut[3:])]
        hesaplar = {}
        toplam = Decimal(0)
        for s in d:
            _, a, b, x, _ = s.split(" ", 4)
            hesaplar.setdefault(a, [0, 0])[0] += tutar(x)
            hesaplar.setdefault(b, [0, 0])[1] += tutar(x)
            toplam += tutar(x)
        hesaplar["="] = toplam, toplam
        return "\n".join(f"{ad} {p:.2f} {q:.2f} {p-q:.2f}" for ad, (p, q) in hesaplar.items())
    if komut.count(" ") != 1:
        raise ValueError("komut")
    ad, t = komut.split(" ")
    if ad == "ara":
        return "\n".join(x for x in d if t in x)
    if ad == "eşik":
        alt = tutar(t)
        return "\n".join(x for x in d if tutar(x.split(" ")[3]) >= alt)
    if ad != "hesap":
        raise ValueError("komut")
    bakiye = Decimal(0)
    sonuc = []
    for i, s in enumerate(d, 1):
        _, a, b, x, _ = s.split(" ", 4)
        if t in (a, b):
            bakiye += tutar(x) if t == a else -tutar(x)
            sonuc.append(f"{i} {s} = {bakiye:.2f}")
    if not sonuc:
        raise ValueError("yok")
    return "\n".join(sonuc)


def isle(s):
    ham = yol.read_bytes() if yol.exists() else b""
    if len(ham) > 262144:
        raise ValueError("boy")
    if ham and not ham.endswith(b"\n"):
        raise ValueError("eksik")
    d = ham.decode().splitlines()
    try:
        for t in d:
            denetle(t)
    except ValueError:
        raise ValueError("bozuk")
    sat = s.replace("\r\n", "\n").removesuffix("\n").split("\n")
    if sat[0].startswith("ekle "):
        for t in sat:
            if not t.startswith("ekle "):
                raise ValueError("komut")
            denetle(t[5:])
            d.append(t[5:])
    elif len(sat) > 1:
        raise ValueError("komut")
    elif sat[0].startswith("ters "):
        n = sat[0][5:]
        if not re.fullmatch("[0-9]+", n) or not 1 <= int(n) <= len(d):
            raise ValueError("sıra")
        t, a, b, x, z = d[int(n)-1].split(" ", 4)
        yeni = f"{t} {b} {a} {x} {z} ters#{int(n)}"
        denetle(yeni)
        d.append(yeni)
    else:
        return rapor(d, sat[0])
    ham = ("\n".join(d)+"\n").encode()
    if len(ham) > 262144:
        raise ValueError("boy")
    tmp = Path("defter.yeni")
    tmp.write_bytes(ham)
    tmp.replace(yol)
    return f"Kayıt {len(d)}"


a = "2024-02-29 Kasa Banka 12.30 ilk çekim"
b = "2024-03-01 Gider Kasa 2.05 çay"
yuk = "mizan"
vakalar = [
    ("mizan", "= 0.00 0.00 0.00"),
    ("ekle "+a, "Kayıt 1"), ("ekle "+b, "Kayıt 2"),
    ("hesap Kasa", f"1 {a} = 12.30\n2 {b} = 10.25"),
    ("ay 2024-03", "Gider 2.05 0.00 2.05\nKasa 0.00 2.05 -2.05\n= 2.05 2.05 0.00"),
    ("ekle "+a+"\nekle 2023-02-29 A B 1 x", "HATA tarih"), ("liste", a+"\n"+b),
    ("ekle 2024-01-01 B B 1 x", "HATA aynı"), ("ekle 2024-01-01 A B 0.1 x", "HATA tutar"),
    ("ara çay", b), ("eşik 12.30", a), ("ters 0", "HATA sıra"), ("ters 1", "Kayıt 3"),
    ("hesap Banka", None), ("ekle "+("\nekle ".join(["2000-01-01 A B 9999999.99 büyük"]*5)), "Kayıt 8"),
    (yuk, None), ("ay a b", "HATA komut")
]

# Altın örnekleri denetle: python3 -B tests/orta145/kapi.py defter
if __name__ == "__main__":
    basla(isle)
