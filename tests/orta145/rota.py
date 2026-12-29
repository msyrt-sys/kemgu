from ortak import basla
from heapq import heappop, heappush
from itertools import groupby


def isle(s):
    g = [t.removesuffix("\r") for t in s.removesuffix("\n").split("\n")]
    en = len(g[0].encode())
    if not 1 <= en <= 128 or len(g) > 128:
        raise ValueError("boy")
    uc = {}
    harita = {}
    for y, sat in enumerate(g):
        if len(sat.encode()) != en:
            raise ValueError("genişlik")
        for x, c in enumerate(sat):
            if c not in "SH.#123456789<>^v":
                raise ValueError("zemin")
            if c in "SH":
                if c in uc:
                    raise ValueError("tekrar")
                uc[c] = y, x
            if c != "#":
                harita[y, x] = c
    if len(uc) < 2:
        raise ValueError("uç")
    a, b = uc["S"], uc["H"]
    q = [(0, a)]
    maliyet, sayi, once = {a: 0}, {a: 1}, {}
    yon = {"^": (-1, 0, "U"), "<": (0, -1, "L"), ">": (0, 1, "R"), "v": (1, 0, "D")}
    while q:
        m, u = heappop(q)
        if m > maliyet[u]:
            continue
        if u == b:
            break
        for ok in (harita[u] if harita[u] in yon else yon):
            dy, dx, ad = yon[ok]
            v = u[0]+dy, u[1]+dx
            if v not in harita:
                continue
            c = harita[v]
            yeni = m + (int(c) if c.isdigit() else 1)
            if yeni < maliyet.get(v, float("inf")):
                maliyet[v] = yeni
                sayi[v] = sayi[u]
                once[v] = u, ad
                heappush(q, (yeni, v))
            elif yeni == maliyet[v]:
                sayi[v] += sayi[u]
    if b not in maliyet:
        raise ValueError("yol")
    t = b
    adim = []
    while t != a:
        t, ad = once[t]
        adim.append(ad)
        if t != a:
            y, x = t
            g[y] = g[y][:x] + "*" + g[y][x+1:]
    rota = " ".join(k+str(len(list(v))) for k, v in groupby(reversed(adim)))
    return "\n".join([f"bedel {maliyet[b]}", f"adım {len(adim)}",
                      f"yol {sayi[b] % 1000000007}", rota, *g])


yuk = "S" + "."*63 + "\n" + ("."*64+"\n")*62 + "."*63 + "H"
vakalar = [
    ("S9H\n...", "bedel 4\nadım 4\nyol 1\nD1 R2 U1\nS9H\n***"),
    ("S.\n.H", "bedel 2\nadım 2\nyol 2\nR1 D1\nS*\n.H"),
    ("S<H", "HATA yol"), ("SH", "bedel 1\nadım 1\nyol 1\nR1\nSH"),
    ("S#\n#H", "HATA yol"), ("S\nH", None), ("H\n^\nS", None),
    ("S#\n..H", "HATA genişlik"), ("..", "HATA uç"), ("S0H", "HATA zemin"),
    ("SS", "HATA tekrar"), ("", "HATA boy"), ("S>v#\n#.2H", None), (yuk, None)
]

# Altın örnekleri denetle: python3 -B tests/orta145/kapi.py rota
if __name__ == "__main__":
    basla(isle)
