"""SLH-DSA-SHAKE-128s öz-tutarlılık deneyi için sabit test imzası.

JDK 25 bu algoritmayı sunmuyor. Resmî vektör veya harici sağlayıcı değildir.
Yalnız test verisiyle ağaçları aşağıdan yukarıya açıkça kurar.
"""
from functools import lru_cache
from hashlib import shake_256
from struct import pack


def h(b, n=16):
    return shake_256(b).digest(n)


SK, PRF, SEED = bytes(range(16)), bytes(range(16, 32)), bytes(range(32, 48))


def adres(l, t, tur, i, j=0, k=0):
    return pack(">IIQIIII", l, 0, t, tur, i, j, k)


def zincir(l, t, i, j, n):
    x = h(SEED+adres(l, t, 5, i, j)+SK)
    for r in range(n):
        x = h(SEED+adres(l, t, 0, i, j, r)+x)
    return x


def basamak(m):
    b = [u for x in m for u in (x >> 4, x & 15)]
    s = sum(15-u for u in b)
    return b+[s//256, s//16 % 16, s % 16]


def yol(a, i, etiket):
    kat = 0
    y = bytearray()
    while len(a)>1:
        y += a[i^1]
        i //= 2
        kat += 1
        a = [h(SEED+etiket(kat, j//2)+a[j]+a[j+1]) for j in range(0, len(a), 2)]
    return a[0], y


@lru_cache(maxsize=1)
def xmss(l, t):
    return [h(SEED+adres(l, t, 1, i)+b"".join(zincir(l, t, i, j, 15)
                                              for j in range(35))) for i in range(512)]


def dal(l, t, i):
    return yol(xmss(l, t), i, lambda r, j: adres(l, t, 2, 0, r, j))


def slh():
    m = b"kemgu"
    pk = SEED+dal(6, 0, 0)[0]
    g = bytes(2)+m
    r = h(PRF+SEED+g)
    b = h(r+pk+g, 30)
    md = int.from_bytes(b[:21], "big")
    t = int.from_bytes(b[21:28], "big") % (1 << 54)
    i = int.from_bytes(b[28:], "big") % 512
    sig = bytearray(r)
    kokler = bytearray()
    for j in range(14):
        x = (md >> (12*(13-j))) & 4095
        sk = [h(SEED+adres(0, t, 6, i, 0, j*4096+a)+SK) for a in range(4096)]
        a = [h(SEED+adres(0, t, 3, i, 0, j*4096+u)+v) for u, v in enumerate(sk)]
        kok, y = yol(a, x, lambda r, k: adres(0, t, 3, i, r, (j << (12-r))+k))
        sig += sk[x]+y
        kokler += kok
    mesaj = h(SEED+adres(0, t, 4, i)+kokler)
    for l in range(7):
        sig += b"".join(zincir(l, t, i, j, n) for j, n in enumerate(basamak(mesaj)))
        mesaj, y = dal(l, t, i)
        sig += y
        i, t = t % 512, t // 512
    assert len(sig) == 7856 and mesaj == pk[16:]
    yield pk+m+sig
