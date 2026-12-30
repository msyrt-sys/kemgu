"""Python kâhinleri. Bütün tohumlar sabit, ölçüm hiçbir zaman kapı eşiği değil."""
import math
import random
import sys

from ortak import sina


def lu(a, n):
    # Gauss elemesi, satırlar liste halinde. Çarpanlarla takasları da karşılaştır.
    satir = [a[i:i+n] for i in range(0, len(a), n)]
    p = []
    for j in range(n):
        k = max(range(j, n), key=lambda i: abs(satir[i][j]))
        p.append(float(k))
        satir[j], satir[k] = satir[k], satir[j]
        for r in satir[j+1:]:
            r[j] /= satir[j][j]
            r[j+1:] = [x-r[j]*y for x, y in zip(r[j+1:], satir[j][j+1:])]
    return sum(satir, []) + p


def matris():
    r = random.Random(228)
    v = []
    for m, n, p in [(1,1,1), (7,23,17), (4,16,8), (3,5,29), (9,4,3)]:
        a = [r.uniform(-2, 2) for _ in range(m*n)]
        b = [r.uniform(-2, 2) for _ in range(n*p)]
        c = [math.fsum(x*y for x, y in zip(a[i:i+n], b[j::p]))
             for i in range(0, m*n, n) for j in range(p)]
        for pay in (False, True):
            v.append(("mat_blok_carp", (a,b,m,n,p,128 if pay else 65536,pay), c))
    for n in (1,2,3,7,12):
        a, l, x, b, f = [], [], [], [], []
        for _ in range(3):
            alt = [[r.randint(2, 5) if i == j else r.randint(-3, 3) if j < i else 0
                    for j in range(n)] for i in range(n)]
            blok = [float(sum(x*y for x,y in zip(s,t))) for s in alt for t in alt]
            hedef = [r.uniform(-1,1) for _ in range(n)]
            a.extend(blok)
            l.extend(sum(alt, []))
            f.extend(lu(blok,n))
            x.extend(hedef)
            b.extend(sum(y*z for y,z in zip(blok[i:i+n],hedef)) for i in range(0,n*n,n))
        for pay in (False, True):
            v.extend([("mat_lu",(a,n,pay),f), ("mat_cholesky",(a,n,pay),list(map(float,l))),
                      ("mat_coz",(a,b,n,pay),x)])
    v.extend([("mat_blok_carp", ([],[],0,1,1,128,False),1),
              ("mat_blok_carp", ([1],[1],1,1,1,127,True),1),
              ("mat_blok_carp", ([1e308],[2],1,1,1,128,False),2),
              ("mat_lu", ([0,1,2,3],2,False),[2.,3.,0.,1.,1.,1.]),
              ("mat_lu", ([1,0],1,True),2), ("mat_lu", ([1],46341,False),1),
              ("mat_cholesky", ([1,0,1,1],2,False),2),
              ("mat_cholesky", ([1,-1],1,True),2),
              ("mat_coz", ([1,2,2,4],[1,2],2,False),2),
              ("mat_coz", ([1],[],1,True),1)])
    return v, {
        "mat_blok_carp": ("s = s+x*y;", "s = s-x*y;"),
        "mat_lu": ("x > y { r = i;", "x < y { r = i;"),
        "mat_cholesky": ("a[h+k] = mat_kok(d);", "a[h+k] = d;"),
        "mat_coz": ("x/a[t+i*n+i]", "x*a[t+i*n+i]"),
    }


def donusum():
    import cmath

    def cift(d):
        return [x for z in d for x in (z.real, z.imag)]

    def dft(d, ters):
        n = len(d)
        us = [cmath.exp((2j if ters else -2j)*math.pi*i/n) for i in range(n)]
        return cift(sum(x*us[i*k % n] for i, x in enumerate(d))/(n if ters else 1)
                    for k in range(n))

    r = random.Random(229)
    v = []
    for n in (1,2,3,4,5,7,8,9,12,16,29,32,63,64,127,257,512,1024):
        a = [complex(r.uniform(-1,1), r.uniform(-1,1)) for _ in range(n)]
        for ters in (False, True):
            v.append(("fft_karmasik", (cift(a),ters),dft(a,ters)))
        d = [z.real for z in a]
        v.append(("fft_gercek", (d,),dft(d,False)))
    v.extend([("fft_karmasik", ([1],False),1), ("fft_gercek", ([],),1),
              ("fft_gercek", ([1e308,1e308],),2), ("fft_gercek", ([0.0]*31,),[0.0]*62)])
    return v, {"fft_gercek": ("dizi_ekle(a,x); dizi_ekle(a,0.0)", "dizi_ekle(a,x); dizi_ekle(a,1.0)"),
               "fft_karmasik": ("c[2*m-j+1] = y", "c[2*m-j+1] = 0.0-y")}

if __name__ == "__main__":
    for ad, hazirla in [("fft", donusum), ("seyrek", matris)]:
        if len(sys.argv) == 1 or ad in sys.argv or sys.argv[1:] == ["--boz"]:
            sina(ad, *hazirla(), "--boz" in sys.argv)
