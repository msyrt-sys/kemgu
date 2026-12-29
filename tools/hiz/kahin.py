"""Küçük işlerin sonuçlarını üç ikiliden bağımsız hesapla."""
import bisect
import hashlib
import json
import math
import struct
from functools import reduce
from operator import xor


def ozet(n, t):
    for _ in range(n):
        h = hashlib.sha256(t.to_bytes(4, 'big')).digest()
        t = reduce(xor, struct.unpack('>8I', h))
    return int.from_bytes(t.to_bytes(4, 'big'), 'big', signed=True)


def beklenen(ad, n, t):
    if ad == 'sha256':
        return ozet(n, t)
    if ad == 'cagri':
        a, b = 0, 1
        for _ in range(n + t % 2):
            a, b = b, a + b
        return a
    if ad == 'taban':
        return t * pow(48271, n, 2147483647) % 2147483647
    if ad == 'bit':
        x = t
        for _ in range(n):
            x ^= (x << 13) & 0xffffffff
            x ^= x >> 17
            x ^= (x << 5) & 0xffffffff
        return (x + 2**31) % 2**32 - 2**31
    if ad == 'elek':
        return sum(all(x % i for i in range(2, math.isqrt(x) + 1)) for x in range(t + 2, n))
    if ad == 'matris':
        # Toplamı satır ve sütun toplamlarının iç çarpımına ayır.
        return sum(sum((i*n+k+t) % 7 for i in range(n)) *
                   sum((k*n+j) % 5 for j in range(n)) for k in range(n))
    if ad == 'siralama':
        a = sorted(beklenen('taban', i, t) for i in range(1, n+1))
        return sum(x * (i % 7 + 1) for i, x in enumerate(a))
    if ad == 'arama':
        x, s = t, 0
        a = range(0, 196608, 3)
        for _ in range(n):
            x = (x*73 + 17) % 196608
            s += bisect.bisect_left(a, x)
        return s
    if ad in ('yapi', 'icice'):
        return sum(range(1024)) + 1024 * ((n+1)*t + n*(n+1)//2)
    if ad == 'liste':
        j, s = t, 0
        for _ in range(n):
            s += (j+t) % 197
            j = (j*5 + 1) % 8192
        return s
    if ad == 'karma':
        x, s, tablo = t, 0, {}
        for i in range(n):
            x = (x*73 + 1) % 16384
            j = (x*31 + x//5) % 8192
            while j in tablo and tablo[j] != x:
                j = (j+1) % 8192
            if i < 4096:
                tablo[j] = x
            if tablo.get(j) == x:
                s += j
        return s
    if ad == 'birlestir':
        s = 0
        for i in range(t, t+n):
            m = str(t) + ('kirmizi' if i % 3 else 'mavi')
            s += ord(m[i % len(m)])
        return s
    if ad == 'tarama':
        m = f'12,7,345,82,137,916,45,394,795,441,9,92,4{t},'
        return sum(int(x) for i in range(t, t+n) for x in m[i % 7:].split(',') if x)
    if ad == 'sayi':
        return (2*t + n - 1)*n//2
    if ad == 'json':
        a = json.loads(f'[[18,2],[73,32,7],[[14],23],12,{t}]')

        def agirlik(x, d):
            return x*d if isinstance(x, int) else sum(agirlik(y, d+1) for y in x)
        return sum(agirlik(a, i % 5) for i in range(t, t+n))
    if ad == 'sonuc':
        s = 0
        for i in range(t, t+n):
            x = i % 257
            s += 1 if not x % 3 else 4096 // (x % 5) if x % 5 else -x
        return s
    if ad == 'durum':
        d, s = t % 4, 0
        for i in range(t, t+n):
            b = i % 13
            d = (b, b+3, b*b, b//2)[d] % 4
            s += d
        return s
    if ad == 'kap':
        return (sum(t + (t+i) % 127 for i in range(min(n, 127))) +
                sum(i % 259 for i in range(n-127)))
    if ad == 'kapanis':
        x, s = t, 0
        for _ in range(n):
            x = (37*x + t) % 65521
            s += x
        return s
    if ad == 'kanal':
        return sum(((i+t) % 997) * (1+i % 7) for i in range(n))
    if ad == 'dosya':
        k = 0
        for j in range(8192):
            k = (31*k + 32 + j % 95) % 65521
        c = pow(31, 8192, 65521)
        return sum((k + c*i) % 65521 for i in range(t, t+n))
    raise ValueError(ad)
