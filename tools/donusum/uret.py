"""Dil 1.0, H2. Son ver ifadesinin değeri üzerinde birleşebilen dönüşümler."""
import itertools
from math import comb
import random
import subprocess
from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path

KOK = Path(__file__).resolve().parents[2]
# Yeni bir korpus dosyası sabit tohumun sırasını ya da beklenen çıkışları değiştirmesin.
KOKLER = ('cg1_aritmetik cg1_bolme cg1_cikarma cg1_mod cg1_sabit cg2_neg cg3_atama '
          'cg3_iki cg3_oku_yaz cg3_yerel cg3_zincir cg4_gcd cg4_while cg5_fakt cg5_fib '
          'cg5_gcd cg5_kare cg5_topla cg_sonuc cg_kapanis_donus').split()
GIRDI = {ad: (KOK / f'test/cg_korpus/{ad}.kem', 42, b'') for ad in KOKLER}
GIRDI['cg5_fakt'] = GIRDI['cg5_fakt'][0], 120, b''
GIRDI['cg5_fib'] = GIRDI['cg5_fib'][0], 55, b''
GIRDI['cg_kapanis_donus'] = GIRDI['cg_kapanis_donus'][0], 42, b'1\n2\n'
for ad, rc in [('01_merhaba', 42), ('02_degisken_tip', 42), ('03_kontrol', 151), ('04_islev', 42)]:
    GIRDI[ad] = KOK / f'test/ornekler/{ad}.kem', rc, b''

MODUL = ('modul', 'takma', 'secili', 'yildiz', 'bol', 'esad')
ISLEM = MODUL + tuple('genel acik genel_yapi sar bagla alan liste varyant secimlik sonuc cesit '
                       'zincir kisa blok tip tipsiz ara dogrudan golge dongu alici odunc gorev genis icdizi'.split())

TUR = comb(len(ISLEM), 2)


@dataclass(frozen=True)
class Deney:
    kaynak: str
    adim: tuple
    fark: int


def plan(tohum, adet):
    """Bir turdaki her sırasız çift için bir örnek, ayrıca 1-3 bağımsız adım."""
    r = random.Random(tohum)
    ciftler = list(itertools.combinations(ISLEM, 2))
    gorulen = set()
    while len(gorulen) < adet:
        r.shuffle(ciftler)
        for a, b in ciftler:
            while True:
                ek = r.sample([x for x in ISLEM if x not in (a, b)], r.randint(1, 3))
                sira = [a, b, *ek]
                r.shuffle(sira)
                d = Deney(r.choice(list(GIRDI)), tuple(sira), r.randint(1, 2**29))
                if d not in gorulen:
                    break
            gorulen.add(d)
            yield d
            if len(gorulen) == adet:
                return


@lru_cache(None)
def belirtec(ad):
    """Sadece seçili, son deyimi ver olan skaler main'ler. Konumlar UTF-8 baytıdır."""
    yol = GIRDI[ad][0]
    veri = yol.read_bytes()
    ham = subprocess.check_output([KOK / 'build/kemgu', '--token', yol], timeout=15)
    s = []
    for satir in ham.splitlines():
        tur, _, _, bas, boy = satir.split(b'\t')
        if tur != b'DOSYA_SONU':
            s.append(veri[int(bas):int(bas)+int(boy)].decode())
    i = s.index('main')
    if s[i-1:i+6] != 'işlev main ( ) -> tam32 {'.split() or s[-2:] != [';', '}']:
        raise ValueError(ad)
    j = len(s) - 1 - s[::-1].index('ver')
    if j < i or ';' in s[j:-2]:
        raise ValueError(ad)
    # Paket içinde yalnız üst düzey adlar ayrılır. Sözcük içi, dizgi ve yorum değişmez.
    adlar = set()
    derinlik = 0
    for k, t in enumerate(s[:i-1]):
        if not derinlik and t in ('işlev', 'çeşit', 'yapı'):
            adlar.add(s[k+1])
        derinlik += (t == '{') - (t == '}')
    return s, adlar, i, j


def eslese_cevir(zincir):
    # Yalnız etkisiz x ve farklı iki sabit içeren bu şablon dönüştürülebilir.
    import re
    m = re.fullmatch(r'eğer x == (\d+) (\{[^{}]+\}) değilse eğer x == (\d+) (\{[^{}]+\}) değilse (\{[^{}]+\})', zincir)
    if not m or m[1] == m[3]:
        raise ValueError(zincir)
    return f'eşleş x {{ {m[1]} => {m[2]} {m[3]} => {m[4]} _ => {m[5]} }}'


def kat(op, n, t, hedef):
    """x -> y, her katın yerelleri ayrı blokta. Yardımcı tanımlar da taşınabilir."""
    k, f = 'K'+n, 'oku'+n
    tanim = ''
    if op in ('genel', 'acik', 'gorev'):
        if op == 'gorev':
            tanim = f'işlev {f}(a: {t}) -> {t} {{ ver a; }}'
            return tanim, (f'eşleş görev_başlat(|| {f}(x)) {{ tamam(g) => {{ y = görev_birleştir(g); }} '
                           'hata(e) => { y = 0; } }')
        tanim = f'işlev {f}<T>(a: T) -> T {{ ver a; }}'
        ifade = f'{f}'+(f'::<{t}>' if op == 'acik' else '')+'(x)'
    elif op == 'genel_yapi':
        tanim = f'yapı {k}<T> {{ v: T; }}'
        return tanim, f'değişken q: {k}<{t}> = {k} {{ v: x }}; y = q.v;'
    elif op == 'sar':
        tanim = f'işlev {f}(a: işlev() -> {t}) -> {t} {{ ver a(); }}'
        ifade = f'{f}(|| x)'
    elif op == 'bagla':
        return '', 'değişken q = || x; y = q();'
    elif op == 'alan':
        tanim = f'yapı {k} {{ v: işlev() -> {t}; }}'
        return tanim, f'değişken q = {k} {{ v: || x }}; y = q.v();'
    elif op == 'liste':
        return '', f'değişken q: Dizi<işlev() -> {t}> = [|| x]; y = q[0]();'
    elif op in ('varyant', 'secimlik', 'sonuc', 'cesit'):
        yuk = '|| x' if op == 'varyant' else 'x'
        if op == 'secimlik':
            tip, kur = f'seçimlik<{t}>', 'değer'
        elif op == 'sonuc':
            tip, kur = f'sonuç<{t}, metin>', 'tamam'
        else:
            tip, kur = k, k+'::Var'
            icerik = 'işlev() -> '+t if op == 'varyant' else t
            tanim = f'çeşit {k} {{ Var({icerik}), Yok }}'
        al = 'v()' if op == 'varyant' else 'v'
        return tanim, (f'değişken q: {tip} = {kur}({yuk}); '
                       f'eşleş q {{ {kur}(v) => {{ y = {al}; }} _ => {{ y = 0; }} }}')
    elif op == 'zincir':
        a = hedef - hedef % 3
        zincir = (f'eğer x == {a} {{ y = {a}; }} değilse eğer x == {a+1} '
                  f'{{ y = {a+1}; }} değilse {{ y = x; }}')
        return '', eslese_cevir(zincir)
    elif op in ('kisa', 'blok'):
        tanim = (f'yapı {k} {{ v: {t}; }}\n'
                 f'işlev {f}(p: &değişken {k}, a: {t}) {{ p.v = a; }}')
        kol = f'{f}(&değişken q, x);'
        if op == 'blok':
            kol = '{ '+kol+' }'
        return tanim, f'değişken q = {k} {{ v: 0 }}; eşleş x {{ _ => '+kol+' } y = q.v;'
    elif op in ('tip', 'tipsiz', 'ara', 'dogrudan'):
        if op in ('ara', 'dogrudan'):
            bag = 'değişken q = x + 1; y = q - 1;'
            return '', bag if op == 'ara' else bag.replace('değişken q = x + 1; y = q', 'y = (x + 1)')
        bag = f'değişken q: {t} = x; y = q;'
        return '', bag if op == 'tip' else bag.replace(': '+t, '')
    elif op == 'golge':
        return '', f'değişken q: {t} = 0; ' + 'eğer doğru { değişken q = x; y = q; } y = y + q;'
    elif op == 'dongu':
        tanim = f'işlev {f}(a: {t}) -> {t} {{ iken doğru {{ ver a; }} ver 0; }}'
        ifade = f'{f}(x)'
    elif op in ('alici', 'odunc'):
        alici = 'kendin' if op == 'alici' else '&kendin'
        tanim = (f'yapı {k} {{ v: {t}; }}\n'
                 f'uygula {k} {{ işlev {f}({alici}) -> {t} {{ ver kendin.v; }} }}')
        return tanim, f'değişken q = {k} {{ v: x }}; y = q.{f}();'
    elif op == 'icdizi':
        v = 'x' if t == 'tam64' else '(x olarak tam64)'
        son = '' if t == 'tam64' else ' olarak tam32'
        return '', (f'değişken q: Dizi<Dizi<tam64>> = [[0, {v} + 8589934593], [1, 2]]; '
                    f'eğer q[0][1] > 8589934592 {{ y = (q[0][1] - 8589934593){son}; }}')
    else:
        raise ValueError(op)
    return tanim, f'y = {ifade};'


def tasima(op, n, t, tanim, govde, bicim):
    """İlk modül önceki katları da taşır. İki dosyada yalnız açık işlevlere eriş."""
    m, f, k = 'm'+n, 'al'+n, 'Kutu'+n
    dosya = {}
    yol, kullan = m+'::', m
    if op == 'takma':
        yol, kullan = 'a'+n+'::', m+' olarak a'+n
    elif op in ('secili', 'yildiz'):
        yol, kullan = '', m+'::'+('{'+f+'}' if op == 'secili' else '*')
    bas = sol_alan = sol_ilk = ''
    if op in ('bol', 'esad'):
        # Aynı alan sayısı, sağda fazla alan, solda fazla alan.
        sag_alan, sag_ilk = ('u: tam32; ', 'u: 3, ') if bicim == 1 else ('', '')
        if bicim == 2:
            sol_alan, sol_ilk = 'u: tam32; ', 'u: 3, '
        b = m+'b'
        diger = k if op == 'esad' else k+'B'
        dosya[b] = (f'yapı {diger} {{ {sag_alan}sag: {t}; }}\n'
                    f'genel işlev ilet{n}(p: {t}) -> {t} {{ değişken q = {diger} {{ {sag_ilk}sag: p }}; ver q.sag; }}')
        bas = f'kullan {b};\n'
        sonuc = f'{b}::ilet{n}(q.sol)'
    else:
        sonuc = 'q.sol'
    dosya[m] = (bas + tanim + f'yapı {k} {{ {sol_alan}sol: {t}; }}\ngenel işlev {f}(x: {t}) -> {t} {{\n'
                + govde + f'değişken q = {k} {{ {sol_ilk}sol: x }};\nver {sonuc};\n}}')
    return dosya, f'kullan {kullan};', f'x = {yol}{f}(x);\n'


def uret(d, no=0):
    s, adlar, i, j = belirtec(d.kaynak)
    on = f'd{no}_'
    s = [on+a if a in adlar else a for a in s]
    t = 'tam64' if 'genis' in d.adim else 'tam32'
    fark = d.fark + (2**33 if t == 'tam64' else 0)
    tanim, govde, dosya, ithal, cagri = '', '', {}, [], []
    for z, op in enumerate(d.adim):
        n = on+str(z)
        if op == 'genis':
            continue
        if op in MODUL:
            ek, al, cagir = tasima(op, n, t, tanim, govde, d.fark % 3)
            dosya.update(ek)
            ithal.append(al)
            tanim, govde = '', ''
            # Önceki dosyanın yolunu kökte tut, yeni modül onu miras alamaz.
            cagri.append(cagir)
        else:
            ust, satir = kat(op, n, t, fark + GIRDI[d.kaynak][1])
            tanim += ust+'\n' if ust else ''
            govde += f'eğer doğru {{ değişken y: {t} = 0; {satir} x = y; }}\n'
    bas = ' '.join(s[:i-1])+'\n'+tanim
    ilk = ' '.join(s[i+6:j])
    deger = ' '.join(s[j+1:-2])
    genis = ' olarak tam64' if t == 'tam64' else ''
    son = ' olarak tam32' if genis else ''
    islem = ''.join(cagri)+govde
    # Kaynak x kullanabilirse yeni adı ayrı bir yardımcı işlevde tut.
    kod = (bas + f'işlev {on}kat(x: {t}) -> {t} {{\n{islem}ver x;\n}}\n'
           + f'işlev {on}dene() -> tam32 {{\n{ilk}\ndeğişken ilk91: tam32 = {deger};\n'
           + f'değişken ham91: {t} = (ilk91{genis}) + {fark};\n'
           + f'değişken son91 = {on}kat(ham91);\n'
           + f'eğer son91 != ham91 {{ ver 253; }}\nver (son91 - {fark}){son};\n}}')
    return dosya, ithal, kod, on+'dene()'


def paket(deneyler):
    """Tekil koşumda gerçek çıkış, topluda aynı sırada stdout ve tam dönüş değerleri."""
    dosya, al, kod, cagrilar = {}, [], [], []
    for no, d in enumerate(deneyler):
        ek, ithal, kaynak, cagir = uret(d, no)
        dosya.update(ek)
        al.extend(ithal)
        kod.append(kaynak)
        cagrilar.append(cagir)
    if len(cagrilar) == 1:
        son = 'ver '+cagrilar[0]+';'
    else:
        son = ''.join('yazdir_tam('+c+');\n' for c in cagrilar)+'ver 0;'
    dosya['kok'] = '\n'.join(al+kod+['işlev main() -> tam32 {', son, '}'])
    return dosya
