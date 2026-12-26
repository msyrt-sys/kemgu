"""Üretken sınamanın BİRLEŞİM üreticisi (uretken.py --karma): tipli rastgele program + referans yorumlayıcı.

`uretken.py`nin ilk biçimi tek bir değeri yollardan geçirir. Burada program bir ağaçtır (`N`): kullanıcı tipleri (generic,
kendini `Dizi` üzerinden içeren), işlevler, metotlar, özellikler, modüller, döngüler ve kapanışlar rastgele birleşir. Her düğüm
hem metnini hem anlamını taşır; beklenen çıktı ağaç Python'da yürütülerek bulunur, derleyiciye sorulmaz.

Yürütülen anlam (belgeler/dil/KEMGU_Dil_Tanimi_1.0.md): yapı ve çeşit değerle kopyalanır, `Dizi` başlığı paylaşılır (DT-BEL-001),
kapanış yakaladığını kurulduğu anda kopyalar, argümanlar soldan sağa hesaplanır, tamsayı sarar (DT-CAL-001).

`bozuk=True`: programın rastgele bir yerine tek bir ihlal konur (`Bozuk`); derleyici reddetmek zorundadır."""
from collections import Counter
from pathlib import Path
import random
import re
import struct

import sinirli

TAM = {'tam8': (8, 1), 'tam16': (16, 1), 'tam32': (32, 1), 'tam64': (64, 1),
       'dtam8': (8, 0), 'dtam16': (16, 0), 'dtam32': (32, 0), 'dtam64': (64, 0)}
KES = ('kesirli64', 'kesirli32')
SKALER = (*TAM, *KES, 'metin', 'mantıksal')
AD_HAVUZU = 'al ilk son gor v x y d o a b s u m k f q e r i c'.split()
ADIM_SINIRI, CIKTI_SINIRI = 20000, 400
DUGUM_SINIRI, DEYIM_BUTCESI = 2500, 60     # ifade düğümü: program başına (aşan program atılır), deyim başına (aşınca yaprak)
ACIK = ('yük', 'tekkez_dizi', 'aynı_T', 'görev_işlevde', 'varsayılan_modül', 'kapanış_kapanış', 'hiç_desen', 'işlevli_ref', 'yapı_desen',
        'metot_bağlam', 'alan_bağlam', 'mantıksal_yük', 'turbo_tip', 'desen_tip', 'kapanış_beklenen', 'ad_çakışması',
        'alan_metot_adaş', 'en_küçük', 'ref_kapanış', 'metin_desen', 'iki_tip', 'özyineli_özellik', 'modül_adaş')


class Olmaz(Exception):
    """Bu bağlamda istenen biçim kurulamıyor; çağıran başka biçim dener."""


class Atla(Exception):
    """Program yürütülünce sınırı aşıyor ya da panik veriyor; üretici sonraki tohuma geçer."""


class Don(Exception):
    def __init__(self, v):
        self.v = v


# --- değerler
class Y(dict):
    """Yapı değeri; `ad` bildirimin kimliği."""
    __slots__ = ('ad',)

    def __init__(self, ad, d):
        super().__init__(d)
        self.ad = ad


class C(tuple):
    """Çeşit/seçimlik/sonuç değeri: (varyant, yükler...)"""
    def __new__(cls, ad, v):
        s = super().__new__(cls, v)
        s.ad = ad
        return s


def kopya(v):
    if isinstance(v, Y):
        return Y(v.ad, {a: kopya(x) for a, x in v.items()})
    if isinstance(v, C):
        return C(v.ad, (v[0], *map(kopya, v[1:])))
    return v


def sar(v, t):
    bit, isaret = TAM[t]
    v &= (1 << bit)-1
    return v-(1 << bit) if isaret and v >> (bit-1) else v


def f32(v):
    try:
        return struct.unpack('f', struct.pack('f', v))[0]
    except OverflowError:
        return float('inf') if v > 0 else float('-inf')


def doyur(v, t):
    bit, isaret = TAM[t]
    alt, ust = (-(1 << bit-1), (1 << bit-1)-1) if isaret else (0, (1 << bit)-1)
    return 0 if v != v else ust if v >= ust else alt if v <= alt else int(v)


class Calisma:
    def __init__(self):
        self.cikti, self.adim, self.derin, self.kur = [], 0, 0, {}

    def say(self, n=1):
        self.adim += n
        if self.adim > ADIM_SINIRI or len(self.cikti) > CIKTI_SINIRI:
            raise Atla('uzun')

    def yaz(self, s):
        if isinstance(s, bytes) and len(s) > 2000:
            raise Atla('uzun metin')
        self.cikti.append(s if isinstance(s, bytes) else str(s).encode())


R = Calisma()


# --- ağaç
class N:
    """Düğüm: `p` metin parçaları (tamsayı = çocuk sırası), `k` çocuklar, `f(ortam, k)` anlamı.
    `bag`: tipi ancak bağlamdan belli (yalın literal). `tur`: atama hedefi türü ve kapsama sayımı."""
    __slots__ = ('t', 'p', 'k', 'f', 'bag', 'tur', 'v')

    def __init__(self, t, p, k, f, bag=False, tur='', v=None):
        self.t, self.p, self.k, self.f, self.bag, self.tur, self.v = t, p, k, f, bag, tur, v

    def yaz(self, g=0):
        return ''.join(x if isinstance(x, str) else self.k[x].yaz(g) for x in self.p)

    def ev(self, o):
        return self.f(o, self.k)


class Blok:
    __slots__ = ('d', 'son')

    def __init__(self, d=()):
        self.d, self.son = list(d), False     # son: son deyim `ver` yolunu kapatır, silinemez

    def yaz(self, g=0):
        b = '    '*(g+1)
        return '{'+''.join('\n'+b+s.yaz(g+1) for s in self.d)+'\n'+'    '*g+'}' if self.d else '{ }'

    def ev(self, o):
        for s in self.d:
            R.say()
            s.f(o, s.k)


class V:
    """Bağlama. `ref`: '' değer, 'r' `&T`, 'm' `&değişken T`. `kilit`: atanmaz. `kacmaz`: saklanamaz/döndürülemez kapanış."""
    _n = 0

    def __init__(self, ad, t, ref='', kilit=False, kacmaz=False):
        V._n += 1
        self.ad, self.t, self.ref, self.kilit, self.kacmaz, self.no = ad, t, ref, kilit, kacmaz, V._n
        self.deger = None     # üst düzey `sabit`
        self.zayif = False    # `desen_tip`: desenle bağlanan generic tipli ad


class Bildirim:
    """Üst düzey öğe; adı metinde `\\x01no\\x02` diye durur, dosyasına göre çözülür."""
    def __init__(self, u, tur, ad):
        self.no, self.tur, self.ad, self.dosya = len(u.bil), tur, ad, u.dosya
        self.tps, self.metin, self.sil = [], None, False
        u.bil.append(self)

    @property
    def im(self):
        return f'\x01{self.no}\x02'


class Islev(Bildirim):
    def __init__(self, u, ad, tps, par, ret, sahip=None):
        super().__init__(u, 'işlev' if sahip is None else 'metot', ad)
        self.tps, self.par, self.ret, self.sahip, self.govde, self.etki, self.gorevli = tps, par, ret, sahip, None, False, False

    def cagir(self, a):
        R.say(3)
        R.derin += 1
        if R.derin > 40:
            raise Atla('derin')
        try:
            self.govde.ev({p.no: v for p, v in zip(self.par, a)})
        except Don as d:
            return d.v
        finally:
            R.derin -= 1

    def yaz(self, g=0):
        ref = lambda p: '&değişken ' if p.ref == 'm' else '&' if p.ref else ''
        par = [ref(p)+'kendin' if p.ad == 'kendin' else f'{p.ad}: {ref(p)}{ty(p.t)}' for p in self.par]
        ad = self.ad if self.sahip else self.im
        return (f'işlev {ad}{tpy(self.tps)}({", ".join(par)})'
                + (f' -> {ty(self.ret)}' if self.ret != 'boş' else ''))


def tpy(tps):
    return '<'+', '.join(a+(f': {s.im}' if s else '') for a, s in tps)+'>' if tps else ''


def ty(t):
    """Tip metni (bildirim adları çözülmemiş)."""
    if isinstance(t, str):
        return t
    if t[0] == 'T':
        return t[1]
    if t[0] == 'B':
        return t[1].im+('<'+', '.join(map(ty, t[2]))+'>' if t[2] else '')
    if t[0] == 'İ':
        return f'işlev({", ".join(map(ty, t[1]))}) -> {ty(t[2])}'
    return f'{t[0]}<{", ".join(map(ty, t[1:]))}>'


def ik(t, m):
    """Tip parametrelerini yerine koy."""
    if isinstance(t, str):
        return t
    if t[0] == 'T':
        return m.get(t[1], t)
    if t[0] == 'B':
        return ('B', t[1], tuple(ik(x, m) for x in t[2]))
    if t[0] == 'İ':
        return ('İ', tuple(ik(x, m) for x in t[1]), ik(t[2], m))
    return (t[0], *(ik(x, m) for x in t[1:]))


def birles(d, t, m):
    """Desen tipi `d` (tip parametreli) somut `t` ile birleşir mi; bağlar `m`ye yazılır."""
    if not isinstance(d, str) and d[0] == 'T':
        if d[1] in m:
            return m[d[1]] == t
        m[d[1]] = t
        return True
    if isinstance(d, str) or isinstance(t, str) or d[0] != t[0]:
        return d == t
    if d[0] == 'B':
        return d[1] is t[1] and all(birles(a, b, m) for a, b in zip(d[2], t[2]))
    if d[0] == 'İ':
        return len(d[1]) == len(t[1]) and all(birles(a, b, m) for a, b in zip((*d[1], d[2]), (*t[1], t[2])))
    return all(birles(a, b, m) for a, b in zip(d[1:], t[1:]))


def parcalari(t):
    yield t
    if not isinstance(t, str) and t[0] != 'T':
        for x in (t[2] if t[0] == 'B' else (*t[1], t[2]) if t[0] == 'İ' else t[1:]):
            yield from parcalari(x)


def iceren(t, kos):
    """`t` ya da (kullanıcı tipinde) alanları/yükleri içinde koşulu sağlayan tip var mı."""
    gorulen = set()

    def yur(x):
        if kos(x):
            return True
        if isinstance(x, str) or x[0] == 'T':
            return False
        if x[0] == 'B':
            if x in gorulen:
                return False
            gorulen.add(x)
            m = {a: b for (a, _), b in zip(x[1].tps, x[2])}
            return any(yur(ik(y, m)) for y in x[1].icler())
        return any(yur(y) for y in ((*x[1], x[2]) if x[0] == 'İ' else x[1:]))
    return yur(t)


islevli = lambda t: iceren(t, lambda x: x[0] == 'İ')
opak = lambda t: any(x[0] == 'T' for x in parcalari(t))


class Tip(Bildirim):
    """Yapı (`alan`: [(ad, tip)]) ya da çeşit (`var`: [(ad, [tip])])."""
    def icler(self):
        return [t for _, t in self.alan] if self.tur == 'yapı' else [t for _, y in self.var for t in y]

    def yaz(self, g=0):
        if self.tur == 'yapı':
            return f'yapı {self.im}{tpy(self.tps)} {{ '+' '.join(f'{"genel " if self.dosya else ""}{a}: {ty(t)};' for a, t in self.alan)+' }'
        return f'çeşit {self.im}{tpy(self.tps)} {{ '+', '.join(a+('('+', '.join(map(ty, y))+')' if y else '') for a, y in self.var)+' }'


class Baglam:
    """Gövdesi üretilen işlev ya da kapanış."""
    def __init__(self, ret, tps=(), lam=False, etki=None):
        self.ret, self.tps, self.lam, self.isl = ret, dict(tps), lam, etki


class Uretici:
    def __init__(self, tohum, bozuk=False, kacin=()):
        self.r = random.Random(f'karma{tohum}')
        self.bil, self.dosya, self.kap, self.n, self.yazicilar, self.genel_ad = [], 0, [], 0, {}, 0
        self.bag = Baglam('boş')
        self.say = Counter()      # kapsama: (ebeveyn, çocuk) biçim çiftleri
        self.yigin = ['main']
        self.kacin = kacin        # açık kusurların biçimleri (kapıda üretilmez)
        self.bozuk, self.bozuk_yeri = None, self.r.randrange(1, 26) if bozuk else 0
        self.kd = 0      # kapanış derinliği
        self.serbest = False      # `kapanış_beklenen`: işlev tipli değer yalnız annotasyonsuz bağlamada çağrıdan gelir
        self.dugum, self.butce = 0, DEYIM_BUTCESI
        self.mantiksiz = 'mantıksal_yük' in kacin and self.r.random() < .5
        self.yuksuz = 'mantıksal_yük' in kacin and not self.mantiksiz
        self.turbo = {}
        self.gorevde = self.saf = self.versiz = False   # versiz: açık lineer değer varken erken `ver` sızıntıdır
        self.kisitli = False      # saklanabilir kapanış gövdesi: yalnız skaler yakalar
        self.kur()

    # --- yardımcılar
    def gorur(self, dosya):
        """Üretilen dosya `dosya`nın öğelerini içe aktarabilir mi (ana 0 hepsini, modül 2 modül 1'i)."""
        return dosya == self.dosya or self.dosya == 0 or 0 < dosya < self.dosya

    def sans(self, p):
        return self.r.random() < p

    def isaret(self, ad):
        self.say[self.yigin[-1], ad] += 1

    def ad(self, on='d'):
        self.n += 1
        if on == 'd' and self.kap:
            if self.sans(.35):
                a = self.r.choice(AD_HAVUZU)
                if all(v.ad != a for v in self.kap[-1]) and (self.sans(.3) or all(v.ad != a for k in self.kap for v in k)):
                    return a
        return f'{on}{self.n}'

    def gorunen(self, kos=lambda v: True):
        gor, r = set(), []
        for k in reversed(self.kap):
            for v in reversed(k):
                if v.ad not in gor:
                    gor.add(v.ad)
                    if (not self.kisitli or v in self.kisit_ic or (v.t in TAM or v.t in KES or v.t == 'mantıksal') and not v.ref) and kos(v):
                        r.append(v)
        return r

    def ekle(self, v):
        self.kap[-1].append(v)
        if self.kisitli:
            self.kisit_ic.add(v)
        return v

    # --- tipler
    def skaler(self):
        return self.r.choice([*TAM, 'tam64', 'dtam32', 'dtam8', 'tam32', 'metin', 'metin', 'metin', 'mantıksal', 'kesirli64', 'kesirli32'])

    def tip(self, d=0, islev=True):
        r = self.r
        tp = [('T', a) for a in self.bag.tps]
        if tp and self.sans(.3):
            return r.choice(tp)
        if d >= 3 or self.sans(.3):
            return self.skaler()
        kul = [b for b in self.bil if isinstance(b, Tip) and self.gorur(b.dosya) and hasattr(b, 'hazir')]
        k = r.randrange(12)
        if k < 6 and kul:
            b = r.choice(kul)
            if not all(s is None for _, s in b.tps):
                return self.skaler()
            t = ('B', b, tuple(self.targ(d+1, islev) for _ in b.tps))
            # `turbo_tip`: modüldeki generic yöntemden kurulan `Y<T>` örneği IR'de bildirilmez
            return self.skaler() if 'turbo_tip' in self.kacin and self.dosya and self.bag.isl and b.tps and opak(t) else t
        if k < 8:
            return ('Dizi', self.tip(d+1, islev))
        if k == 8:
            return ('seçimlik', self.tip(d+1, islev))
        if k == 9:
            return ('sonuç', self.tip(d+1, islev), self.r.choice(['metin', 'tam32', self.tip(d+1, islev)]))
        if k == 10 and islev:
            return self.islev_tipi()
        return ('Dizi', self.skaler())

    def targ(self, d, islev=False):
        """Generic tipin argümanı."""
        t = self.tip(d, islev)
        return 'tam8' if t == 'mantıksal' and self.mantiksiz else t

    def yukte_t(self, t):
        """`mantıksal_yük`: seçimlik/sonuç yükünde tip parametresi."""
        return self.yuksuz and any(x[0] in ('seçimlik', 'sonuç') and opak(x) for x in parcalari(t))

    def islev_tipi(self):
        return ('İ', tuple(self.skaler() for _ in range(self.r.randrange(3))), self.skaler() if self.sans(.7) else self.tip(2, False))

    # --- literaller
    def sayi(self, t):
        bit, isaret = TAM[t]
        alt, ust = (-(1 << bit-1), (1 << bit-1)-1) if isaret else (0, (1 << min(bit, 63))-1)
        v = self.r.choice([alt+1, alt+(t == 'tam32' and 'en_küçük' in self.kacin), ust, ust-1, 0, 1, 2, self.r.randint(-9 if isaret else 0, 9), self.r.randint(alt, ust)])
        if v < 0:
            s = f'(-{-v})'
        else:
            s = self.r.choice([str(v)]*4+[hex(v), f'{v:_}', bin(v) if v < 256 else str(v)])
        return N(t, [s], [], lambda o, k: v, True, 'sayı')

    def lit(self, t, d=2):
        """Bağlamı bildirilen tip olan literal."""
        r = self.r
        if t in TAM:
            return self.sayi(t)
        if t == 'metin':
            s = ''.join(r.choice('abçdeğ xyzİş0159') for _ in range(r.choice([0, 1, 2, 5, 12])))
            return N(t, [f'"{s}"'], [], lambda o, k: s.encode(), False, 'metin')
        if t == 'mantıksal':
            b = self.sans(.5)
            return N(t, ['doğru' if b else 'yanlış'], [], lambda o, k: b, False, 'mantıksal')
        if t in KES:
            v = r.choice([r.randint(-4000, 4000)/8, 0.0, 1.5, 0.1, 1e18])
            w = f32(v) if t == 'kesirli32' else v
            return N(t, [f'{v}' if v >= 0 else f'(-{-v})'], [], lambda o, k: w, True, 'kesir')
        if t[0] == 'T':
            raise Olmaz
        if t[0] == 'İ':
            return self.kapanis(t, d)
        al = lambda x: self.ifade(x, d-1)

        def yuk(x):
            n = al(x)
            if self.saf and 'yük' in self.kacin and any(y[0] == 'Dizi' for y in parcalari(x)):
                raise Olmaz
            return self.tipli(n) if n.bag and n.tur not in ('sayı', 'kesir') and 'yük' in self.kacin and not self.saf else n
        if t[0] == 'Dizi':
            k = [al(t[1]) for _ in range(r.randrange(4) if d > 0 else 0)]
            return N(t, ['[', *self.arali(len(k)), ']'], k, lambda o, k: [kopya(x.ev(o)) for x in k], True, 'dizi')
        if t[0] == 'seçimlik':
            if d <= 0 or self.sans(.25):
                return N(t, ['hiç'], [], lambda o, k: C('seçimlik', ('hiç',)), True, 'hiç')
            return N(t, ['değer(', 0, ')'], [yuk(t[1])], lambda o, k: C('seçimlik', ('değer', kopya(k[0].ev(o)))), True, 'değer')
        if t[0] == 'sonuç':
            ad, x = ('hata', t[2]) if self.sans(.3) else ('tamam', t[1])
            return N(t, [ad, '(', 0, ')'], [yuk(x)], lambda o, k: C('sonuç', (ad, kopya(k[0].ev(o)))), True, ad)
        b, m = t[1], {a: x for (a, _), x in zip(t[1].tps, t[2])}
        if b.tur == 'yapı':
            alan = [(a, ik(x, m)) for a, x in b.alan]
            if self.sans(.3):
                r.shuffle(alan)
            p = [f'{b.im} {{ ']
            for i, (a, _) in enumerate(alan):
                p += [f'{", " if i else ""}{a}: ', i]
            adlar = [a for a, _ in alan]
            return N(t, [*p, ' }'], [al(x) for _, x in alan], lambda o, k: Y(b.no, {a: kopya(x.ev(o)) for a, x in zip(adlar, k)}), bool(t[2]), 'yapı')
        sira = r.sample(b.var, len(b.var))
        a, ic = next((x for x in sira if d > 0 or all(isinstance(y, str) for y in x[1])), sira[0])
        k = [yuk(ik(x, m)) for x in ic]
        return N(t, [f'{b.im}::{a}', *(['(', *self.arali(len(k)), ')'] if k else [])], k,
                 lambda o, k: C(b.no, (a, *[kopya(x.ev(o)) for x in k])), bool(t[2]), 'varyant')

    @staticmethod
    def arali(n, i0=0):
        r = []
        for i in range(n):
            r += [', ', i0+i] if i else [i0]
        return r

    # --- ifadeler
    def ifade(self, t, d=2, bag=True):
        for _ in range(8):
            try:
                n = self.ifade1(t, d)
                break
            except Olmaz:
                d -= 1
        else:
            n = self.degisken_oku(t) or self.lit(t, 0)
        self.isaret(n.tur)
        return n if bag or not n.bag else self.tipli(n)

    def ic(self, ad, f):
        """`ad` biçiminin çocuklarını üretirken ebeveyni kapsama için tut."""
        self.yigin.append(ad)
        try:
            return f()
        finally:
            self.yigin.pop()

    def turbo_tip(self, t):
        """`turbo_tip`: generic yapı/çeşit örneği yalnız `f::<…>` argümanında geçerse IR'de bildirilmez; tip ayrıca anılır."""
        if 'ad_çakışması' in self.kacin and self.bag.tps and any(x[0] in ('seçimlik', 'sonuç') and any(y[0] in ('İ', 'seçimlik', 'sonuç') or y[0] == 'B' and y[1].tur == 'çeşit' for y in x[1:]) for x in parcalari(t)):
            raise Olmaz
        if 'turbo_tip' in self.kacin and any(x[0] == 'B' and x[2] for x in parcalari(t)):
            if opak(t) or self.dosya:
                raise Olmaz
            self.turbo[t] = 1

    def tipli(self, n):
        self.turbo_tip(n.t)
        return N(n.t, [f'{self.kimlik.im}::<{ty(n.t)}>(', 0, ')'], [n], lambda o, k: kopya(k[0].ev(o)), False, 'kimlik')

    def oku(self, v):
        if v.ref:
            return N(v.t, [f'(*{v.ad})'], [], self.f_ad(v), False, '*ad', v)
        return self.yol_kok(v)

    def degisken_oku(self, t, kacan=True):
        a = self.gorunen(lambda v: v.t == t and not (kacan and v.kacmaz) and not (v.ref and 'işlevli_ref' in self.kacin and islevli(t)))
        return self.oku(self.r.choice(a)) if a else None

    def ifade1(self, t, d):
        r = self.r
        self.dugum += 1
        if self.dugum > DUGUM_SINIRI:
            raise Atla('büyük program')
        if self.dugum > self.butce:
            d = 0
        if self.saf:
            return self.lit(t, d)
        serbest, self.serbest = self.serbest, False
        if d <= 0 or t[0] == 'İ' and not serbest and 'kapanış_beklenen' in self.kacin:
            return self.sans(.7) and self.degisken_oku(t) or self.lit(t, 0)
        c = [(3, 'ad'), (3, 'lit'), (3, 'çağrı'), (2, 'alan'), (1, 'metot'), (1, 'goz'), (1, 'kap'), (1, 'seç')]
        if t in TAM or t in KES or t in ('metin', 'mantıksal'):
            c += [(6, 'işlem')]
        k = r.choices([x for _, x in c], [w for w, _ in c])[0]
        if k == 'ad':
            n = self.degisken_oku(t)
            if n:
                return n
            k = 'lit'
        return self.ic(k, lambda: getattr(self, 'i_'+{'çağrı': 'cagri', 'işlem': 'islem', 'seç': 'sec'}.get(k, k))(t, d))

    def i_lit(self, t, d):
        return self.lit(t, d)

    def i_sec(self, t, d):
        a = [self.ifade('mantıksal', d-1), self.ifade(t, d-1, False), self.ifade(t, d-1, False)]
        return N(t, [f'{self.secen.im}(', 0, ', ', 1, ', ', 2, ')'], a,
                 lambda o, k: (lambda x: x[1] if x[0] else x[2])([kopya(x.ev(o)) for x in k]), False, 'seç')

    def i_islem(self, t, d):
        r = self.r
        al = lambda x, b=True: self.ifade(x, d-1, b)
        if t in TAM:
            bit = TAM[t][0]
            k = r.randrange(9)
            if k < 4:
                op = r.choice('+-*+-*/%&|^')
                a, b = al(t, False), al(t, r.random() < .8)
                if op in '/%':
                    b = N(t, ['(', 0, ' | 1)'], [al(t, False)], lambda o, k: k[0].ev(o) | 1, False, '|')

                def f(o, k):
                    x, y = k[0].ev(o), k[1].ev(o)
                    if op in '/%':
                        if y == 0:
                            raise Atla('sıfıra bölme')
                        q = abs(x)//abs(y)*(1 if (x < 0) == (y < 0) else -1)
                        return sar(q if op == '/' else x-q*y, t)
                    return sar({'+': x+y, '-': x-y, '*': x*y, '&': x & y, '|': x | y, '^': x ^ y}[op], t)
                return N(t, ['(', 0, f' {op} ', 1, ')'], [a, b], f, False, op)
            if k == 4:
                op = r.choice(['<<', '>>'])
                n = r.randrange(bit)
                b = self.sans(.5)
                m = N(t, [str(n)], [], lambda o, k: n, True, 'sayı') if b else \
                    N(t, ['(', 0, f' & {bit-1})'], [al(t, False)], lambda o, k: k[0].ev(o) & (bit-1), False, '&')
                return N(t, ['(', 0, f' {op} ', 1, ')'], [al(t, False), m],
                         lambda o, k: (lambda x, y: sar(x << y if op == '<<' else x >> y, t))(k[0].ev(o), k[1].ev(o)), False, op)
            if k == 5:
                op = r.choice('-~')
                return N(t, [f'({op}', 0, ')'], [al(t, False)], lambda o, k: sar(-k[0].ev(o) if op == '-' else ~k[0].ev(o), t), False, 'tekli'+op)
            if k == 6 and t == 'tam32':
                if self.sans(.5):
                    return N(t, ['metin_uzunluk(', 0, ')'], [al('metin')], lambda o, k: len(k[0].ev(o)), False, 'uzunluk')
                return N(t, ['dizi_boyut(', 0, ')'], [al(('Dizi', self.tip(1, False)), False)], lambda o, k: len(k[0].ev(o)), False, 'boyut')
            if k == 7 and bit > 16 or k == 8 and bit >= 32:
                s = r.choice(KES)
                return N(t, ['(', 0, f' olarak {t})'], [al(s, False)], lambda o, k: doyur(k[0].ev(o), t), False, 'olarak')
            s = r.choice([x for x in TAM if x != t and not (TAM[x][0] == 64 and bit <= 16)])
            return N(t, ['(', 0, f' olarak {t})'], [al(s, False)], lambda o, k: sar(k[0].ev(o), t), False, 'olarak')
        if t in KES:
            k = r.randrange(5)
            y = f32 if t == 'kesirli32' else (lambda x: x)
            if k < 3:
                op = r.choice('+-*')
                return N(t, ['(', 0, f' {op} ', 1, ')'], [al(t, False), al(t)], lambda o, k: (lambda a, b: y(a+b if op == '+' else a-b if op == '-' else a*b))(k[0].ev(o), k[1].ev(o)), False, 'k'+op)
            if k == 3:
                return N(t, ['(-', 0, ')'], [al(t, False)], lambda o, k: -k[0].ev(o), False, 'tekli-')
            s = r.choice([x for x in TAM if TAM[x][0] <= 32]+(['kesirli32'] if t == 'kesirli64' else []))
            return N(t, ['(', 0, f' olarak {t})'], [al(s, False)], lambda o, k: y(float(k[0].ev(o))), False, 'olarak')
        if t == 'metin':
            k = r.randrange(5)
            if k < 2:
                return N(t, ['metin_birlestir(', 0, ', ', 1, ')'], [al(t), al(t)], lambda o, k: k[0].ev(o)+k[1].ev(o), False, 'birleştir')
            if k == 2:
                return N(t, ['tam_metin(', 0, ')'], [al('tam64')], lambda o, k: str(k[0].ev(o)).encode(), False, 'tam_metin')
            if k == 3:   # 0 ≤ baş; kesme bayt düzeyinde
                a, b = r.randrange(4), r.randrange(5)

                def kes(o, k):
                    s = k[0].ev(o)
                    if a > len(s):
                        raise Atla('metin_kes sınırı')
                    return s[a:a+b]
                return N(t, ['metin_kes(', 0, f', {a}, {b})'], [al(t)], kes, False, 'kes')
            return N(t, ['metin_buyuk_ascii(', 0, ')'], [al(t)], lambda o, k: k[0].ev(o).upper(), False, 'büyük')
        k = r.randrange(6)
        if k < 3:
            s = r.choice([*TAM, *KES, 'metin', 'mantıksal'])
            op = r.choice(['==', '!='] if s in ('metin', 'mantıksal') else ['==', '!=', '<', '>', '<=', '>='])

            def kar(o, k):
                a, b = k[0].ev(o), k[1].ev(o)
                if a != a or b != b:
                    raise Atla('NaN karşılaştırması')   # açık: G140
                return {'==': a == b, '!=': a != b, '<': a < b, '>': a > b, '<=': a <= b, '>=': a >= b}[op]
            return N(t, ['(', 0, f' {op} ', 1, ')'], [al(s, False), al(s)], kar, False, op)
        if k == 3:
            return N(t, ['(değil ', 0, ')'], [al(t)], lambda o, k: not k[0].ev(o), False, 'değil')
        if k == 4:
            f = r.choice(['metin_baslar', 'metin_icerir', 'metin_biter'])
            return N(t, [f+'(', 0, ', ', 1, ')'], [al('metin'), al('metin')], lambda o, k: (lambda a, b: a.startswith(b) if f == 'metin_baslar' else a.endswith(b) if f == 'metin_biter' else b in a)(k[0].ev(o), k[1].ev(o)), False, f)
        ve = self.sans(.5)
        return N(t, ['(', 0, ' ve ' if ve else ' veya ', 1, ')'], [al(t), al(t)],
                 (lambda o, k: k[0].ev(o) and k[1].ev(o)) if ve else (lambda o, k: k[0].ev(o) or k[1].ev(o)), False, 've/veya')

    def alan_oku(self, n, a, t):
        # `n` bir bağlama yoluysa yaprağa kadar başvuru: kopyasız
        return N(t, [0, '.'+a], [n], lambda o, k: k[0].ev(o)[a], False, 'alan')

    def yol_kok(self, v):
        """Yol kökü: başvuruda `*` yazılmaz."""
        return N(v.t, [v.ad], [], self.f_ad(v), False, 'ad', v)

    @staticmethod
    def f_ad(v):
        return (lambda o, k: v.deger()) if v.deger is not None else (lambda o, k: o[v.no])

    def i_alan(self, t, d):
        """İçinde `t` tipli alan bulunan bir yapıdan okuma (yerel yol ya da çağrı sonucu)."""
        aday = []
        for v in self.gorunen(lambda v: v.t[0] == 'B' and v.t[1].tur == 'yapı'):
            aday += [(v, y) for y in self.alan_yollari(v.t, t)]
        if aday and self.sans(.8):
            v, y = self.r.choice(aday)
            n = self.yol_kok(v)
        else:
            kul = [b for b in self.bil if isinstance(b, Tip) and b.tur == 'yapı' and hasattr(b, 'hazir') and self.gorur(b.dosya)]
            self.r.shuffle(kul)
            for b in kul:
                for a, at in b.alan:
                    m = {}
                    if birles(at, t, m):
                        if self.mantiksiz and 'mantıksal' in m.values():
                            continue
                        s = ('B', b, tuple(m.get(x) or self.targ(2) for x, _ in b.tps))
                        n = self.ifade(s, d-1, False)
                        if n.tur == 'yapı':
                            n = self.tipli(n)
                        return self.alan_oku(n, a, t)
            raise Olmaz
        for a, at in y:
            n = self.alan_oku(n, a, at)
        return n

    def alan_yollari(self, s, t, d=3):
        if s[0] != 'B' or s[1].tur != 'yapı' or d == 0:
            return
        m = {a: x for (a, _), x in zip(s[1].tps, s[2])}
        for a, x in s[1].alan:
            x = ik(x, m)
            if x == t:
                yield [(a, x)]
            for y in self.alan_yollari(x, t, d-1):
                yield [(a, x), *y]

    def i_goz(self, t, d):
        """Sınırı denetleyen okuma: `goz(d, i, yoksa)`."""
        a = [self.ifade(('Dizi', t), d-1, False), self.ifade('tam32', d-1), self.ifade(t, d-1, False)]
        return N(t, [f'{self.goz.im}(', 0, ', ', 1, ', ', 2, ')'], a,
                 lambda o, k: (lambda x, i, y: kopya(x[i]) if 0 <= i < len(x) else y)(k[0].ev(o), k[1].ev(o), kopya(k[2].ev(o))), False, 'goz')

    def i_kap(self, t, d):
        """Görünen bir kapanışı ya da yapı alanındaki kapanışı çağır."""
        if t[0] == 'İ' and 'kapanış_kapanış' in self.kacin:
            raise Olmaz
        a = self.gorunen(lambda v: v.t[0] == 'İ' and v.t[2] == t)
        if a:
            f = self.yol_kok(v := self.r.choice(a))
            par = v.t[1]
        else:
            par = tuple(self.skaler() for _ in range(self.r.randrange(3)))
            f = self.i_alan(('İ', par, t), 0)
        return self.kap_cagir(f, par, t, d)

    def kap_cagir(self, f, par, t, d):
        return N(t, [0, '(', *self.arali(len(par), 1), ')'], [f, *[self.ifade(p, d-1) for p in par]],
                 lambda o, k: (lambda g, a: g(a))(k[0].ev(o), [kopya(x.ev(o)) for x in k[1:]]), False, 'kapanış çağrısı')

    def saglar(self, t, oz):
        """`t` tipi `oz` özelliğini uyguluyor mu."""
        if oz is None:
            return True
        if t[0] == 'T':
            return self.bag.tps.get(t[1]) is oz
        return t[0] == 'B' and (t[1].no, oz.no) in self.uygun and self.gorur(self.uygun[t[1].no, oz.no].dosya)

    def i_cagri(self, t, d):
        aday = [b for b in self.bil if b.tur == 'işlev' and b.govde is not None and self.gorur(b.dosya) and not (self.gorevde and b.etki)]
        self.r.shuffle(aday)
        for b in aday:
            m = {}
            if birles(b.ret, t, m):
                try:
                    return self.cagri(b, t, m, d)
                except Olmaz:
                    pass
        raise Olmaz

    def cagri(self, b, t, m, d):
        for a, oz in b.tps:
            if a not in m:
                if oz is None:
                    m[a] = self.targ(2)
                else:
                    s = [('B', x, tuple(self.targ(3) for _ in x.tps)) for x in self.bil if (x.no, oz.no) in self.uygun]
                    s = [x for x in s if self.saglar(x, oz)]+[('T', x) for x, y in self.bag.tps.items() if y is oz]
                    if not s:
                        raise Olmaz
                    m[a] = self.r.choice(s)
            elif not self.saglar(m[a], oz):
                raise Olmaz
        if self.mantiksiz and any(m[a] == 'mantıksal' for a, _ in b.tps):
            raise Olmaz
        cikar = {p[1] for v in b.par if not v.ref and v.t[0] != 'İ' for p in parcalari(v.t) if p[0] == 'T'}
        acik = bool(b.tps) and (not all(a in cikar for a, _ in b.tps) or self.sans(.4))
        self.gorev_cifti(b, m)
        k, p = self.argumanlar(b.par, m, d, acik or not b.tps)
        for x in m.values():
            self.turbo_tip(x)
        bas = b.im+('::<'+', '.join(ty(m[a]) for a, _ in b.tps)+'>' if acik else '')
        self.bulas(b)
        return N(t, [bas+'(', *p, ')'], k, lambda o, k: b.cagir([self.argdeg(v, x, o) for v, x in zip(b.par, k)]), False, 'çağrı')

    def gorev_cifti(self, b, m):
        dizili = lambda t: t is not None and iceren(ik(t, m), lambda x: x[0] in ('Dizi', 'T'))
        if 'işlevli_ref' in self.kacin and any(v.ref for v in b.par) and islevli(ik(b.ret, m)):
            raise Olmaz
        if 'ref_kapanış' in self.kacin and any(v.ref == 'm' for v in b.par) and any(v.t is not None and islevli(ik(v.t, m)) for v in b.par):
            raise Olmaz
        if 'özyineli_özellik' in self.kacin and any(self.bag.tps.values()) and any(x for _, x in b.tps):
            raise Olmaz
        if 'iki_tip' in self.kacin and len(b.tps) > 1 and any(v.t is not None and v.t[0] == 'İ' for v in b.par) and any(
                v.t is not None and iceren(v.t, lambda x: x[0] in ('Dizi', 'seçimlik', 'sonuç')) for v in b.par):
            raise Olmaz
        if b.gorevli and sum(dizili(v.t if v.t is not None else ('T', '')) for v in b.par) > 1:
            raise Olmaz

    def bulas(self, b):
        if self.bag.isl:
            self.bag.isl.etki |= b.etki
            self.bag.isl.gorevli |= b.gorevli

    @staticmethod
    def argdeg(v, x, o):
        return x.ev(o) if v.ref else kopya(x.ev(o))

    def argumanlar(self, par, m, d, bag, i0=0):
        k, kul = [], set()
        for v in par:
            t = ik(v.t, m)
            if v.ref:
                aday = self.gorunen(lambda x: x.t == t and x.no not in kul and (v.ref == 'r' or not x.kilit and x.ref != 'r') and not (x.kacmaz and v.ref == 'm') and not x.zayif)
                if not aday:
                    raise Olmaz
                x = self.r.choice(aday)
                kul.add(x.no)
                bas = '' if x.ref else '&değişken ' if v.ref == 'm' else '&'
                if x.ref == 'm' and v.ref == 'r':
                    raise Olmaz
                k.append(N(t, [bas+x.ad], [], lambda o, k, x=x: o[x.no] if x.deger is None else x.deger(), False, '&ad'))
            elif v.t[0] == 'İ' and self.sans(.7):
                k.append(self.gecici_kapanis(t, d-1))
            else:
                k.append(self.ifade(t, d-1, bag))
        return k, self.arali(len(k), i0)

    def i_metot(self, t, d):
        aday = []
        for b in self.bil:
            if b.tur == 'metot' and b.govde is not None and self.gorur(b.uyg.dosya) and not (self.gorevde and b.etki):
                m = {}
                if birles(b.ret, t, m):
                    aday.append((b, m))
        for a, oz in self.bag.tps.items():
            if oz:
                aday += [(b, {'': ('T', a)}) for b in oz.met if b.ret == t]
        for (tn, on), u in self.uygun.items():   # yazılmayan yöntemin varsayılan gövdesi
            if self.gorur(u.dosya):
                aday += [(b, {'': ('B', u.tip, tuple(self.targ(3) for _ in u.tip.tps))}) for b in u.oz.met
                         if b.ret == t and b.govde is not None and (tn, b.ad) not in self.uygun_met and not (self.gorevde and b.etki)]
        self.r.shuffle(aday)
        for b, m in aday:
            try:
                return self.metot(b, t, m, d)
            except Olmaz:
                pass
        raise Olmaz

    def metot(self, b, t, m, d):
        ben = b.par[0]
        if '' in m:
            s, m = m[''], {}
        else:
            m = {a: m.get(a) or self.targ(2) for a, _ in b.sahip[1].tps}
            if self.mantiksiz and 'mantıksal' in m.values():
                raise Olmaz
            s = ik(b.sahip, m)
        if ben.ref == 'm':
            aday = self.gorunen(lambda x: x.t == s and not x.kilit and x.ref != 'r')
            if not aday:
                raise Olmaz
            al = self.yol_kok(self.r.choice(aday))
        else:
            aday = self.gorunen(lambda x: x.t == s)
            al = self.yol_kok(self.r.choice(aday)) if aday and (s[0] == 'T' or self.sans(.7)) else self.ifade(s, d-1, False)
            if al.tur == '*ad':
                raise Olmaz
            if al.tur == 'yapı':
                al = self.tipli(al)
        self.gorev_cifti(b, m)
        k, p = self.argumanlar(b.par[1:], m, d, not m and (al.tur == 'ad' and not al.v.zayif and s[0] == 'B' and s[1].tur == 'yapı' or 'metot_bağlam' not in self.kacin), 1)
        self.bulas(b)

        def f(o, k):
            x = k[0].ev(o)
            x = x if ben.ref else kopya(x)
            g = b
            if b.oz:
                g = self.uygun_met.get((x.ad, b.ad)) or b
            return g.cagir([x, *[self.argdeg(v, y, o) for v, y in zip(b.par[1:], k[1:])]])
        return N(t, [0, f'.{b.ad}(', *p, ')'], [al, *k], f, False, 'metot', b)

    # --- kapanış
    def gecici_kapanis(self, t, d):
        """Doğrudan argüman: her şeyi yakalayabilir."""
        a = self.gorunen(lambda v: v.t == t)
        if a and self.sans(.4):
            return self.yol_kok(self.r.choice(a))
        return self.kapanis(t, d, True)

    def kapanis(self, t, d, gecici=False):
        if self.kisitli:
            gecici = False
        if not gecici and self.sans(.2):
            a = [b for b in self.bil if b.tur == 'işlev' and b.govde is not None and not b.tps and not b.etki and self.gorur(b.dosya)
                 and b.ret == t[2] and tuple(p.t for p in b.par) == t[1] and not any(p.ref for p in b.par)]
            if a:
                b = self.r.choice(a)
                return N(t, [b.im], [], lambda o, k: b.cagir, False, 'işlev adı')
        eski = self.kap, self.bag, self.kisitli, getattr(self, 'kisit_ic', None), self.versiz
        ust, kd = Baglam(t[2], self.bag.tps.items(), True, self.bag.isl), self.kd
        try:
            self.kap = [[v for v in self.gorunen() if not v.ref and not ('ref_kapanış' in self.kacin and v.t[0] != 'İ' and islevli(v.t))], []]
            self.kap[0].reverse()
            self.bag = ust
            self.versiz = False
            if not gecici:
                self.kisitli, self.kisit_ic = True, set()
            par = []
            for p in t[1]:
                par.append(self.ekle(V(self.ad(), p)))
            bas = '|'+', '.join(f'{p.ad}: {ty(p.t)}' for p in par)+'| '
            self.kd += 1
            if self.sans(.35) and self.kd < 2 and self.dugum < self.butce:
                g = self.ic('kapanış{}', lambda: self.blok(1, self.r.randrange(3), son=True, ac=False))
                blok = True
            else:
                g = self.ic('kapanış', lambda: self.ifade(t[2], min(d, 1) if self.kd < 2 else 0, False))
                blok = False
        finally:
            self.kd = kd
            self.kap, self.bag, self.kisitli, self.kisit_ic, self.versiz = eski

        def kur(o, k):
            yak = {a: kopya(x) for a, x in o.items()}

            def cagir(a):
                R.say(3)
                R.derin += 1
                if R.derin > 40:
                    raise Atla('derin')
                o2 = {a: kopya(x) for a, x in yak.items()}
                o2.update((p.no, x) for p, x in zip(par, a))
                try:
                    if not blok:
                        return kopya(k[0].ev(o2))
                    k[0].ev(o2)
                except Don as e:
                    return e.v
                finally:
                    R.derin -= 1
            return cagir
        return N(t, [bas, 0], [g], kur, False, 'kapanış')

    # --- deyimler
    def blok(self, d, n, son=False, ac=True, on=()):
        """`n` deyimlik blok; `son`: her yol `ver` ile bitsin. `on`: bloğun kapsamında hazır bağlamalar."""
        if ac:
            self.kap.append([])
            for v in on:
                self.ekle(v)
        b = Blok()
        for _ in range(n):
            b.d += self.deyim(d)
        if son:
            b.d += self.kapanis_deyimi(d)
            b.son = self.bag.ret != 'boş'
        elif d < 2 and not self.versiz and self.sans(.12):
            b.d.append(self.ver())
        if ac:
            self.kap.pop()
        return b

    def ver(self, d=2):
        if self.bag.ret == 'boş':
            return N(None, ['ver;'], [], lambda o, k: (_ for _ in ()).throw(Don(None)), False, 'ver')

        def f(o, k):
            raise Don(kopya(k[0].ev(o)))
        return N(None, ['ver ', 0, ';'], [self.ic('ver', lambda: self.ifade(self.bag.ret, d, not self.bag.lam))], f, False, 'ver')

    def kapanis_deyimi(self, d):
        """İşlevin son deyimi: `ver`, iki dallı `eğer`, `eşleş` ya da `iken doğru`."""
        k = self.r.random()
        if d > 0 and k < .15:
            kosul = self.ifade('mantıksal', 2)
            return [N(None, ['eğer ', 0, ' ', 1, ' değilse ', 2], [kosul, self.blok(d-1, 1, True), self.blok(d-1, 1, True)], self.f_eger, False, 'eğer')]
        if d > 0 and k < .27:
            return self.d_esles(d, True)
        if d > 0 and k < .42 and self.bag.ret != 'boş' and not self.bag.lam:
            return self.sonsuz(d)
        return [self.ver()] if self.bag.ret != 'boş' else []

    @staticmethod
    def f_eger(o, k):
        if k[0].ev(o):
            k[1].ev(o)
        elif len(k) > 2:
            k[2].ev(o)

    def deyim(self, d):
        kap = [k[:] for k in self.kap]
        if self.kd == 0:
            self.butce = self.dugum+DEYIM_BUTCESI
        if self.bozuk_yeri and self.bozuk is None:
            self.bozuk_yeri -= 1
            if self.bozuk_yeri == 0:
                self.bozuk_yeri = 1
                from uretken_bozuk import ihlal
                try:
                    self.bozuk, p, k = ihlal(self)
                    self.bozuk_yer = '>'.join(self.yigin[-3:])
                    self.bozuk_n = N(None, ['/*!*/ ', *p], k, lambda o, k: None, False, 'BOZUK')
                    return [self.bozuk_n]
                except Olmaz:
                    self.kap = [k[:] for k in kap]
        w = {'bagla': 7, 'ata': 5, 'ekle': 3, 'yaz': 4, 'cagir': 3, 'ver': 1}
        if d > 0:
            w |= {'eger': 4, 'dongu': 3, 'icin': 3, 'esles': 5, 'blok': 1, 'korumali': 4, 'gorev': 1, 'kanal': 1, 'lineer': 1, 'gizli': 1, 'kuresel': 1}
        for _ in range(6):
            k = self.r.choices(list(w), list(w.values()))[0]
            try:
                return self.ic(k, lambda: getattr(self, 'd_'+k)(d))
            except Olmaz:
                self.kap = [k[:] for k in kap]
        return []

    def d_bagla(self, d, t=None):
        t = t or self.tip()
        if t[0] == 'İ' and self.sans(.6) and not self.kisitli:
            n, kacmaz = self.gecici_kapanis(t, 1), True
            if n.tur == 'ad':
                raise Olmaz
        else:
            self.serbest = True
            try:
                n, kacmaz = self.ifade(t, 3), False
            finally:
                self.serbest = False
        anno = n.bag or self.sans(.5) and not (t[0] == 'İ' and n.k and n.tur != 'kapanış' and 'kapanış_beklenen' in self.kacin)
        v = V(self.ad(), t, kacmaz=kacmaz, kilit=t[0] == 'İ')
        s = N(None, [f'değişken {v.ad}{": "+ty(t) if anno else ""} = ', 0, ';'], [n], lambda o, k: o.__setitem__(v.no, kopya(k[0].ev(o))), False, 'değişken')
        self.ekle(v)
        return [s]

    def yol(self, istenen, yaz=True, derin=5):
        """Bir bağlamadan aşağı rastgele yol. Dönüş: (düğüm, korumalar). Dizi adımı `boyut > i` koruması ister."""
        r = self.r
        for _ in range(12):
            v = r.choice(self.gorunen(lambda v: not v.kilit and (v.ref != 'r' or not yaz) and v.t[0] != 'T') or [None])
            if v is None:
                break
            n, kor = self.yol_kok(v), []
            for _ in range(derin):
                if (istenen is True or istenen(n.t)) and (n.tur != 'ad' or not v.ref) and self.sans(.35 if istenen is True else .7):
                    break
                if n.t[0] == 'Dizi':
                    i = r.choice([0, 0, 1, 2])
                    kor.append(N('mantıksal', ['dizi_boyut(', 0, f') > {i}'], [n], lambda o, k, i=i: len(k[0].ev(o)) > i, False, '>'))
                    n = N(n.t[1], [0, f'[{i}]'], [n], self.f_goz(i), False, 'göz')
                elif n.t[0] == 'B' and n.t[1].tur == 'yapı':
                    m = {a: x for (a, _), x in zip(n.t[1].tps, n.t[2])}
                    a, x = r.choice(n.t[1].alan)
                    n = self.alan_oku(n, a, ik(x, m))
                else:
                    break
            if n.t[0] == 'İ' or n.tur == 'ad' and v.ref and (istenen is True or n.t[0] != 'Dizi'):
                continue
            if istenen is True or istenen(n.t):
                return n, kor
        raise Olmaz

    @staticmethod
    def f_goz(i):
        def f(o, k):
            x = k[0].ev(o)
            if i >= len(x):
                raise Atla('sınır')
            return x[i]
        return f

    def koru(self, kor, s):
        """Deyimleri dizi boyu korumasının içine al."""
        if not kor:
            return s
        p, k = ['eğer '], []
        for i, x in enumerate(kor):
            p += [' ve ', i] if i else [i]
            k.append(x)
        return [N(None, [*p, ' ', len(k)], [*k, Blok(s)], lambda o, k: k[-1].ev(o) if all(x.ev(o) for x in k[:-1]) else None, False, 'eğer')]

    @staticmethod
    def f_ata(o, k):
        h = k[0]
        if h.tur == 'ad':      # hedef yerel ad
            o[h.v.no] = kopya(k[1].ev(o))
        elif h.tur == 'alan':
            v = kopya(k[1].ev(o))
            y = h.k[0].ev(o)
            y[h.p[1][1:]] = v
        else:
            v = kopya(k[1].ev(o))
            y, i = h.k[0].ev(o), int(h.p[1][1:-1])
            if i >= len(y):
                raise Atla('sınır')
            y[i] = v

    def d_ata(self, d):
        h, kor = self.yol(True)
        if islevli(h.t):      # yerel kapanış başvurulan nesneye kaçabilir (G004/G006)
            raise Olmaz
        n = self.ifade(h.t, 2, self.baglamli(h))
        if h.tur == 'göz' and self.sans(.3):
            def yaz(o, k):
                x, v = k[0].ev(o), kopya(k[1].ev(o))
                i = int(h.p[1][1:-1])
                if i >= len(x):
                    raise Atla('sınır')
                x[i] = v
            return self.koru(kor, [N(None, ['dizi_yaz(', 0, f', {h.p[1][1:-1]}, ', 1, ');'], [h.k[0], n], yaz, False, 'dizi_yaz')])
        return self.koru(kor, [N(None, [0, ' = ', 1, ';'], [h, n], self.f_ata, False, 'atama')])

    def d_korumali(self, d):
        """Dizi içindeki yapıya, onun içindeki diziye … inen yol üzerinde birkaç iş."""
        h, kor = self.yol(lambda t: (t[0] not in 'BT' or t[0] == 'B' and t[1].tur != 'yapı') and not islevli(t))
        if not kor:
            raise Olmaz
        s = [N(None, [0, ' = ', 1, ';'], [h, self.ifade(h.t, 2, self.baglamli(h))], self.f_ata, False, 'atama')]
        if h.t[0] == 'Dizi':
            s.append(self.ekle_deyimi(h))
        if not opak(h.t) and not self.dosya:
            s.append(self.yazdir(h))
        return self.koru(kor, s)

    def ekle_deyimi(self, h):
        def f(o, k):
            x = k[0].ev(o)
            v = kopya(k[1].ev(o))
            if len(x) > 60:
                raise Atla('uzun dizi')
            x.append(v)
        return N(None, ['dizi_ekle(', 0, ', ', 1, ');'], [h, self.ifade(h.t[1], 2, self.baglamli(h) or h.tur == 'alan' and 'alan_bağlam' not in self.kacin)], f, False, 'dizi_ekle')

    def d_ekle(self, d):
        h, kor = self.yol(lambda t: t[0] == 'Dizi' and not islevli(t))
        return self.koru(kor, [self.ekle_deyimi(h)])

    def d_cagir(self, d):
        """Sonucu atılan çağrı."""
        aday = [b for b in self.bil if b.tur in ('işlev', 'metot') and b.govde is not None and not (self.gorevde and b.etki)
                and self.gorur(b.dosya if b.tur == 'işlev' else b.uyg.dosya)]
        self.r.shuffle(aday)
        aday.sort(key=lambda b: not any(p.ref == 'm' for p in b.par) and self.sans(.7))
        for b in aday[:6]:
            try:
                m = {}
                if b.tur == 'işlev':
                    m = {a: self.targ(1) for a, s in b.tps if s is None}
                    n = self.cagri(b, ik(b.ret, m), m, 2)
                else:
                    if b.oz and b.tur == 'metot' and b.uyg is b.oz:
                        continue
                    s = [v.t for v in self.gorunen(lambda v: v.t[0] == 'B' and v.t[1] is b.sahip[1])]
                    if not s:
                        continue
                    m = {a: x for (a, _), x in zip(b.sahip[1].tps, self.r.choice(s)[2])}
                    n = self.metot(b, ik(b.ret, m), m, 2)
                return [N(None, [0, ';'], [n], lambda o, k: k[0].ev(o), False, 'atılan')]
            except Olmaz:
                pass
        raise Olmaz

    def d_ver(self, d):
        if self.versiz:
            raise Olmaz
        return self.koru([self.ifade('mantıksal', 2)], [self.ver()])

    def d_eger(self, d):
        k = [self.ifade('mantıksal', 2), self.blok(d-1, self.r.randrange(1, 4))]
        p = ['eğer ', 0, ' ', 1]
        if self.sans(.5):
            if self.sans(.3):
                ic = self.d_eger(d)[0]
                k.append(ic)
            else:
                k.append(self.blok(d-1, self.r.randrange(1, 3)))
            p += [' değilse ', 2]
        return [N(None, p, k, self.f_eger, False, 'eğer')]

    def d_blok(self, d):
        return [N(None, [0], [self.blok(d-1, self.r.randrange(1, 4))], lambda o, k: k[0].ev(o), False, 'blok')]

    def sayac(self, ad='i'):
        v = V(self.ad(ad), 'tam32', kilit=True)
        s = N(None, [f'değişken {v.ad}: tam32 = 0;'], [], lambda o, k: o.__setitem__(v.no, 0), False, 'değişken')
        art = N(None, [f'{v.ad} = {v.ad} + 1;'], [], lambda o, k: o.__setitem__(v.no, o[v.no]+1), False, 'atama')
        return v, s, art

    def d_dongu(self, d):
        v, s, art = self.sayac()
        self.ekle(v)
        n = self.r.randrange(1, 6)
        ek = [self.ifade('mantıksal', 1)] if self.sans(.3) else []
        g = self.blok(d-1, self.r.randrange(1, 4))
        g.d.insert(0 if self.sans(.5) or any(x.tur == 'ver' for x in g.d) else len(g.d), art)

        def f(o, k):
            while o[v.no] < n and all(x.ev(o) for x in k[:-1]):
                R.say()
                k[-1].ev(o)
        return [s, N(None, [f'iken {v.ad} < {n}', *([' ve ', 0] if ek else []), ' ', len(ek)], [*ek, g], f, False, 'iken')]

    def sonsuz(self, d):
        """`iken doğru`: tek çıkış `ver`; tahliye döngüsü."""
        v, s, art = self.sayac('t')
        self.ekle(v)
        n = self.r.randrange(1, 7)
        g = self.blok(d-1, self.r.randrange(1, 5))
        while g.d and g.d[-1].tur == 'ver':
            g.d.pop()
        self.kap.append([])
        cik = N(None, [f'eğer {v.ad} >= {n} ', 0], [Blok([self.ver()])], lambda o, k: k[0].ev(o) if o[v.no] >= n else None, False, 'eğer')
        self.kap.pop()
        g.d[:0] = [art, cik] if self.sans(.5) else [art]
        if g.d[-1] is not cik and cik not in g.d:
            g.d.append(cik)

        def f(o, k):
            while True:
                R.say()
                k[0].ev(o)
        return [s, N(None, ['iken doğru ', 0], [g], f, False, 'iken doğru')]

    @staticmethod
    def kosulda(n):
        """Gövdeden önceki ifadede yapı literali ayraç ister."""
        return N(n.t, ['(', 0, ')'], [n], lambda o, k: k[0].ev(o), False, n.tur) if n.tur == 'yapı' else n

    def d_icin(self, d):
        t = self.tip(1)
        n = self.kosulda(self.ifade(('Dizi', t), 2, False))
        self.kap.append([])
        v = self.ekle(V(self.ad(), t, kilit=t[0] == 'İ'))
        g = self.blok(d-1, self.r.randrange(1, 4))
        self.kap.pop()

        def f(o, k):
            x = k[0].ev(o)
            i = 0
            while i < len(x):
                R.say()
                o[v.no] = kopya(x[i])
                b = len(x)
                k[1].ev(o)
                if len(x) != b:
                    raise Atla('dolaşılan dizi büyüdü')
                i += 1
        return [N(None, [f'için {v.ad}: ', 0, ' ', 1], [n, g], f, False, 'için')]

    # --- desenler: her küme ayrık ve eksiksizdir; (metin, sınayıcı, bağlamalar)
    def desenler(self, t, d):
        r = self.r

        def bagla(x):
            if self.sans(.12):
                return ('_', lambda v, o: True, [])
            v = V(self.ad(), x, kilit=x[0] == 'İ')
            v.zayif = self.zayif_mi(x)
            if any(v.ad == w.ad for w in self.desen_ad):
                v.ad = f'p{v.no}'
            self.desen_ad.append(v)

            def f(y, o):
                o[v.no] = kopya(y)
                return True
            return (v.ad, f, [v])

        def varyant(yol, ad, yuk):
            """Bir varyantın kolları; bir yük içeride bölünebilir."""
            if not yuk:
                return [(yol, lambda v, o: v[0] == ad, [])]
            ayir = r.randrange(len(yuk)) if d > 0 and self.sans(.4) else -1
            if ayir >= 0 and (yuk[ayir][0] in ('T', 'İ') or yuk[ayir][0] == 'seçimlik' and 'hiç_desen' in self.kacin):
                ayir = -1
            kume = self.desenler(yuk[ayir], d-1) if ayir >= 0 else [None]
            kol = []
            for x in kume:
                p = [x if i == ayir else bagla(y) for i, y in enumerate(yuk)]
                if x and any(b.ad == c.ad for i, q in enumerate(p) if i != ayir for b in q[2] for c in x[2]):
                    raise Olmaz
                kol.append((yol+'('+', '.join(q[0] for q in p)+')',
                            lambda v, o, p=p: v[0] == ad and all(q[1](y, o) for q, y in zip(p, v[1:])), [b for q in p for b in q[2]]))
            return kol
        self.isaret('desen:'+(t if isinstance(t, str) else t[0] if t[0] != 'B' else t[1].tur)+f':{d}')
        if t in TAM or t == 'metin' and not ('metin_desen' in self.kacin and any(b.tur == 'çeşit' for b in self.bil)):
            kol = []
            for v in {abs(self.sayi(t).f(0, 0)) % (1 << TAM[t][0]-1) if t in TAM else self.lit(t).f(0, 0) for _ in range(r.randrange(1, 3))}:
                kol.append((f'"{v.decode()}"' if t == 'metin' else str(v), lambda y, o, v=v: y == v, []))
            return [*kol, bagla(t)]
        if t == 'mantıksal':
            return [('doğru', lambda y, o: y is True, []), ('yanlış', lambda y, o: y is False, [])]
        if t[0] == 'seçimlik':
            return [*varyant('değer', 'değer', [t[1]]), ('hiç', lambda v, o: v[0] == 'hiç', [])]
        if t[0] == 'sonuç':
            return [*varyant('tamam', 'tamam', [t[1]]), *varyant('hata', 'hata', [t[2]])]
        if t[0] == 'B':
            m = {a: x for (a, _), x in zip(t[1].tps, t[2])}
            if t[1].tur == 'çeşit':
                return [y for a, yuk in t[1].var for y in varyant(f'{t[1].im}::{a}', a, [ik(x, m) for x in yuk])]
            alan = [(a, V(a, ik(x, m), kilit=ik(x, m)[0] == 'İ')) for a, x in t[1].alan]
            if any(w.ad == a for a, _ in alan for w in self.desen_ad) or t[2] and 'yapı_desen' in self.kacin and any(v.t[0] in ('B', 'Dizi') for _, v in alan):
                return [bagla(t)]
            self.desen_ad += [v for _, v in alan]
            for _, v in alan:
                v.zayif = self.zayif_mi(v.t)

            def f(y, o):
                for a, v in alan:
                    o[v.no] = kopya(y[a])
                return True
            return [(f'{t[1].im} {{ '+', '.join(a for a, _ in alan)+' }', f, [v for _, v in alan])]
        return [bagla(t)]

    def zayif_mi(self, t):
        return 'desen_tip' in self.kacin and t not in SKALER

    @staticmethod
    def zayif_kok(x):
        while x.v is None and x.k:
            x = x.k[0]
        return x.v is not None and x.v.zayif

    def baglamli(self, h):
        """Atama/ekleme hedefi değerine tip bağlamı verir mi."""
        return not self.zayif_kok(h) and not (h.tur == 'göz' and h.k[0].tur == 'göz' and 'alan_bağlam' in self.kacin) and (h.tur != 'alan' or 'alan_bağlam' not in self.kacin or h.t in SKALER)

    def eslesen_tip(self):
        for _ in range(10):
            t = self.tip()
            if t[0] in ('seçimlik', 'sonuç', 'B') or t in TAM and self.sans(.3) or t in ('metin', 'mantıksal') and self.sans(.2):
                return t
        return ('seçimlik', self.tip(1))

    def kollar(self, t, d=2):
        for _ in range(5):
            self.desen_ad = []
            try:
                kol = self.desenler(t, d)
                if len(kol) <= 10:
                    return kol
            except Olmaz:
                pass
        raise Olmaz

    def d_esles(self, d, son=False):
        t = self.eslesen_tip()
        n = self.kosulda(self.ifade(t, 2, False))
        kol = self.kollar(t)
        if len(kol) > 1 and self.sans(.25):
            kol = kol[:self.r.randrange(1, len(kol))]+[('_', lambda v, o: True, [])]
        elif not (t[0] == 'T'):
            kol = kol if t in SKALER else self.r.sample(kol, len(kol))
        p, k = ['eşleş ', 0, ' {'], [n]
        for ds, _, on in kol:
            on = [v for v in on]
            k.append(self.blok(d-1, self.r.randrange(0 if not son else 1, 3), son, on=on))
            p += [f'\n\x04{ds} => ', len(k)-1]

        def f(o, k):
            v = kopya(k[0].ev(o))
            for (_, s, _), g in zip(kol, k[1:]):
                if s(v, o):
                    return g.ev(o)
            raise AssertionError(f'eksik desen {v}')
        return [N(None, [*p, '\n\x05}'], k, f, False, 'eşleş')]

    # --- görev, kanal, lineer, gizli
    def d_gorev(self, d):
        if self.kisitli or self.bag.lam or self.gorevde or self.bag.tps or self.bag.isl and 'görev_işlevde' in self.kacin:
            raise Olmaz
        if self.bag.isl:
            self.bag.isl.gorevli = True
        t = self.r.choice(['tam32', 'tam64', 'dtam8', 'metin', 'mantıksal', ('Dizi', 'tam32'), ('Dizi', 'metin'), 'tam16'])
        eski = self.kap
        try:
            self.gorevde = True
            self.kap = [[v for v in reversed(self.gorunen()) if v.t in SKALER and not v.ref]]
            is_ = self.ic('görev', lambda: self.kapanis(('İ', (), t), 2, True))
        finally:
            self.gorevde, self.kap = False, eski
        g, r = self.ad('g'), V(self.ad(), t)
        self.versiz, eski = True, self.versiz
        try:
            ara = self.blok(d-1, 1) if self.sans(.4) else Blok()
        finally:
            self.versiz = eski
        self.kap.append([r])
        son = self.blok(d-1, 1, ac=False)
        self.kap.pop()

        def f(o, k):
            h = k[0].ev(o)
            v = h([])
            k[1].ev(o)
            o[r.no] = v
            k[2].ev(o)
        return [N(None, ['eşleş görev_başlat(', 0, f') {{ tamam({g}) => {{\n\x04', 1, f'\n\x04değişken {r.ad} = görev_birleştir({g});\n\x04', 2, '\n\x04} hata(_) => { yazdir_metin("GÖREV"); } }'],
                  [is_, ara, son], f, False, 'görev')]

    def d_kanal(self, d):
        """Tek gönderen, tek alan: sıra kesindir."""
        if self.kisitli or self.bag.lam or self.gorevde or self.bag.tps or self.dosya or self.bag.isl and 'görev_işlevde' in self.kacin:
            raise Olmaz
        t = self.r.choice(['tam32', 'tam64', 'dtam8', 'metin', 'mantıksal', 'tam16', ('Dizi', 'tam32')])
        if self.bag.isl:
            self.bag.isl.gorevli = True
        kap, n = self.r.randrange(1, 4), self.r.randrange(1, 6)
        yonlu = self.sans(.5)
        self.n += 1
        eski, bag = self.kap, self.bag
        i = V('i', 'tam32', kilit=True)
        x = V('x', self.skaler())
        self.kap, self.gorevde, self.bag = [[x, i]], True, Baglam('boş')
        try:
            e = self.ic('kanal', lambda: self.ifade(t, 2))
        finally:
            self.kap, self.gorevde, self.bag = eski, False, bag
        b = Bildirim(self, 'işlev_ham', f'gon{self.n}')
        b.metin = N(None, [f'işlev {b.im}(k: {"gönderen" if yonlu else "kanal"}<{ty(t)}>, x: {ty(x.t)}) -> tam32 {{\n    değişken i: tam32 = 0;\n    iken i < {n} {{ kanal_gönder(k, ', 0, '); i = i + 1; }\n    ver i;\n}'], [e], None)
        kn, gv, a = self.ad('kn'), self.ad('g'), V(self.ad(), t)
        ilk = self.ifade(x.t, 1)
        if ilk.tur in ('çağrı', 'metot', 'kapanış çağrısı'):
            ilk = self.lit(x.t)
        j = V(self.ad('j'), 'tam32', kilit=True)
        self.kap.append([j, a])
        self.versiz, eski = True, self.versiz
        try:
            g = self.blok(d-1, 1, ac=False)
        finally:
            self.versiz = eski
        self.kap.pop()
        uc = f'gönderen({kn})' if yonlu else kn
        baska = [f'değişken {kn}: kanal<{ty(t)}> = kanal_oluştur({kap});']
        y = V(self.ad('y'), x.t, kilit=True)

        def f(o, k):
            xv = k[0].ev(o)
            for q in range(n):
                R.say()
                v = k[1].ev({x.no: xv, i.no: q})
                o[a.no], o[j.no] = v, q
                k[2].ev(o)
            R.yaz(n)
        return [N(None, ['{ ', baska[0], f'\n\x04değişken {y.ad}: {ty(x.t)} = ', 0, f';\n\x04eşleş görev_başlat(|| {b.im}({uc}, {y.ad})) {{ tamam({gv}) => {{\n\x04değişken {j.ad}: tam32 = 0;\n\x04iken {j.ad} < {n} {{ değişken {a.ad}: {ty(t)} = kanal_al({f"alan({kn})" if yonlu else kn});\n\x04',
                         2, f'\n\x04{j.ad} = {j.ad} + 1; }}\n\x04yazdir_tam(görev_birleştir({gv}));\n\x04}} hata(_) => {{ yazdir_metin("GÖREV"); }} }} }}'], [ilk, e, g], f, False, 'kanal')]

    def d_lineer(self, d):
        t = self.tip(2, False)
        if t[0] == 'T' or self.kisitli:
            raise Olmaz
        n, b = self.ifade(t, 2, not isinstance(t, tuple) or 'tekkez_dizi' not in self.kacin), self.ad('b')
        v = V(self.ad(), t)
        k = self.r.randrange(3)
        kos = self.ifade('mantıksal', 1)
        if k == 0:
            s = N(None, [f'değişken {b}: tekkez<{ty(t)}> = tekkez_olustur(', 0, f'); değişken {v.ad} = kullan({b});'], [n], lambda o, k: o.__setitem__(v.no, kopya(k[0].ev(o))), False, 'lineer')
            self.ekle(v)
            return [s]
        if k == 1:
            return [N(None, [f'değişken {b}: tekkez<{ty(t)}> = tekkez_olustur(', 0, '); eğer ', 1, f' {{ imha({b}); }} değilse {{ değişken {v.ad} = kullan({b}); }}'], [n, kos], lambda o, k: (k[0].ev(o), k[1].ev(o)), False, 'lineer')]
        s = N(None, [f'değişken {b}: tekkez<{ty(t)}> = tekkez_olustur(', 0, f'); değişken {v.ad}: {ty(t)} = {self.lineer_ye.im}({b});'], [n], lambda o, k: o.__setitem__(v.no, kopya(k[0].ev(o))), False, 'lineer')
        self.ekle(v)
        return [s]

    def d_gizli(self, d):
        """Etiketli değerle dalsız hesap, sonunda `ifşa`."""
        if self.kisitli:
            raise Olmaz
        t = self.r.choice(['tam32', 'dtam32', 'dtam8', 'tam64', 'dtam64', 'tam16'])
        s, v = self.ad('gz'), V(self.ad(), t)
        ops = [(self.r.choice(['+', '-', '*', '&', '|', '^']), self.sans(.5)) for _ in range(self.r.randrange(1, 4))]
        m = s
        for op, _ in ops:
            m = f'({m} {op} {s})'

        def f(o, k):
            x = y = k[0].ev(o)
            for op, _ in ops:
                y = sar({'+': y+x, '-': y-x, '*': y*x, '&': y & x, '|': y | x, '^': y ^ x}[op], t)
            o[v.no] = y
        n = self.ifade(t, 2)
        self.ekle(v)
        return [N(None, [f'değişken {s}: sabitsüre<{t}> = sabitsüre_olustur(', 0, f'); değişken {v.ad} = ifşa({m});'], [n], f, False, 'gizli')]

    # --- yazdırma
    def yazdir(self, n):
        t = n.t
        if t in SKALER:
            a, b = self.yaz_metni(t)
            if b:
                return N(None, [a, 0, b], [n], lambda o, k: self.yaz_deger(t, k[0].ev(o)), False, 'yazdır')
        y = self.yazici(t)
        return N(None, [f'{y}(', 0, ');'], [n], lambda o, k: self.yaz_deger(t, k[0].ev(o)), False, 'yazdır')

    @staticmethod
    def yaz_metni(t):
        if t == 'metin':
            return 'yazdir_metin(', ');'
        if t in TAM:
            return ('yazdir_tam64(', ' olarak tam64);') if TAM[t][1] else ('yazdir_isaretsiz_tam64(', ' olarak dtam64);')
        return '', ''

    def yaz_deger(self, t, v):
        """`yazici`nin Python karşılığı."""
        R.say()
        if t in TAM:
            if type(v) is not int:
                raise AssertionError(f'{t} değil: {v!r}')
            return R.yaz(v)
        if t == 'metin':
            return R.yaz(v)
        if t == 'mantıksal':
            return R.yaz('D' if v else 'Y')
        if t in KES:
            x = v*1000.0
            return R.yaz(doyur(x, 'tam64'))
        if t[0] == 'Dizi':
            R.yaz(len(v))
            for x in v:
                self.yaz_deger(t[1], x)
        elif t[0] == 'İ':
            self.yaz_deger(t[2], v([self.varsayilan(p)[1] for p in t[1]]))
        elif isinstance(v, Y):
            m = {a: x for (a, _), x in zip(t[1].tps, t[2])}
            for a, x in t[1].alan:
                self.yaz_deger(ik(x, m), v[a])
        else:
            R.yaz('.'+self.var_no(t, v[0]))
            for x, y in zip(self.yukler(t)[v[0]], v[1:]):
                self.yaz_deger(x, y)

    @staticmethod
    def varsayilan(t):
        return ('3', 3) if t in TAM else ('"ç"', 'ç'.encode()) if t == 'metin' else ('doğru', True) if t == 'mantıksal' else ('2.5', 2.5)

    @staticmethod
    def yukler(t):
        if t[0] == 'seçimlik':
            return {'değer': [t[1]], 'hiç': []}
        if t[0] == 'sonuç':
            return {'tamam': [t[1]], 'hata': [t[2]]}
        m = {a: x for (a, _), x in zip(t[1].tps, t[2])}
        return {a: [ik(x, m) for x in y] for a, y in t[1].var}

    def var_no(self, t, a):
        return str(list(self.yukler(t)).index(a))

    def yazici(self, t):
        """Tipin yazdırma işlevi (ana dosyada)."""
        if t in self.yazicilar:
            return self.yazicilar[t].im
        dosya, self.dosya = self.dosya, 0
        b = Bildirim(self, 'işlev_ham', f'yaz{len(self.yazicilar)}')
        self.dosya = dosya
        self.yazicilar[t] = b
        ic = lambda x, e: ('{0}{1}{2}'.format(self.yaz_metni(x)[0], e, self.yaz_metni(x)[1]) if x in SKALER and self.yaz_metni(x)[1] else f'{self.yazici(x)}({e});')
        if t == 'mantıksal':
            g = 'eğer x { yazdir_metin("D"); } değilse { yazdir_metin("Y"); }'
        elif t in KES:
            g = f'yazdir_tam64(({"x" if t == "kesirli64" else "(x olarak kesirli64)"} * 1000.0) olarak tam64);'
        elif t[0] == 'Dizi':
            g = 'yazdir_tam(dizi_boyut(x)); '+(f'için e: x {{ {ic(t[1], "e")} }}' if self.sans(.5) else
                                               f'değişken i: tam32 = 0; iken i < dizi_boyut(x) {{ {ic(t[1], self.r.choice(["x[i]", "dizi_al(x, i)"]))} i = i + 1; }}')
        elif t[0] == 'İ':
            g = ic(t[2], 'x('+', '.join(self.varsayilan(p)[0] for p in t[1])+')')
        elif t[0] == 'B' and t[1].tur == 'yapı':
            m = {a: x for (a, _), x in zip(t[1].tps, t[2])}
            g = ' '.join(ic(ik(x, m), 'x.'+a) for a, x in t[1].alan)
        else:
            on = t[1].im+'::' if t[0] == 'B' else ''
            kol = []
            for i, (a, yuk) in enumerate(self.yukler(t).items()):
                kol.append(f'{on}{a}'+('('+', '.join(f'p{j}' for j in range(len(yuk)))+')' if yuk else '')+f' => {{ yazdir_metin(".{i}"); '+' '.join(ic(x, f'p{j}') for j, x in enumerate(yuk))+' }')
            g = 'eşleş x { '+' '.join(kol)+' }'
        b.metin = N(None, [f'işlev {b.im}(x: {ty(t)}) {{ {g} }}'], [], None)
        return b.im

    def d_yaz(self, d):
        if self.gorevde:
            raise Olmaz
        a = self.gorunen(lambda v: not opak(v.t) and (not self.dosya or v.t == 'metin' or v.t in TAM))
        if self.bag.isl:
            self.bag.isl.etki = True
        if a and self.sans(.7):
            return [self.yazdir(self.oku(self.r.choice(a)))]
        return [self.yazdir(self.ifade(self.r.choice(['metin', *TAM]), 3, False))]

    # --- bildirimler
    def kur(self):
        r = self.r
        self.uygun, self.uygun_met = {}, {}
        lib = r.choice([0, 0, 1, 1, 2])
        self.lib = lib
        self.bicem = {(f, g): r.choice(['secili', 'nitelikli', 'takma', 'yıldız']) for f in (0, 2) for g in (1, 2) if f != g}
        self.dosya = 1 if lib else 0
        self.yardimcilar()
        sayi = r.randrange(4, 11)
        kes = sorted(r.sample(range(1, sayi), min(lib, sayi-1)))
        for i in range(sayi):
            if lib and i in kes:
                self.dosya = 0 if self.dosya == lib else self.dosya+1
            r.choices([self.b_yapi, self.b_cesit, self.b_ozellik, self.b_metotlar, self.b_sabit, self.b_kuresel, self.b_islev], [2, 1.5, .8 if i > 1 else 0, 1.5 if i > 0 else 0, .4, .3, 4 if i > 0 else 1])[0]()
        self.dosya = 0
        if not any(b.tur == 'işlev' and b not in (self.kimlik, self.secen, self.goz, self.lineer_ye) for b in self.bil):
            self.b_islev()
        self.ana = Bildirim(self, 'ana', 'prog')
        self.bag, self.kap = Baglam('boş'), [self.sabitler(), []]
        self.ana.govde = self.blok(3, r.randrange(4, 11), ac=False)
        if self.turbo:
            b = Bildirim(self, 'işlev_ham', 'tipler')
            b.metin = N(None, [f'işlev {b.im}() {{ '+' '.join(f'değişken x{i}: Dizi<{ty(t)}> = [];' for i, t in enumerate(self.turbo))+' }'], [], None)
        for v in self.kap[1]:
            if self.sans(.6) and v in self.gorunen():
                self.ana.govde.d.append(self.yazdir(self.oku(v) if not v.kacmaz else self.yol_kok(v)))

    def yardimcilar(self):
        q = 'Q' if 'aynı_T' in self.kacin else 'T'
        T = ('T', q)

        def ham(ad, imza, govde, par, ret, f):
            b = Islev(self, ad, [(q, None)], par, ret)
            b.metin = N(None, [f'işlev {b.im}<{q}>({imza}) -> {q} {{ {govde} }}'.replace('T>', q+'>').replace(': T', ': '+q)], [], None)
            b.cagir = f
            return b
        self.kimlik = ham('kimlik', 'x: T', 'ver x;', [V('x', T)], T, lambda a: a[0])
        self.secen = ham('sec', 'k: mantıksal, a: T, b: T', 'eğer k { ver a; } ver b;', [V('k', 'mantıksal'), V('a', T), V('b', T)], T, lambda a: a[1] if a[0] else a[2])
        self.goz = ham('goz', 'd: Dizi<T>, i: tam32, y: T', 'eğer i >= 0 ve i < dizi_boyut(d) { ver d[i]; } ver y;', [V('d', ('Dizi', T)), V('i', 'tam32'), V('y', T)], T, None)
        self.lineer_ye = ham('ye', 'b: tekkez<T>', 'ver kullan(b);', [], T, None)

    def tps(self, n=None):
        n = self.r.choice([0, 0, 1, 1, 2]) if n is None else n
        ek = str(len(self.bil)) if 'aynı_T' in self.kacin else ''
        return [(a+ek, None) for a in self.r.sample(['T', 'A', 'U'], n)]

    def b_yapi(self):
        r = self.r
        b = Tip(self, 'yapı', f'Y{len(self.bil)}')
        b.tps = self.tps()
        self.bag = Baglam('boş', b.tps)
        adlar = r.sample(AD_HAVUZU[::2] if 'alan_metot_adaş' in self.kacin else AD_HAVUZU, r.randrange(1, 5))
        b.alan = []
        for a in adlar:
            t = self.tip(1)
            while self.yukte_t(t):
                t = self.tip(1)
            if self.sans(.08):
                t = ('Dizi', ('B', b, tuple(('T', x) for x, _ in b.tps)))
            b.alan.append((a, t))
        for x, _ in b.tps:   # her tip parametresi kullanılsın
            if not any(('T', x) in parcalari(t) for _, t in b.alan):
                b.alan.append((f't{x.lower()}', r.choice([('T', x), ('Dizi', ('T', x)), *([] if self.yuksuz else [('seçimlik', ('T', x))])])))
        b.hazir = True

    def b_cesit(self):
        r = self.r
        b = Tip(self, 'çeşit', f'C{len(self.bil)}')
        b.tps = self.tps()
        self.bag = Baglam('boş', b.tps)
        b.var = []
        for a in r.sample(['A', 'B', 'Yok', 'Var', 'Son', 'K', 'Al'], r.randrange(2, 5)):
            yuk = [t for t in (self.tip(1) for _ in range(r.choice([0, 1, 1, 2, 3]))) if not self.yukte_t(t)]
            if self.sans(.12):
                yuk.append(('Dizi', ('B', b, tuple(('T', x) for x, _ in b.tps))))
            b.var.append((a, yuk))
        for x, _ in b.tps:
            if not any(('T', x) in parcalari(t) for _, y in b.var for t in y):
                b.var.append((f'P{x}', [('T', x)]))
        b.hazir = True

    def imza(self, ilk=()):
        """Rastgele parametreler ve dönüş tipi; dönüşte geçen opak `T` için değer parametresi garanti edilir."""
        r = self.r
        par = list(ilk)
        for _ in range(r.randrange(0 if ilk else 1, 4)):
            t = self.tip(1)
            ref = r.choices(['', 'r', 'm'], [6, 1, 2])[0] if t[0] in ('B', 'Dizi') and not islevli(t) else ''
            if t[0] == 'B' and t[1].tur == 'çeşit' and ref == 'm':
                ref = ''
            par.append(V(next(a for a in iter(lambda: self.ad('p') if self.sans(.5) else r.choice(AD_HAVUZU), None) if all(a != p.ad for p in par)), t, ref, kilit=ref == 'r' or t[0] == 'İ', kacmaz=t[0] == 'İ'))
        ret = 'boş' if self.sans(.12) else self.tip(1)
        for p in parcalari(ret):
            if p[0] == 'T' and not any(v.t == p and not v.ref for v in par):
                par.append(V(self.ad('p'), p))
        return par, ret

    def govdele(self, b, tps):
        self.bag, self.kap = Baglam(b.ret, tps, False, b), [self.sabitler(), list(b.par), []]
        b.govde = self.blok(self.r.choice([1, 2, 2]), self.r.randrange(0, 5), True, ac=False)

    def b_islev(self):
        r = self.r
        oz = [b for b in self.bil if b.tur == 'özellik' and self.gorur(b.dosya)]
        tps = self.tps()
        if tps and oz and self.sans(.6):
            tps[0] = (tps[0][0], r.choice(oz))
        self.bag = Baglam('boş', tps)
        par, ret = self.imza()
        for a, s in tps:
            if s and not any(p.t == ('T', a) and not p.ref for p in par):
                par.append(V(self.ad('p'), ('T', a)))
        b = Islev(self, f'f{len(self.bil)}', tps, par, ret)
        self.govdele(b, tps)
        if self.sans(.2) and ret != 'boş' and not any(p.ref for p in par) and not ('özyineli_özellik' in self.kacin and any(x for _, x in tps)):
            self.ozyinele(b)

    def ozyinele(self, b):
        """`f(…, n)` → n > 0 iken bir kez kendini çağırır."""
        n = V(self.ad('n'), 'tam32')
        self.bag, self.kap = Baglam(b.ret, b.tps, False, b), [list(b.par), []]
        govde, b.govde = b.govde, None    # argümanlar henüz değişecek imzayı çağırmasın
        try:
            k = [self.ifade(p.t, 1) if p.t[0] != 'İ' else self.yol_kok(p) for p in b.par]
        finally:
            b.govde = govde
        b.par.append(n)
        v = V(self.ad('z'), b.ret)
        cag = N(None, [f'eğer {n.ad} > 0 {{ değişken {v.ad}{"" if b.ret[0] == "İ" and "kapanış_beklenen" in self.kacin else ": "+ty(b.ret)} = {b.im}'+('::<'+', '.join(a for a, _ in b.tps)+'>' if b.tps else '')+'(',
                       *self.arali(len(k)), f'{", " if k else ""}{n.ad} % 5 - 1); ver {v.ad}; }}'], k,
                lambda o, k: (_ for _ in ()).throw(Don(b.cagir([*[kopya(x.ev(o)) for x in k], abs(o[n.no]) % 5-1]))) if o[n.no] > 0 else None, False, 'özyineleme')
        b.govde.d.insert(0, cag)

    def b_ozellik(self):
        r = self.r
        oz = Bildirim(self, 'özellik', f'Oz{len(self.bil)}')
        oz.met = []
        self.bag = Baglam('boş')
        for i in range(r.randrange(1, 4)):
            ben = V('kendin', None, r.choice(['', '', 'r']), kilit=True)
            par, ret = [ben], self.tip(1, False)
            for _ in range(r.randrange(3)):
                par.append(V(self.ad('p'), self.tip(2, False)))
            m = Islev(self, f'{r.choice(AD_HAVUZU)}{oz.no}{i}' if i else f'oz{oz.no}', [], par, ret, 'özellik')
            m.tur, m.oz, m.uyg, m.etki = 'özmetot', oz, oz, False
            if self.sans(.3) and not (self.lib and 'varsayılan_modül' in self.kacin):    # varsayılan gövde; `kendin`e dokunmaz
                self.bag, self.kap = Baglam(ret, (), False, m), [par[1:], []]
                m.govde = self.blok(1, 1, True, ac=False)
            oz.met.append(m)
        for t in [b for b in self.bil if isinstance(b, Tip) and self.gorur(b.dosya)]:
            if self.sans(.7):
                self.uygula(t, oz)

    def uygula(self, t, oz=None):
        r = self.r
        u = Bildirim(self, 'uygula', '')
        u.tip, u.oz, u.met = t, oz, []
        tps = [(a, s) for a, s in t.tps]
        s = ('B', t, tuple(('T', a) for a, _ in tps))
        for k in (oz.met if oz else range(r.randrange(1, 4))):
            self.bag = Baglam('boş', tps)
            if oz:
                if k.govde is not None and self.sans(.5):
                    continue
                par = [V('kendin', s, k.par[0].ref, kilit=True), *[V(p.ad, p.t) for p in k.par[1:]]]
                m = Islev(self, k.ad, [], par, k.ret, s)
            else:
                ref = r.choice(['', 'r', 'm']) if t.tur == 'yapı' else r.choice(['', 'r'])
                par, ret = self.imza([V('kendin', s, ref, kilit=ref == 'r')])
                ad = r.choice(AD_HAVUZU[1::2] if 'alan_metot_adaş' in self.kacin else AD_HAVUZU)     # demetteki öteki programların alanlarıyla da çakışmasın
                if (t.no, ad) in self.uygun_met or t.tur == 'yapı' and any(a == ad for a, _ in t.alan):
                    ad = f'm{len(self.bil)}'
                m = Islev(self, ad, [], par, ret, s)
            m.oz, m.uyg = None, u
            self.uygun_met[t.no, m.ad] = m
            u.met.append(m)
            self.govdele(m, tps)
        if oz:
            self.uygun[t.no, oz.no] = u
            for m in oz.met:
                m.etki |= any(x.etki for x in u.met if x.ad == m.ad)
                m.gorevli |= any(x.gorevli for x in u.met if x.ad == m.ad)
        return u

    def sabitler(self):
        return [b.v for b in self.bil if b.tur == 'sabit' and self.gorur(b.dosya)]

    def b_sabit(self):
        self.bag, self.kap, self.saf = Baglam('boş'), [[]], True
        t = self.tip(1, False)
        n = self.lit(t)
        self.saf = False
        b = Bildirim(self, 'sabit', f'SB{len(self.bil)}')
        b.metin = N(None, [f'sabit {b.im}: {ty(t)} = ', 0, ';'], [n], None)
        b.v = V(b.im, t, kilit=True)
        b.v.deger = lambda: n.ev({})      # her kullanım yerinde yeniden kurulur

    def b_kuresel(self):
        t = self.r.choice([*TAM, 'mantıksal'])
        b = Bildirim(self, 'küresel', f'KR{len(self.bil)}')
        b.t, n = t, self.lit(t)
        while n.p[0][0] == '(':   # başlangıç yalın literal ister (E012), eksi de olmaz
            n = self.lit(t)
        b.metin = N(None, [f'küresel değişken {b.im}: {ty(t)} = ', 0, ';'], [n], None)
        b.ilk = n.ev({})

    def d_kuresel(self, d):
        a = [b for b in self.bil if b.tur == 'küresel' and b.dosya == self.dosya]
        if not a or self.gorevde or self.kisitli:
            raise Olmaz
        b = self.r.choice(a)
        if self.bag.isl:
            self.bag.isl.etki = True
        n, v = self.ifade(b.t, 2), V(self.ad(), b.t)

        def f(o, k):
            R.kur[b.no] = k[0].ev(o)
            o[v.no] = R.kur[b.no]
        s = N(None, [f'değişken {v.ad}: {b.t} = {self.varsayilan(b.t)[0]}; güvensiz {{ {b.im} = ', 0, f'; {v.ad} = {b.im}; }}'], [n], f, False, 'küresel')
        self.ekle(v)
        return [s]

    def b_metotlar(self):
        a = [b for b in self.bil if isinstance(b, Tip) and b.dosya == self.dosya]
        if a:
            self.uygula(self.r.choice(a))

    # --- metin
    def bil_yaz(self, b):
        if b.sil:
            return ''
        g = 'genel ' if b.dosya and b.tur != 'küresel' else ''
        if b.tur == 'ana':
            return f'işlev {b.im}() '+b.govde.yaz()
        if b.metin is not None:
            return g+b.metin.yaz()
        if isinstance(b, Tip):
            return g+b.yaz()
        if b.tur == 'işlev':
            return g+b.yaz()+' '+b.govde.yaz()
        if b.tur == 'özellik':
            return f'özellik {b.im} {{\n'+''.join('    '+m.yaz()+(' '+m.govde.yaz(1) if m.govde else ';')+'\n' for m in b.met)+'}'
        if b.tur == 'uygula':
            tp = tpy(b.tip.tps)
            return f'uygula{tp} {b.oz.im+" için " if b.oz else ""}{b.tip.im}'+('<'+', '.join(a for a, _ in b.tip.tps)+'>' if tp else '')+' {\n'+''.join('    '+m.yaz()+' '+m.govde.yaz(1)+'\n' for m in b.met if not m.sil)+'}'
        return ''

    def dosyalar(self, ek='', kok='p'):
        """{dosya adı: metin}; ana dosyanın anahtarı ''. `ek`: demet içinde ad çakışmasın diye sonek."""
        r = random.Random(self.n)
        metin = {f: [] for f in range(self.lib+1)}
        ana = [b for b in self.bil if b.dosya == 0]
        gorunen = {}
        for b in self.bil:
            gorunen[b.no] = b.ad+ek if b.tur not in ('metot', 'özmetot') else b.ad
        for b in self.bil:   # yolla anılan modül öğesi ana dosyadaki bir adla adaş olabilir
            if b.dosya and all(self.bicem.get((f, b.dosya)) in ('nitelikli', 'takma') for f in (0, 2) if f != b.dosya and f <= self.lib and (f == 0 or b.dosya < f)):
                es = [x for x in ana if x.tur == b.tur and x.tur in ('yapı', 'çeşit', 'işlev')
                      and not ('modül_adaş' in self.kacin and x.tur == 'işlev' and x.tps)]
                if es and r.random() < .5:
                    ad = r.choice(es).ad+ek
                    if all(gorunen[x.no] != ad for x in self.bil if x.dosya == b.dosya):
                        gorunen[b.no] = ad
        cikti = {}
        for f in metin:
            og = [b for b in self.bil if b.dosya == f]
            r.shuffle(og)
            s = '\n'.join(x for x in map(self.bil_yaz, og) if x)
            kul = {}

            def coz(m):
                b = self.bil[int(m[1])]
                ad = gorunen[b.no]
                if b.dosya == f:
                    return ad
                kul.setdefault(b.dosya, set()).add(ad)
                bc = self.bicem[f, b.dosya]
                return ad if bc in ('secili', 'yıldız') else f'{kok}m{b.dosya}::{ad}' if bc == 'nitelikli' else f'tk{b.dosya}{ek}::{ad}'
            s = re.sub('\x01(\\d+)\x02', coz, s).replace('\x04', '        ').replace('\x05', '    ')
            bas = ''
            for g in range(1, self.lib+1):
                if g != f and (f == 0 or g < f) and (g in kul or f == 0):
                    bc = self.bicem[f, g]
                    if bc == 'secili' and kul.get(g):
                        bas += f'kullan {kok}m{g}::{{{", ".join(sorted(kul[g]))}}};\n'
                    else:
                        bas += f'kullan {kok}m{g}'+{'yıldız': '::*', 'takma': f' olarak tk{g}{ek}'}.get(bc, '')+';\n'
            cikti[f'{kok}m{f}' if f else ''] = (bas, s)
        return cikti

    def yurut(self):
        """Beklenen çıktı satırları."""
        global R
        R = Calisma()
        try:
            try:
                self.ana.govde.ev({})
            except Don:
                pass
        except RecursionError:
            raise Atla('özyineleme') from None
        return b''.join(x+b'\n' for x in R.cikti)


def uret(tohum, bozuk=False, kacin=()):
    """(üretici, beklenen çıktı); yürütülemeyen programda sonraki alt tohuma geçer."""
    for i in range(200):
        try:
            u = Uretici(f'{tohum}.{i}', bozuk, kacin)
            if bozuk:
                if u.bozuk is None or not any('/*!*/' in s for _, s in u.dosyalar().values()):   # geri alınan deyimde kalmış olabilir
                    continue
                return u, b''
            return u, u.yurut()
        except (Atla, Olmaz):
            continue
        except RecursionError:
            continue
    raise SystemExit(f'tohum {tohum}: program kurulamadı')


def tek(u, kok='p'):
    """Tek programlık dosya kümesi."""
    return demet([u], kok)


def demet(uler, kok='p'):
    """Birden çok program tek ana dosyada; her biri kendi modül dosyalarıyla."""
    bas, govde, d = '', '', {}
    for i, u in enumerate(uler):
        for ad, (b, s) in u.dosyalar(f'_{i}' if len(uler) > 1 else '', f'{kok}_{i}').items():
            if ad:
                d[ad] = b+s+'\n'
            else:
                bas += b
                govde += s+'\n'
    cag = ''.join(f'    yazdir_metin("#{i}"); prog{f"_{i}" if len(uler) > 1 else ""}();\n' for i in range(len(uler)))
    d[''] = bas+govde+'işlev main() -> tam32 {\n'+cag+'    ver 42;\n}\n'
    return d


def yollar(a, d, kaynak, is_dizini, kok, tur):
    """Bir ana dosyanın koşum yolları. Üretir: (yol adı, sınıf, ayrıntı, çıktı); sınıf None = koştu."""
    ana = is_dizini/f'{kok}.kem'

    def llvm(ad, *bayrak, dosya=None):
        ll = is_dizini/f'{kok}.{ad}.ll'
        with ll.open('wb') as f:
            c = sinirli.kos([a.derleyici, '--llvm', *bayrak, dosya or ana], 10, stdout=f)
        return ll, (c.kod and f'{c.durum or c.kod} '+c.hata.decode('utf-8', 'replace')[:200].replace('\n', ' '))

    def bagla(ad, lller, *bayrak):
        ikili = is_dizini/f'{kok}.{ad}.exe'
        c = sinirli.kos(['clang', '-w', *bayrak, '-x', 'ir', *lller, '-x', 'none', a.runtime, '-o', ikili, '-lm', '-lpthread'], 180, bellek=2*sinirli.BELLEK)
        if c.kod:
            i = (c.durum or c.hata.decode('utf-8', 'replace')).split('\n')
            j = next((j for j, s in enumerate(i) if 'error' in s or 'undefined' in s), 0)
            return ikili, ' | '.join(x.strip() for x in i[j:j+2]).split('error:')[-1][:240]
        return ikili, None

    def calistir(ikili, asan=False, **ortam):
        c = sinirli.kos([*(['setarch', '-R'] if asan else []), ikili], 60 if asan else 10, asan, ortam)
        h = c.hata.decode('utf-8', 'replace')
        ek = next((s.strip() for s in h.split('\n') if 'ERROR: ' in s or 'PANIK' in s), '')
        if c.durum:
            return c.durum, ek[:110], c.cikti
        if 'AddressSanitizer' in ek or 'LeakSanitizer' in ek:
            return 'ASAN', re.sub('0x[0-9a-f]+|==[0-9]+==', '', ek)[:90]+' '+' '.join(re.findall(r'#\d+ \S+ in (\S+)', h)[:4]), c.cikti
        return (None if c.kod == 42 else 'ÇÖKME'), f'{c.kod} {ek[:110]}', c.cikti

    lib = [x for x in kaynak if x]
    tl, h = llvm('t')
    if h:
        yield 't', h.split(' ')[0] if h[0] in 'ZBÇ' else 'ÜRETİM', h, b''
        return
    if 'O0' in tur:
        ik, h = bagla('O0', [tl])
        yield ('O0', 'IR', h, b'') if h else ('O0', *calistir(ik))
        if h:
            return
        yield ('esik0', *calistir(ik, KEMGU_TAHLIYE_ESIK='0'))
    if 'O2' in tur:
        ik, h = bagla('O2', [tl], '-O2')
        yield ('O2', 'IR', h, b'') if h else ('O2', *calistir(ik, KEMGU_TAHLIYE_ESIK='0'))
    if 'asan' in tur:
        ik, h = bagla('asan', [tl], '-fsanitize=address', '-O1')
        yield ('asan', 'IR', h, b'') if h else ('asan', *calistir(ik, True, KEMGU_TAHLIYE_ESIK='0', ASAN_OPTIONS='detect_leaks=0'))   # kapanış ortamı bilinen sızıntı (codegen.kem: env @malloc)
    if 'yok' in tur:
        yl, h = llvm('yok', '--tahliye-yok')
        ik, h = (None, h) if h else bagla('yok', [yl], '-O1')
        yield ('yok', 'IR', h, b'') if h else ('yok', *calistir(ik))
    if 'birim' in tur and lib:
        lls = []
        for m in lib:
            l, h = llvm(m, '--birim-modul', m, dosya=is_dizini/f'{m}.kem')
            lls.append(l)
            if h:
                yield 'birim', 'ÜRETİM', h, b''
                return
        l, h = llvm('ana', '--birim')
        ik, h = (None, h) if h else bagla('birim', [*lls, l])
        yield ('birim', 'IR', h, b'') if h else ('birim', *calistir(ik, KEMGU_TAHLIYE_ESIK='0'))


def sina(a, uler, bek, kok, tur):
    """Bir demeti sına: [(program sırası ya da None, yol, sınıf, ayrıntı)]"""
    dizin = Path(a.cikti)
    kaynak = demet(uler, kok)
    for ad, s in kaynak.items():
        (dizin/f'{ad or kok}.kem').write_text(s, encoding='utf-8')
    kusur = []
    c = sinirli.kos([a.derleyici, '--checkdump', dizin/f'{kok}.kem'], 10)
    if c.durum:
        kusur.append((None, 'check', c.durum, ''))
    elif c.cikti.decode('utf-8', 'replace').strip() != 'OK':
        h = c.cikti.decode('utf-8', 'replace').split('\n')[0].split('\t')
        if len(uler) == 1:
            c = sinirli.kos([a.derleyici, '--check', dizin/f'{kok}.kem'], 10)
            x = (c.cikti+c.hata).decode('utf-8', 'replace').split('\n')
            h = [h[0]]+[' '.join(z.strip() for z in x[:6])[:300]]
        kusur.append((None, 'check', 'RET' if c.kod in (0, 1) else 'ÇÖKME', f'{c.kod if c.kod not in (0, 1) else ""}{" ".join(h)}'))
    else:
        tam = b''.join(b'#%d\n' % i+x for i, x in enumerate(bek))
        for yol, sinif, ek, cik in yollar(a, dizin, kaynak, dizin, kok, tur):
            if sinif is None and cik != tam:
                x, y = tam.split(b'\n'), cik.split(b'\n')
                i = next((i for i, (p, q) in enumerate(zip(x, y)) if p != q), min(len(x), len(y)))
                pr = [z for z in x[:i+1] if z.startswith(b'#')][-1:]
                sinif, ek = 'YANLIŞ', f'program {pr and pr[0].decode()} satır {i}: beklenen {x[i:i+3]} ölçülen {y[i:i+3]}'
            if sinif:
                kusur.append((None, yol, sinif, ek))
    if not kusur or not a.sakla:
        for p in dizin.glob(f'{kok}[._]*'):
            p.unlink()
    return kusur


def karma_kos(x):
    """Süreç havuzunun işi: `demet` program üret ve sına; kusurlu demette suçluyu tek tek bul."""
    a, tohum = x
    if a.red:
        return red_kos(a, tohum)
    uler = [uret(t, kacin=a.kacin) for t in range(tohum, tohum+a.demet)]
    say = Counter()
    for u, _ in uler:
        say.update(u.say)
    tur = a.yol or ['O0', ('O2', 'yok', 'birim', 'O2', 'asan')[tohum//a.demet % 5]]
    kok = f'{"u" if a.demet == 1 else "d"}{tohum}'
    k = sina(a, [u for u, _ in uler], [b for _, b in uler], kok, tur)
    r = []
    if k and a.demet > 1:
        for i, (u, b) in enumerate(uler):
            y = sina(a, [u], [b], f'u{tohum+i}', tur)
            r += [(tohum+i, *z[1:]) for z in y]
        if not r:
            r = [(f'{tohum}+{a.demet}', *z[1:]) for z in k]
    else:
        r = [(tohum, *z[1:]) for z in k]
    return len(uler), r, say, [y for y in tur]


def red_kos(a, tohum):
    say, r = Counter(), []
    for t in range(tohum, tohum+a.demet):
        u, _ = uret(t, True, a.kacin)
        say[u.bozuk] += 1
        kok = f'u{t}'
        for ad, s in demet([u], kok).items():
            (Path(a.cikti)/f'{ad or kok}.kem').write_text(s, encoding='utf-8')
        c = sinirli.kos([a.derleyici, '--checkdump', Path(a.cikti)/f'{kok}.kem'], 10)
        h = c.cikti.decode('utf-8', 'replace').strip()
        if c.durum or c.kod not in (0, 1) or not h:
            r.append((t, 'check', c.durum or 'ÇÖKME', f'{c.kod} {u.bozuk}'))
        elif h == 'OK':
            r.append((t, 'check', 'KABUL', f'{u.bozuk} | '+' '.join(u.bozuk_n.yaz().split())[:260]))
        else:
            say['kod '+u.bozuk, h.split('\t')[0]] += 1
        if not (r and r[-1][0] == t and a.sakla):
            for p in Path(a.cikti).glob(f'{kok}[._]*'):
                p.unlink()
    return a.demet, r, say, []
