"""Sabit tohumlu girdiler ve bağımsız sonuçlar. python3 -B tests/lig217/girdi.py"""
from collections import OrderedDict, deque
import csv
import heapq
import math
import random
import re
import struct
import zlib
from array import array

ISLER = """bagac kara oncelik olay lru bfs yol topo lcs canta huffman
lz4 crc adler sanal ifade sozcuk csv markdown fark arama
bulanik sobel ses fft seyrek lu kume karar parcacik yasam sudoku satranc carp""".split()


def paket(ad, n, beklenen, x=(), y=(), a=(), b=(), z=None):
    tur = 'd' if ad in ('fft', 'lu') else 'i'
    if z is None:
        z = [0]*len(beklenen)
    veriler = [array(tur, iter(v)) for v in (x, y, a, b, z, beklenen)]
    return struct.pack('=8i', n, veriler[0].itemsize, *map(len, veriler)) + b''.join(veriler)


def kara(sira):
    # Nesneli LLRB. Her düğümde siyah yükseklik ve renk kuralını da denetle.
    class Dugum:
        def __init__(self, k):
            self.k = k
            self.kirmizi = True
            self.dal = [None, None]

        def dondur(self, yon):
            t = self.dal[yon]
            self.dal[yon] = t.dal[1-yon]
            t.dal[1-yon] = self
            t.kirmizi, self.kirmizi = self.kirmizi, True
            return t

    def renk(t):
        return t is not None and t.kirmizi

    def ekle(t, k):
        if not t:
            return Dugum(k)
        yon = k > t.k
        t.dal[yon] = ekle(t.dal[yon], k)
        if renk(t.dal[1]) and not renk(t.dal[0]):
            t = t.dondur(1)
        if renk(t.dal[0]) and renk(t.dal[0].dal[0]):
            t = t.dondur(0)
        if all(map(renk, t.dal)):
            for p in (t, *t.dal):
                p.kirmizi = not p.kirmizi
        return t

    def tara(t, d):
        if not t:
            return 0
        l, r = t.dal
        u, v = tara(l, d+1), tara(r, d+1)
        if renk(r) or (renk(t) and renk(l)) or u != v:
            raise ValueError('Kırmızı-siyah değişmezi')
        sonuc[t.k] = 2*d+renk(t)
        return u + (not renk(t))

    sonuc = {}
    kok = None
    for k in sira:
        kok = ekle(kok, k)
        kok.kirmizi = False
    tara(kok, 0)
    return [sonuc[k] for k in sira]


def agac(n):
    y = [0]*n
    sirali = iter(range(0, 2*n, 2))

    def yaz(p):
        if 3*p < n:
            for i in range(3):
                yaz(4*p+1+i)
                y[3*p+i] = next(sirali)
            yaz(4*p+4)
    yaz(0)
    return y


def dinamik(ad, x, y):
    n = len(x)
    satir = list(range(n+1)) if ad == 'fark' else [0]*(n+1)
    for i, u in enumerate(x, 1):
        once = satir
        if ad == 'canta':
            satir = [max(t, once[j-u]+y[i-1]) if j >= u else t
                     for j, t in enumerate(once)]
            continue
        satir = [i if ad == 'fark' else 0]
        for j, v in enumerate(y):
            if ad == 'lcs':
                satir.append(max(satir[-1], once[j+1], once[j]+(u == v)))
            else:
                satir.append(min(satir[-1]+1, once[j+1]+1, once[j]+(u != v)))
    return satir


def metin(ad, n, r):
    if ad == 'lz4':
        x, z = [], []
        for i in range(n//32):
            # 15 harf, 19..49 kopya. Bazı eşleşmeler 255 ek bayt taşır.
            ham = r.choices(range(256), k=15)
            ek = i % 31
            uzun = i % 13 == 0
            x.extend([255, 0, *ham, 15, 0] + [255]*uzun + [ek])
            z.extend((ham*22)[:34+ek+255*uzun])
        x.extend([80, 1, 2, 3, 4, 5])
        z.extend(range(1, 6))
        return paket(ad, len(x), z, x)
    if ad == 'sanal':
        x = r.choices(range(32768), k=n)
        z = [1, 2, 3, 4]
        atla = False
        for kod in x:
            if atla:
                atla = False
                continue
            d = kod//8 % 4
            u, v, t = z[d], z[kod//32 % 4], kod//128
            atla = kod % 8 == 6 and u < v
            z[d] = (t, u+v, u ^ v, 3*u+v, u | v, u//4, u, u+t)[kod % 8] % 65536
        return paket(ad, n, z, x, z=[1, 2, 3, 4])
    if ad in ('adler', 'crc'):
        x = bytes(r.choices(range(256), k=n))
        def isaret(u):
            return u if u < 2**31 else u-2**32
        if ad == 'adler':
            return paket(ad, n, [isaret(zlib.adler32(x))], x)
        tablo = [isaret(zlib.crc32(bytes([i ^ 255])) ^ 0xff000000) for i in range(256)]
        return paket(ad, n, [isaret(zlib.crc32(x))], x, tablo)
    if ad == 'arama':
        x = bytes(r.choices(b'ab', k=n))
        y = b'abababa'
        return paket(ad, n, [m.start() for m in re.finditer(b'(?=abababa)', x)], x, y, [0]*len(y))
    satir = n//32
    z = []
    if ad == 'ifade':
        x = ''
        for i in range(satir):
            a, b, c, d = r.choices(range(100), k=4)
            x += f'{a}*{b}+{c}+{d}*{a}\n'
            z.append(a*(b+d)+c)
    if ad == 'sozcuk':
        x = ''.join(f'alan{i} = (boy + {i*9}) * 13;\n' for i in range(satir))
        for t in re.findall(r'[a-z][a-z0-9]*|[0-9]+|\S', x):
            tur = 1 if t[0].isalpha() else 2 if t.isdigit() else ord(t)
            z.append(tur*256+len(t))
    if ad == 'csv':
        x = ''.join(f'{i},"ad,soyad",,"a""b",son\n' for i in range(satir))
        for kayit in csv.reader(x.splitlines()):
            for alan in kayit:
                z.extend(alan.encode())
                z.append(-1)
            z[-1] = -2
    if ad == 'markdown':
        x = ''.join(('# ' if i % 4 == 0 else '')+f'no {i} *bir* < iki & uc\n' for i in range(satir))
        for s in x.splitlines():
            etiket = 'h1' if s.startswith('# ') else 'p'
            s = s.removeprefix('# ').replace('&', '&amp;').replace('<', '&lt;')
            s = re.sub(r'\*(.*?)\*', r'<em>\1</em>', s)
            z.extend(f'<{etiket}>{s}</{etiket}>\n'.encode())
    return paket(ad, len(x), z, x.encode())


def ornek(ad, boy):
    r = random.Random(217+boy)
    def dizi(n, m=256):
        return r.choices(range(m), k=n)
    n = (256, 2048, 16384)[boy]
    if ad == 'bagac':
        n = 4**(4+boy*2)-1
        x = dizi(n, 2*n)
        return paket(ad, n, [1-i % 2 for i in x], x, agac(n))
    if ad == 'kara':
        x = r.sample(range(n), n)
        return paket(ad, n, kara(x), [0]+x, a=[0]*(3*n+3))
    if ad == 'oncelik':
        x = dizi(n, 100000)
        return paket(ad, n, sorted(x), x, a=[0]*n)
    if ad == 'olay':
        x = r.choices(range(1, 99), k=n)
        q = list(range(256))
        return paket(ad, n, [heapq.heapreplace(q, q[0]+256*t) for t in x], x, a=range(256))
    if ad == 'lru':
        x = r.choices(range(1, 257), k=n)
        q = OrderedDict()
        z = []
        for u in x:
            z.append(int(u in q))
            q[u] = 1
            q.move_to_end(u)
            if len(q) > 128:
                q.popitem(last=False)
        return paket(ad, n, z, x, a=[0]*257, b=[0]*257)
    if ad == 'bfs':
        x = [v for i in range(n) for v in [(i+1) % n, *dizi(3, n)]]
        z = [1]+[0]*(n-1)
        q = deque([0])
        while q:
            u = q.popleft()
            for v in x[4*u:4*u+4]:
                if not z[v]:
                    z[v] = z[u]+1
                    q.append(v)
        return paket(ad, n, z, x, a=[0]*n)
    if ad == 'topo':
        y, x, a = [], [0], [0]*n
        for i in range(n):
            for j in r.sample(range(i+1, n), min(3, n-i-1)):
                a[j] += 1
                y.append(j)
            x.append(len(y))
        z = [i for i, deg in enumerate(a) if not deg]
        say = a.copy()
        for u in z:
            for v in y[x[u]:x[u+1]]:
                say[v] -= 1
                if not say[v]:
                    z.append(v)
        return paket(ad, n, z, x, y, a)
    if ad == 'yol':
        n = (32, 128, 512)[boy]
        x = r.choices(range(1, 200), k=n*n)
        q, z = [(0, 0)], [0]+[999999]*(n-1)
        while q:
            d, u = heapq.heappop(q)
            if d == z[u]:
                for v, w in enumerate(x[u*n:u*n+n]):
                    if d+w < z[v]:
                        z[v] = d+w
                        heapq.heappush(q, (d+w, v))
        return paket(ad, n, z, x, a=[0]*n, z=[0]+[999999]*(n-1))
    if ad in ('lcs', 'canta', 'fark'):
        n = (48, 192, 768)[boy]
        x, y = r.choices(range(1, 17), k=n), dizi(n, 16)
        return paket(ad, n, dinamik(ad, x, y), x, y, z=range(n+1) if ad == 'fark' else None)
    if ad == 'huffman':
        x = sorted(r.choices(range(1, 1000), k=n))
        q, z = x.copy(), []
        while len(q) > 1:
            z.append(heapq.heappop(q)+heapq.heappop(q))
            heapq.heappush(q, z[-1])
        return paket(ad, n, z, x)
    if ad in ISLER[11:21]:
        return metin(ad, n*4, r)
    return sayi(ad, boy, n, r, dizi)


def sayi(ad, boy, n, r, dizi):
    if ad in ('bulanik', 'sobel', 'yasam'):
        n = (32, 128, 384)[boy]
        x = dizi(n*n, 2 if ad == 'yasam' else 256)
        z = [0]*(n*n)
        for i in range(1, n-1):
            for j in range(1, n-1):
                p = i*n+j
                t = [x[p+u*n+v] for u in (-1, 0, 1) for v in (-1, 0, 1)]
                if ad == 'bulanik':
                    z[p] = sum(t)//9
                if ad == 'yasam':
                    z[p] = int(sum(t)-t[4] == 3 or (sum(t) == 3 and t[4]))
                if ad == 'sobel':
                    for maske in ((-1, 0, 1, -2, 0, 2, -1, 0, 1), (-1, -2, -1, 0, 0, 0, 1, 2, 1)):
                        z[p] += abs(sum(u*v for u, v in zip(t, maske)))
        return paket(ad, n, z, x)
    if ad == 'ses':
        n *= 4
        x, y = (r.choices(range(-32768, 32768), k=n) for _ in range(2))
        return paket(ad, n, [max(-32768, min(32767, int((3*u+2*v)/4))) for u, v in zip(x, y)], x, y)
    if ad == 'fft':
        x = dizi(n)
        w = [complex(math.cos(-2*math.pi*i/n), math.sin(-2*math.pi*i/n)) for i in range(n//2)]
        def fft(v):
            if len(v) == 1:
                return v
            a, b = fft(v[::2]), fft(v[1::2])
            t = [p*q for p, q in zip(w[::n//len(v)], b)]
            return [p+s*q for s in (1, -1) for p, q in zip(a, t)]
        def ac(v):
            return [k for c in v for k in (c.real, c.imag)]
        return paket(ad, n, ac(fft(x)), x, ac(w))
    if ad == 'seyrek':
        x, y, a, b, z = [0], [], [], dizi(n), []
        for i in range(n):
            satir = dict(zip(dizi(1+i % 13, n), dizi(1+i % 13)))
            z.append(sum(v*b[j] for j, v in satir.items()))
            y.extend(satir)
            a.extend(satir.values())
            x.append(len(y))
        return paket(ad, n, z, x, y, a, b)
    if ad == 'lu':
        n = (16, 48, 112)[boy]
        m = [[r.random()+n*(i == j) for j in range(n)] for i in range(n)]
        ilk = sum(m, [])
        for i in range(n):
            for j in range(i):
                m[i][j] /= m[j][j]
                for k in range(j+1, n):
                    m[i][k] -= m[i][j]*m[j][k]
        return paket(ad, n, sum(m, []), z=ilk)
    if ad == 'kume':
        x, y = dizi(n, 1000), dizi(n, 1000)
        merkez = list(zip(x, y))[:8]
        ilk = sum(map(list, merkez), [])
        for _ in range(6):
            kumeler = [[] for _ in merkez]
            for i, j in zip(x, y):
                d = [(i-u)**2+(j-v)**2 for u, v in merkez]
                kumeler[d.index(min(d))].append((i, j))
            for k, g in enumerate(kumeler):
                if g:
                    merkez[k] = tuple(sum(v)//len(g) for v in zip(*g))
        return paket(ad, n, sum(map(list, merkez), []), x, y, [0]*24, z=ilk)
    if ad == 'karar':
        x, y, a, b = dizi(8*n), dizi(256, 8), dizi(256), dizi(256, 9)
        z = []
        for i in range(n):
            p = 1
            for _ in range(8):
                p = 2*p+(x[8*i+y[p]] > a[p])
            z.append(b[p-256])
        return paket(ad, n, z, x, y, a, b)
    if ad == 'parcacik':
        ilk = dizi(2*n, 4097)
        hiz = r.choices(range(-200, 201), k=2*n)
        z = []
        for i, (p, v) in enumerate(zip(ilk, hiz)):
            for _ in range(32):
                v -= int(i >= n)
                p += v
                if not 0 <= p <= 4096:
                    p, v = 4096-abs(p % 8192-4096), -v
            z.append(p)
        return paket(ad, n, z, a=hiz[:n], b=hiz[n:], z=ilk)
    if ad == 'sudoku':
        n = (1, 4, 16)[boy]
        soru = '530070000600195000098000060800060003400803001700020006060000280000419005000080079'
        cozum = '534678912672195348198342567859761423426853791713924856961537284287419635345286179'
        z, ilk = [], []
        for _ in range(n):
            bit = [0]+r.sample([1 << i for i in range(1, 10)], 9)
            ilk.extend(bit[int(c)] for c in soru)
            z.extend(bit[int(c)] for c in cozum)
        return paket(ad, n, z, a=[0]*27, z=ilk)
    if ad == 'satranc':
        n = (8, 64, 512)[boy]
        x, z = [], []
        yon = [(0, 1), (0, -1), (1, 0), (-1, 0), (1, 1), (-1, -1), (1, -1), (-1, 1),
               (1, 2), (1, -2), (-1, 2), (-1, -2), (2, 1), (2, -1), (-2, 1), (-2, -1)]
        for _ in range(n):
            tahta = r.choices([0]*10+[-1]*3+[1, 2, 3, 4], k=64)
            for p, tas in enumerate(tahta):
                x.append(tas)
                if p % 8 == 7:
                    x.extend([0]*8)
                if tas <= 0:
                    continue
                for u, v in (yon[8:], yon[4:8], yon[:4], yon[:8])[tas-1]:
                    i, j = divmod(p, 8)
                    for adim in range(1, 2 if tas == 1 else 8):
                        k, l = i+adim*u, j+adim*v
                        if not (0 <= k < 8 and 0 <= l < 8) or tahta[8*k+l] > 0:
                            break
                        z.append((16*i+j)*128+16*k+l)
                        if tahta[8*k+l]:
                            break
            z.append(-1)
        return paket(ad, n, z, x, [16*u+v for u, v in yon])
    if ad == 'carp':
        n = (32, 128, 512)[boy]
        x, y = dizi(n, 10000), dizi(n, 10000)
        def tam(v):
            return sum(u*10000**i for i, u in enumerate(v))
        t, z = tam(x)*tam(y), []
        for _ in range(2*n):
            t, u = divmod(t, 10000)
            z.append(u)
        return paket(ad, n, z, x, y)
    raise ValueError(ad)


if __name__ == '__main__':
    for ad in ISLER:
        print(ad, *(len(ornek(ad, b)) for b in range(3)), flush=True)
