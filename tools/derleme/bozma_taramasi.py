"""Bozma taraması: geçerli KEMGU programlarının tek küçük değişiklikle bozulmuş hâllerinde derleyicinin kararı.

Beklenti DONMUŞTUR: `test/altin/bozma.jsonl.xz`, C derleyicisi depodan çıkmadan önce (etiket `c-kahin-son`) 17.982
programa verdiği tanıları taşır. Amaç derleyicinin SESSİZ kaldığı kural bulmak: C reddediyordu, KEMGU OK diyor.

    python3 tools/derleme/bozma_taramasi.py                       # donmuş beklentiyle karşılaştır
    python3 tools/derleme/bozma_taramasi.py --uret 4000 --tohum 9 # yeni programlar: yalnız çökme ve zaman aşımı
"""
import argparse
import collections
from concurrent.futures import ThreadPoolExecutor
import json
import lzma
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

KORPUS = ('test/check_korpus', 'test/cg_korpus', 'test/gomulu_korpus', 'test/ornekler')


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
        c = subprocess.run([ikili, '--checkdump', '--mimari', 'arm64', str(yol)], capture_output=True, timeout=20)
    except subprocess.TimeoutExpired:
        return 'ZAMAN'
    if c.returncode < 0 or c.returncode > 2:
        return f'COKME{c.returncode}'
    return c.stdout.decode('utf-8', 'replace').replace('\r', '')


def kodlar(c):
    return ','.join(sorted({x.split('\t')[0] for x in c.split('\n') if x}))


def uret(a):
    kaynak = [f for d in KORPUS for f in sorted(Path(d).glob('*.kem')) if f.stat().st_size <= 6000]
    kaynak = [f for f in kaynak if not re.search(r'^\s*kullan\s+[^(]', f.read_text(encoding='utf-8'), re.M)]
    r = random.Random(a.tohum)
    isler = []
    while len(isler) < a.uret:
        f = r.choice(kaynak)
        b = boz(SOZCUK.findall(f.read_text(encoding='utf-8')), r)
        if b:
            isler.append({'ad': f.name, 'tur': b[0], 'kaynak': ''.join(b[1]), 'c': None})
    return isler


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument('--derleyici', default='build/codegen')
    p.add_argument('--donmus', type=Path, default=Path('test/altin/bozma.jsonl.xz'))
    p.add_argument('--adim', type=int, default=1, help='donmuş programların her adım-ıncısını koş (Windows: süreç açmak pahalı)')
    p.add_argument('--uret', type=int, default=0)
    p.add_argument('--tohum', type=int, default=1)
    p.add_argument('--cikti', type=Path, default=Path('build/bozma'))
    p.add_argument('--is', dest='isler', type=int, default=8)
    p.add_argument('--sapma', type=Path, default=Path('test/altin/bozma_sapma.tsv'),
                   help='bilinçli sapmalar: program sırası, KEMGU kodları, gerekçe; listede olmayan sapma ve bayat satır kırmızıdır')
    a = p.parse_args()
    a.cikti.mkdir(parents=True, exist_ok=True)
    if a.uret:
        isler, sapma = list(enumerate(uret(a))), {}
    else:
        isler = [(i, json.loads(s)) for i, s in enumerate(lzma.decompress(a.donmus.read_bytes()).decode('utf-8').split('\n'))][::a.adim]
        satir = [s.split('\t') for s in a.sapma.read_text(encoding='utf-8').splitlines() if s and not s.startswith('#')]
        cift = [(int(x), s[1]) for s in satir for x in s[0].split(',')]
        sapma = dict(cift)
        if any(len(s) != 3 or not s[2].strip() for s in satir) or len(sapma) != len(cift):
            raise SystemExit(f'{a.sapma}: her satır "sıra[,sıra…], kodlar, gerekçe" olmalı, sıra tek olmalı')
    if not isler:
        raise SystemExit('program yok')

    def tek(iv):
        i, x = iv
        yol = a.cikti / f'b_{i:05d}.kem'
        yol.write_bytes(x['kaynak'].encode('utf-8'))
        s = kos(a.derleyici, yol)
        if 'COKME' in s or s == 'ZAMAN':
            sinif = 'COKME'
        elif not s.strip():
            sinif = 'COKME'   # boş çıktı: karar yok
        elif x['c'] is None:
            sinif = 'AYNI'
        else:
            c, k = x['c'], [y.replace('\t', ' ') for y in s.splitlines()]
            sinif = 'AYNI' if c == k else 'SESSIZ' if k == ['OK'] else 'FAZLA' if c == ['OK'] else 'FARK'
            if i in sapma:
                sinif = 'SAPMA' if sinif in ('SESSIZ', 'FAZLA') and kodlar(s) == sapma[i] else 'BAYAT'
        if sinif in ('AYNI', 'FARK', 'SAPMA'):
            yol.unlink()
        kod = ','.join(sorted({y.split(' ')[0] for y in x['c'] or []}))
        return sinif, x['tur'], kod, kodlar(s), yol.name, x['ad']

    with ThreadPoolExecutor(a.isler) as h:
        sonuc = list(h.map(tek, isler))
    say = collections.Counter(x[0] for x in sonuc)
    print(f'bozma taraması: {len(sonuc)} program:', dict(say))
    grup = collections.defaultdict(list)
    for sinif, tur, c, s, yol, ad in sonuc:
        if sinif not in ('AYNI', 'FARK', 'SAPMA'):
            grup[sinif, c, s].append(f'{yol}({tur}<{ad})')
    for (sinif, c, s), l in sorted(grup.items(), key=lambda x: (x[0][0], -len(x[1]))):
        print(f'{sinif:7} {len(l):4}  C={c[:40]} KEMGU={s[:40]}  {l[0]}')
    kirmizi = {x: say[x] for x in ('SESSIZ', 'FAZLA', 'BAYAT', 'COKME') if say[x]}
    print(f"bilinçli sapma: {say['SAPMA']} · " + (f'KIRMIZI {kirmizi}' if kirmizi else 'listede olmayan sapma yok'))
    raise SystemExit(1 if kirmizi else 0)


if __name__ == '__main__':
    main()
