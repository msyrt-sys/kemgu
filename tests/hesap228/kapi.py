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
    def csr(d, satir, sutun):
        s,j,a = [0],[],[]
        for i in range(satir):
            for k in range(sutun):
                x = d[i*sutun+k]
                if x:
                    j.append(k)
                    a.append(x)
            s.append(len(a))
        return s,j,a

    for m,n,p in [(0,0,1),(1,0,3),(1,1,1),(3,7,1),(8,3,5),(16,32,1),(13,21,9)]:
        for olasilik in (0,0.25,0.9):
            a = [r.random() if r.random()<olasilik else 0. for _ in range(m*n)]
            b = [r.random() if r.random()<olasilik else 0. for _ in range(n*p)]
            c = [math.fsum(a[i*n+k]*b[k*p+j] for k in range(n)) for i in range(m) for j in range(p)]
            v.append(("csr_carp",(*csr(a,m,n),n,b,p),c))
            v.append(("csr_iki_carp",(*csr(a,m,n),*csr(b,n,p),p),c))
    for sol in [([],[],[]),([1,1],[0],[3]),([0,2,1],[0],[3]),([0,1],[],[1]),
                ([0,1],[-1],[2]),([0,2],[0,0],[1,2]),([0,1],[1],[1])]:
        v.extend([("csr_carp",(*sol,1,[1],1),1), ("csr_iki_carp",(*sol,[0,1],[0],[1],1),1)])
    v.extend([("csr_carp",([0,1],[0],[1e308],1,[2],1),2),
              ("csr_iki_carp",([0,1],[0],[1],[0,1],[2],[1],1),1)])
    return v, {
        "csr_carp": ("+x*b[h+k]", "-x*b[h+k]"),
        "csr_iki_carp": ("+x*b[r]", "-x*b[r]"),
        "mat_blok_carp": ("s1 = s1+x1*y;", "s1 = s1-x1*y;"),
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

def goruntu():
    r = random.Random(230)
    v = []
    for w,h in [(1,1), (1,4), (4,1), (2,2), (7,9), (17,19), (31,4)]:
        for tepe in (16,256):
            a = [r.randrange(tepe) for _ in range(w*h)]
            def al(x,y):
                return a[min(h-1,max(0,y))*w+min(w-1,max(0,x))]
            komsu = [[al(x+i,y+j) for j in (-1,0,1) for i in (-1,0,1)]
                     for y in range(h) for x in range(w)]
            def egim(k):
                return min(255, sum(abs(sum(x*y for x,y in zip(k,yon))) for yon in
                                    [(-1,0,1,-2,0,2,-1,0,1), (-1,-2,-1,0,0,0,1,2,1)]))
            v.append(("sobel",(a,w,h),[egim(k) for k in komsu]))
            v.append(("bulaniklastir",(a,w,h),[round(sum(k)/9) for k in komsu]))
            en, boy = r.randint(1,30), r.randint(1,23)
            v.append(("olcekle",(a,w,h,en,boy),
                      [al(x*w//en,y*h//boy) for y in range(boy) for x in range(en)]))
            rgb = [r.randrange(256) for _ in range(3*w*h)]
            v.append(("rgb_gri",(rgb,),[(299*x+587*y+114*z+500)//1000
                                        for x,y,z in zip(*[iter(rgb)]*3)]))
    for ad, ek in [("sobel",()),("bulaniklastir",()),("olcekle",(1,1))]:
        v.extend([(ad,([0],2,1,*ek),1),(ad,([-1],1,1,*ek),2)])
    v.extend([("olcekle",([1],1,1,65536,65536),1),("rgb_gri",([1],),1),
              ("rgb_gri",([256,0,1],),2)])
    return v, {"sobel": ("s = x+y;", "s = x;"), "bulaniklastir": ("(s+4)/9", "s/9"),
               "olcekle": ("a[y*w+x]", "a[y*w]"), "rgb_gri": ("299*a[i]", "114*a[i]")}

def ses():
    from fractions import Fraction
    r = random.Random(231)
    v = []
    def doy(x):
        return min(32767,max(-32768,x))
    for n in (0,1,2,4,8,15,33,129,257):
        a = [r.randint(-32768,32767) for _ in range(n)]
        b = [r.randint(-32768,32767) for _ in range(n)]
        v.append(("ses_karistir",(a,b),[doy(x+y) for x,y in zip(a,b)]))
        for k in (1,3,32):
            d = [r.randint(-32768,32767) for _ in range(k)]
            v.append(("ses_suz",(a,d),[doy(int(Fraction(sum(x*y for x,y in zip(a[i::-1],d)),32768)))
                                       for i in range(n)]))
        for g,c in [(48000,44100),(1,3),(5,1),(2147483647,2147483646)]:
            s = []
            for i in range(math.ceil(Fraction(n*c,g))):
                t = Fraction(i*g,c)
                j = int(t)
                s.append(int(a[j]+(t-j)*(a[min(n-1,j+1)]-a[j])))
            v.append(("ses_ornekle",(a,g,c),s))
    v.extend([("ses_karistir",([1],[]),1), ("ses_karistir",([32768],[0]),2),
              ("ses_karistir",([-32768,32767],[-1,1]),[-32768,32767]),
              ("ses_suz",([1],[]),1), ("ses_suz",([1],[-32769]),2),
              ("ses_suz",([-32768]*4,[-32768]*4),[32767]*4),
              ("ses_ornekle",([1],0,1),1), ("ses_ornekle",([1,2],1,2147483647),1),
              ("ses_ornekle",([32768],1,1),2)])
    return v, {"ses_karistir": ("a[i]+b[i]", "a[i]-b[i]"), "ses_suz": ("toplam/32768", "toplam/16384"),
               "ses_ornekle": ("y*r", "x*r")}

def basamak(x):
    if not x:
        return [0]
    d = [1 if x > 0 else -1]
    x = abs(x)
    while x:
        x, kalan = divmod(x, 10**9)
        d.append(kalan)
    return d


def buyuk():
    r = random.Random(232)
    v = []
    cift = [(0,1),(1,-2),(-1,1),(10**9-1,1),(-10**18,10**9+1),
            (10**576-1,10**576-1),(10**1152+1,1-10**1152)]
    for n in (1,9,10,18,60,200,567,576,577,900,1300,2000):
        for m in (1,n,n//2+1,n+1,n-1 or 1):
            cift.append((r.randrange(-10**n,10**n),r.choice((-1,1))*r.randrange(1,10**m)))
    for x,y in cift:
        a,b = basamak(x),basamak(y)
        q = abs(x)//abs(y)
        v.extend([("buyuk_oku",(str(x),),a), ("buyuk_yaz",(a,),str(x)),
                  ("buyuk_topla",(a,b),basamak(x+y)), ("buyuk_carp",(a,b),basamak(x*y)),
                  ("buyuk_bol",(a,b),basamak(-q if x*y < 0 else q))])
    for s in ("", "+", "-", " 1", "12a", "١", "3.5"):
        v.append(("buyuk_oku",(s,),1))
    for s in ("-000", "+0042", "000000001000000000"):
        v.append(("buyuk_oku",(s,),basamak(int(s))))
    for a in ([],[1],[0,1],[2,1],[1,-1],[-1,10**9],[1,2,0]):
        v.append(("buyuk_yaz",(a,),1))
        for ad in ("buyuk_topla","buyuk_carp","buyuk_bol"):
            v.append((ad,(a,[1,1]),1))
    v.append(("buyuk_bol",([0],[0]),2))
    # Bölümün baş basamağı tahmininde düzeltme ve borç zincirleri.
    for _ in range(256):
        y = r.randrange(1,10**r.randint(10,90))
        q = r.randrange(1,10**r.randint(1,90))
        x = q*y + r.choice((-1,0,1,y-1))
        v.append(("buyuk_bol",(basamak(x),basamak(y)),basamak(x//y)))
    return v, {"buyuk_oku": ("x = 10*x+k", "x = 9*x+k"), "buyuk_yaz": ("48+x/bolen", "49+x/bolen"),
               "buyuk_topla": ("buyuk_birlestir(x,y,1),a[0]", "buyuk_birlestir(x,y,1),0-a[0]"),
               "buyuk_carp": ("buyuk_ekle(d,ust,2*h,1)", "buyuk_ekle(d,ust,2*h,0)"),
               "buyuk_bol": ("d[i] = q olarak tam32", "d[i] = (q/2) olarak tam32")}

if __name__ == "__main__":
    moduller = {"fft": donusum, "goruntu": goruntu, "ses": ses, "buyuk_sayi": buyuk, "seyrek": matris}
    secim = set(sys.argv[1:]) - {"--boz"}
    if secim - moduller.keys():
        raise SystemExit(f"Bilinmeyen modül {secim - moduller.keys()}")
    for ad, hazirla in moduller.items():
        if not secim or ad in secim:
            sina(ad, *hazirla(), "--boz" in sys.argv)
