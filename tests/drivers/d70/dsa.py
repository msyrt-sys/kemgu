"""FIPS 204 özel anahtarının JDK tohumundan bağımsız genişletilmesi."""
import hashlib

Q = 8380417
KOK = [pow(1753, int(f"{i:08b}"[::-1], 2), Q) for i in range(256)]


def ileri(a, j=1):
    if len(a) == 1:
        return a
    n = len(a)//2
    u = [(x+KOK[j]*y) % Q for x, y in zip(a, a[n:])]
    v = [(x-KOK[j]*y) % Q for x, y in zip(a, a[n:])]
    return ileri(u, 2*j) + ileri(v, 2*j+1)


def geri(a, j=1):
    if len(a) == 1:
        return a
    n = len(a)//2
    u, v = geri(a[:n], 2*j), geri(a[n:], 2*j+1)
    w = pow(KOK[j], -1, Q)
    return [(x+y) % Q for x, y in zip(u, v)] + [((x-y)*w) % Q for x, y in zip(u, v)]


def matris(g, i, j):
    b = hashlib.shake_128(g+bytes([j, i])).digest(1536)
    a = [int.from_bytes(b[l:l+3], "little") & 8388607 for l in range(0, len(b), 3)]
    return [x for x in a if x<Q][:256]


def genislet(xi, pk, k, paket):
    l = k-1
    g = hashlib.shake_256(xi+bytes([k, l])).digest(128)
    assert pk[:32] == g[:32]
    s = []
    sk = bytearray(g[:32]+g[96:]+hashlib.shake_256(pk).digest(64))
    for i in range(k+l):
        b = hashlib.shake_256(g[32:96]+i.to_bytes(2, "little")).digest(1024)
        u = [(x>>j)&15 for x in b for j in (0, 4)]
        eta = 4 if k==6 else 2
        v = ([x for x in u if x<9] if eta==4 else [x%5 for x in u if x<15])[:256]
        sk += paket(v, 4 if eta==4 else 3)
        s.append([eta-x for x in v])
    f = [ileri(a) for a in s[:l]]
    for i in range(k):
        a = [matris(g[:32], i, j) for j in range(l)]
        t = geri([sum(a[j][h]*f[j][h] for j in range(l)) % Q for h in range(256)])
        t = [(x*pow(256, -1, Q)+y) % Q for x, y in zip(t, s[l+i])]
        ust = [(x+4095)//8192 for x in t]
        assert pk[32+320*i:352+320*i] == paket(ust, 10)
        sk += paket([4096-x+8192*y for x, y in zip(t, ust)], 13)
    return sk
