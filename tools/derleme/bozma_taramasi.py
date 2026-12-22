"""Bozma taraması: geçerli KEMGU programlarını tek küçük değişiklikle bozar, C ve self derleyicinin kararını karşılaştırır.

Amaç self'in SESSİZ kaldığı kural bulmak (1.0 H1): C reddediyor, self OK diyor. Elle yazılmış korpus yalnız akla gelen
şekilleri içerir; bu araç aynı programların komşularını dener. Tohum sabit → çıktı yinelenebilir.

    python3 tools/derleme/bozma_taramasi.py --sayi 4000 --tohum 1 --cikti build/bozma
"""
import argparse
import collections
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import random
import re
import subprocess

SOZCUK = re.compile(r'"(?:[^"\\\n]|\\.)*"|//[^\n]*|/\*.*?\*/|[A-Za-z_çğıöşüÇĞİÖŞÜ][\wçğıöşüÇĞİÖŞÜ]*|\d[\w.]*|->|=>|::|[<>=!]=|<<|>>|\s+|.', re.S)
TIPLER = ['tam8', 'tam32', 'tam64', 'dtam32', 'kesirli64', 'metin', 'mantıksal', 'karakter']
LIT = ['1', '3000000000', '1.5', '"m"', 'doğru', "'k'"]
ANAHTAR = set('''eğer değilse için iken eşleş ver işlev yapı özellik modül değişken sabit ve veya değil kullan dışa bölge uygula
olarak genel çeşit güvensiz'''.split())
ISLEC = ['+', '-', '*', '/', '%', '==', '!=', '<', '>', '<=', '>=', 've', 'veya', '&', '|', '<<']


def boz(sozcukler, r):
    """(tür, yeni sözcük listesi) ya da None."""
    s = list(sozcukler)
    ad = [i for i, x in enumerate(s) if re.match(r'[^\W\d]', x) and x not in ANAHTAR and x not in TIPLER]
    tip = [i for i, x in enumerate(s) if x in TIPLER]
    lit = [i for i, x in enumerate(s) if re.match(r'\d|"', x) or x in ('doğru', 'yanlış')]
    isl = [i for i, x in enumerate(s) if x in ISLEC]
    deyim = [i for i, x in enumerate(s) if x == ';']
    tur = r.choice(['ad-degistir', 'tip-degistir', 'lit-degistir', 'islec-degistir', 'deyim-sil', 'deyim-cift', 'arg-sil', 'arg-ekle',
                    'ref-ekle', 'deyim-tasi', 'annotasyon-sil'])
    if tur == 'ad-degistir' and len(ad) > 1:
        i, j = r.sample(ad, 2)
        if s[i] == s[j]:
            return None
        s[i] = s[j]
    elif tur == 'tip-degistir' and tip:
        i = r.choice(tip)
        s[i] = r.choice([t for t in TIPLER if t != s[i]])
    elif tur == 'lit-degistir' and lit:
        i = r.choice(lit)
        s[i] = r.choice([t for t in LIT if t != s[i]])
    elif tur == 'islec-degistir' and isl:
        i = r.choice(isl)
        s[i] = r.choice([t for t in ISLEC if t != s[i]])
    elif tur in ('deyim-sil', 'deyim-cift', 'deyim-tasi') and len(deyim) > 1:
        b = r.choice(deyim)
        a = b - 1
        while a >= 0 and s[a] not in ';{}':
            a -= 1
        parca = s[a+1:b+1]
        if not ''.join(parca).strip(' ;\n'):
            return None
        if tur == 'deyim-sil':
            s[a+1:b+1] = []
        elif tur == 'deyim-cift':
            s[b+1:b+1] = parca
        else:
            hedef = r.choice([i for i, x in enumerate(s) if x in '{;'])
            if a < hedef <= b:
                return None
            if hedef > b:
                s[hedef+1:hedef+1] = parca
                s[a+1:b+1] = []
            else:
                s[a+1:b+1] = []
                s[hedef+1:hedef+1] = parca
    elif tur in ('arg-sil', 'arg-ekle', 'ref-ekle'):
        cagri = [i for i in range(1, len(s)) if s[i] == '(' and i-1 in set(ad)]
        if not cagri:
            return None
        i = r.choice(cagri)
        j, d = i, 0
        while j < len(s):
            d += (s[j] in '([{') - (s[j] in ')]}')
            if d == 0:
                break
            j += 1
        if j >= len(s) or j == i+1 and tur != 'arg-ekle':
            return None
        if tur == 'arg-ekle':
            s[j:j] = [', ' if ''.join(s[i+1:j]).strip() else '', r.choice(LIT)]
        elif tur == 'ref-ekle':
            s[i+1:i+1] = [r.choice(['&', '&değişken '])]
        else:
            k, d = i+1, 0
            while k < j and not (s[k] == ',' and d == 0):
                d += (s[k] in '([{') - (s[k] in ')]}')
                k += 1
            s[i+1:min(k+1, j)] = []
    elif tur == 'annotasyon-sil':
        yer = [i for i, x in enumerate(s) if x == 'değişken']
        if not yer:
            return None
        i = r.choice(yer)
        ic = next((k for k in range(i, min(i+6, len(s))) if s[k] == ':'), None)
        if ic is None:
            return None
        e = next((k for k in range(ic, len(s)) if s[k] in ('=', ';')), None)
        if e is None or s[e] != '=':
            return None
        s[ic:e] = [' ']
    else:
        return None
    return tur, s


def kos(ikili, yol):
    try:
        c = subprocess.run([ikili, '--checkdump', str(yol)], capture_output=True, timeout=20)
    except subprocess.TimeoutExpired:
        return 'ZAMAN'
    if c.returncode < 0 or c.returncode > 2:
        return f'COKME{c.returncode}'
    return c.stdout.decode('utf-8', 'replace').replace('\r', '')


def kodlar(c):
    return ','.join(sorted({x.split('\t')[0] for x in c.split('\n') if x}))


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument('--sayi', type=int, default=4000)
    p.add_argument('--tohum', type=int, default=1)
    p.add_argument('--cikti', type=Path, default=Path('build/bozma'))
    p.add_argument('--korpus', nargs='*', default=['test/check_korpus', 'test/cg_korpus', 'test/gomulu_korpus', 'test/ornekler'])
    p.add_argument('--azami-bayt', type=int, default=6000)
    p.add_argument('--is', dest='isler', type=int, default=8)
    p.add_argument('--azami-sessiz', type=float, default=0, help="self'in sessizce kabul edebileceği en yüksek pay (binde); C reddediyor")
    p.add_argument('--azami-fazla', type=float, default=1000, help="self'in C'nin kabul ettiğini reddedebileceği en yüksek pay (binde)")
    p.add_argument('--fark', action='store_true', help='iki taraf da reddediyor ama tanı listesi farklı olanları da sakla/özetle')
    p.add_argument('--c', default='build/kemgu')
    p.add_argument('--self', dest='oz', default='build/codegen')
    a = p.parse_args()
    a.cikti.mkdir(parents=True, exist_ok=True)
    kaynak = [f for d in a.korpus for f in sorted(Path(d).glob('*.kem')) if f.stat().st_size <= a.azami_bayt]
    kaynak = [f for f in kaynak if not re.search(r'^\s*kullan\s+[^(]', f.read_text(encoding='utf-8'), re.M)]
    assert kaynak, 'kaynak yok'
    r = random.Random(a.tohum)
    isler = []
    while len(isler) < a.sayi:
        f = r.choice(kaynak)
        b = boz(SOZCUK.findall(f.read_text(encoding='utf-8')), r)
        if b:
            isler.append((f.name, b[0], ''.join(b[1])))

    def tek(iv):
        i, (ad, tur, metin) = iv
        yol = a.cikti / f't{a.tohum}_{i:05d}.kem'
        yol.write_text(metin, encoding='utf-8')
        c, s = kos(a.c, yol), kos(a.oz, yol)
        if c == s:
            sinif = 'AYNI'
        elif 'COKME' in c+s or 'ZAMAN' in (c, s):
            sinif = 'COKME'
        elif s.strip() == 'OK':
            sinif = 'SESSIZ'
        elif c.strip() == 'OK':
            sinif = 'FAZLA'
        else:
            sinif = 'FARK'
        if sinif == 'AYNI' or (sinif == 'FARK' and not a.fark):
            yol.unlink()
        if sinif == 'FARK':   # yalnız ayrışan satırlar
            cs, ss = collections.Counter(c.splitlines()), collections.Counter(s.splitlines())
            c, s = '\n'.join((cs - ss).elements()), '\n'.join((ss - cs).elements())
        return sinif, tur, kodlar(c), kodlar(s), yol.name, ad

    with ThreadPoolExecutor(a.isler) as h:
        sonuc = list(h.map(tek, enumerate(isler)))
    say = collections.Counter(x[0] for x in sonuc)
    print(f'bozma taraması: {len(sonuc)} program, tohum {a.tohum}:', dict(say))
    grup = collections.defaultdict(list)
    for sinif, tur, c, s, yol, ad in sonuc:
        if sinif != 'AYNI' and (sinif != 'FARK' or a.fark):
            grup[sinif, c, s].append(f'{yol}({tur}<{ad})')
    for (sinif, c, s), l in sorted(grup.items(), key=lambda x: (x[0][0], -len(x[1]))):
        print(f'{sinif:7} {len(l):4}  C={c[:40]} S={s[:40]}  {l[0]}')
    oran = 1000*say['SESSIZ']/len(sonuc)
    print(f"sessiz kabul: binde {oran:.2f} (sınır {a.azami_sessiz}) · fazla ret: {say['FAZLA']} · çökme: {say['COKME']}")
    fazla = 1000*say['FAZLA']/len(sonuc)
    raise SystemExit(1 if oran > a.azami_sessiz or fazla > a.azami_fazla or say['COKME'] else 0)


if __name__ == '__main__':
    main()
