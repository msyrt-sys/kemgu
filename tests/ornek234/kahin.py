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


ARACLAR = {"sik": sik, "depo": depo, "sun": sun, "ara": ara, "json": bicim, "csv": tablo}
